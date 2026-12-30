"""Streamable HTTP mode for the Live panel (docs/design/phase-5.md section 2).

The same `create_server()` object is served at http://127.0.0.1:<port>/mcp. Every request needs
`Authorization: Bearer <bridge token>` (the ClaudeBridge token file, 0600) and must come from a
loopback address. `GET /health` answers without touching the bridge.

`GET /health?nonce=<hex>` needs no token: it returns `proof = HMAC-SHA256(token, "ableton-cc-health:" + nonce)`
so the panel can check that the process on the port really holds the token *before* it sends the
token (another local user could otherwise squat 127.0.0.1:<port> and collect it).
"""

from __future__ import annotations

import errno
import hashlib
import hmac
import re
import json
import logging
import os
import signal
import socket
import sys
import threading
from collections.abc import Awaitable, Callable, MutableMapping
from typing import IO, Any

from mcp.server import MCPServer

log = logging.getLogger("ableton_cc.http")

Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]
ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]

DEFAULT_HTTP_PORT = 8765
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")  # accepted for --host
LOOPBACK_CLIENTS = frozenset({"127.0.0.1", "::1"})  # accepted as scope["client"][0]
MCP_PATH = "/mcp"
HEALTH = {"ok": True, "server": "ableton", "transport": "streamable-http"}
HEALTH_PROOF_PREFIX = b"ableton-cc-health:"
NONCE_RE = re.compile(rb"^[0-9a-f]{32,128}$")


def health_proof(token: bytes, nonce: bytes) -> str:
    return hmac.new(token, HEALTH_PROOF_PREFIX + nonce, hashlib.sha256).hexdigest()


def _query_nonce(scope: Scope) -> bytes | None:
    for part in scope.get("query_string", b"").split(b"&"):
        key, _, value = part.partition(b"=")
        if key == b"nonce" and NONCE_RE.match(value):
            return value
    return None
# uvicorn waits for open connections (an idle GET stream) on shutdown; do not hang on them.
GRACEFUL_SHUTDOWN_SECONDS = 3


def read_token(token_path: str | os.PathLike[str]) -> str:
    path = os.path.expanduser(os.fspath(token_path))
    try:
        with open(path, encoding="utf-8") as f:
            token = f.read().strip()
    except OSError:
        raise SystemExit(f"ClaudeBridge token not found at {path}: run bash scripts/install.sh") from None
    if not token:
        raise SystemExit(f"ClaudeBridge token file {path} is empty: run bash scripts/install.sh")
    return token


class BearerToken:
    """ASGI wrapper: loopback client + `Authorization: Bearer <token>` on every request, plus `GET /health`."""

    def __init__(self, app: ASGIApp, token_path: str | os.PathLike[str]):
        self.app = app
        self._token = read_token(token_path).encode("utf-8")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        kind = scope["type"]
        if kind == "lifespan":
            # Starts the session manager (and the server lifespan = one shared BridgeClient) once.
            await self.app(scope, receive, send)
            return
        if kind != "http":
            # No websocket endpoints exist; refuse before reading anything.
            if kind == "websocket":
                await send({"type": "websocket.close", "code": 1008})
            return
        if scope.get("path") == "/health" and scope.get("method") == "GET" and self._loopback(scope):
            nonce = _query_nonce(scope)
            if nonce is not None:
                # Server proves it holds the token; the client sends nothing secret.
                await _json(send, 200, {**HEALTH, "proof": health_proof(self._token, nonce)})
                return
        if not self._allowed(scope):
            await _json(send, 401, {"error": "unauthorized"}, [(b"www-authenticate", b"Bearer")])
            return
        if scope.get("path") == "/health" and scope.get("method") == "GET":
            await _json(send, 200, HEALTH)
            return
        await self.app(scope, receive, send)

    @staticmethod
    def _loopback(scope: Scope) -> bool:
        client = scope.get("client")
        return bool(client) and client[0] in LOOPBACK_CLIENTS

    def _allowed(self, scope: Scope) -> bool:
        if not self._loopback(scope):
            return False
        values = [v for k, v in scope.get("headers", []) if k.lower() == b"authorization"]
        if len(values) != 1:
            return False
        scheme, _, credential = values[0].strip().partition(b" ")
        if scheme.lower() != b"bearer":
            return False
        return hmac.compare_digest(credential.strip(), self._token)


async def _json(send: Send, status: int, body: dict[str, Any], extra: list[tuple[bytes, bytes]] | None = None) -> None:
    data = json.dumps(body).encode("utf-8")
    headers = [(b"content-type", b"application/json"), (b"content-length", str(len(data)).encode())]
    await send({"type": "http.response.start", "status": status, "headers": headers + (extra or [])})
    await send({"type": "http.response.body", "body": data})


def build_http_app(server: MCPServer, token_path: str | os.PathLike[str], *, host: str = "127.0.0.1") -> ASGIApp:
    """The MCP streamable HTTP app wrapped in `BearerToken`. Build one per run (its session manager runs once)."""
    if host not in LOOPBACK_HOSTS:
        raise SystemExit("panel HTTP mode binds loopback only")
    # transport_security=None + a loopback host = the SDK's DNS-rebinding protection
    # (Host and Origin limited to 127.0.0.1 / localhost / [::1]).
    inner = server.streamable_http_app(
        streamable_http_path=MCP_PATH,
        json_response=True,
        stateless_http=False,
        host=host,
    )
    return BearerToken(inner, token_path)


def watch_stdin(stream: IO[bytes], on_close: Callable[[], None]) -> threading.Thread:
    """Call `on_close` once when `stream` reaches EOF (the spawning panel went away)."""

    def run() -> None:
        try:
            while stream.read(65536):
                pass  # the panel never writes; discard anything that arrives
        except (OSError, ValueError):
            pass
        log.info("stdin closed: shutting down")
        on_close()

    thread = threading.Thread(target=run, name="stdin-watch", daemon=True)
    thread.start()
    return thread


def _port_in_use(host: str, port: int) -> bool:
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as s:
        # Like uvicorn: connections left in TIME_WAIT by the last server do not block the port, a listener does.
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((host, port))
        except OSError as e:
            return e.errno == errno.EADDRINUSE
    return False


def run_http(
    server: MCPServer,
    *,
    host: str,
    port: int,
    token_path: str | os.PathLike[str],
    exit_with_stdin: bool,
) -> None:
    import uvicorn

    app = build_http_app(server, token_path, host=host)
    if _port_in_use(host, port):
        # Another panel (or scripts/panel_server.sh) already serves this port: connect to it instead.
        log.error("port %s on %s is in use: ableton MCP HTTP server already running?", port, host)
        raise SystemExit(1)
    if exit_with_stdin:
        watch_stdin(sys.stdin.buffer, lambda: os.kill(os.getpid(), signal.SIGTERM))
    log.info("ableton MCP server on http://%s:%s%s (bearer token required)", host, port, MCP_PATH)
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_config=None,
        timeout_graceful_shutdown=GRACEFUL_SHUTDOWN_SECONDS,
    )
