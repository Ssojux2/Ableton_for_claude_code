"""Blocking JSON-RPC client for the ClaudeBridge Remote Script running inside Ableton Live.

Wire format: newline-delimited JSON-RPC 2.0 over TCP on 127.0.0.1. The first message on a
connection must be ``auth`` with the token from the token file. One connection is shared and
serialized with a lock (the bridge handles one request at a time per connection anyway).
"""

from __future__ import annotations

import json
import logging
import os
import socket
import threading
from typing import Any

log = logging.getLogger(__name__)

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9890
DEFAULT_TOKEN_PATH = "~/.config/ableton-cc/token"

# Socket timeouts in seconds (= the bridge's own per-method timeout + 5).
DEFAULT_TIMEOUT = 15.0
TIMEOUTS = {"batch": 35.0, "session.overview": 15.0, "notes.*": 20.0, "browser.*": 25.0}

# The bridge refuses a longer request line and closes the connection (MAX_LINE_BYTES in ClaudeBridge/config.py).
MAX_REQUEST_BYTES = 1024 * 1024

UNAUTHORIZED = -32000


class BridgeError(Exception):
    """A JSON-RPC error response from the bridge."""

    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(f"[{code}] {message}")
        self.code = code
        self.message = message
        self.data = data


class BridgeUnavailable(Exception):
    """The bridge could not be reached, or the connection broke."""


class BridgeTimeout(Exception):
    """The bridge did not answer within the socket timeout."""


class RequestTooLarge(Exception):
    """The encoded request is over the bridge's line limit; nothing was sent."""


def timeout_for(method: str) -> float:
    if method in TIMEOUTS:
        return TIMEOUTS[method]
    prefix = method.split(".", 1)[0] + ".*"
    return TIMEOUTS.get(prefix, DEFAULT_TIMEOUT)


class BridgeClient:
    """Lazily connected, thread-safe client. ``call`` connects and authenticates on first use."""

    def __init__(
        self,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        token_path: str | os.PathLike[str] = DEFAULT_TOKEN_PATH,
        connect_timeout: float = 3.0,
    ):
        self.host = host
        self.port = port
        self.token_path = os.path.expanduser(os.fspath(token_path))
        self.connect_timeout = connect_timeout
        self._lock = threading.Lock()
        self._sock: socket.socket | None = None
        self._buf = b""
        self._next_id = 1
        self.hello: dict[str, Any] | None = None  # result of the last successful auth

    # ------------------------------------------------------------------ public

    def call(self, method: str, params: dict[str, Any] | None = None, timeout: float | None = None) -> Any:
        """Send one request and wait for its response.

        If sending fails (stale or broken connection) the client reconnects once and resends:
        the bridge never saw the request. Once the request is sent, nothing is retried, because
        it may already have run in Live.
        """
        if timeout is None:
            timeout = timeout_for(method)
        with self._lock:
            req_id = self._take_id()
            data = _encode({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}})
            size = len(data) - 1  # the bridge counts the line without its newline
            if size > MAX_REQUEST_BYTES:
                raise RequestTooLarge(
                    f"request too large ({size} bytes > {MAX_REQUEST_BYTES}); split the batch or send fewer notes "
                    "per call. Nothing was sent."
                )
            self._send_with_reconnect(data, timeout)
            return self._await(req_id, method, timeout)

    def close(self) -> None:
        with self._lock:
            self._drop()

    # ---------------------------------------------------------------- internal

    def _take_id(self) -> int:
        req_id = self._next_id
        self._next_id += 1
        return req_id

    def _unavailable_message(self) -> str:
        return (
            f"ClaudeBridge not reachable at {self.host}:{self.port}. Is Live running with the "
            "ClaudeBridge control surface selected? (bash scripts/install.sh)"
        )

    def _send_with_reconnect(self, data: bytes, timeout: float) -> None:
        for attempt in (1, 2):
            if self._sock is not None and self._peer_closed():
                log.info("bridge connection was closed by the peer; reconnecting")
                self._drop()
            if self._sock is None:
                self._connect()
            assert self._sock is not None
            try:
                self._sock.settimeout(timeout)
                self._sock.sendall(data)
                return
            except OSError as e:
                log.info("send to bridge failed (%s); attempt %d", e, attempt)
                self._drop()
        raise BridgeUnavailable(self._unavailable_message())

    def _peer_closed(self) -> bool:
        """Non-blocking check for EOF on an idle connection (Live restarted, set reloaded)."""
        sock = self._sock
        if sock is None:
            return True
        try:
            sock.setblocking(False)
            try:
                chunk = sock.recv(1, socket.MSG_PEEK)
            finally:
                sock.setblocking(True)
        except (BlockingIOError, InterruptedError):
            return False
        except OSError:
            return True
        return chunk == b""

    def _connect(self) -> None:
        token = self._read_token()
        try:
            sock = socket.create_connection((self.host, self.port), timeout=self.connect_timeout)
        except OSError as e:
            log.info("connect to %s:%d failed: %s", self.host, self.port, e)
            raise BridgeUnavailable(self._unavailable_message()) from e
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self._sock = sock
        self._buf = b""
        req_id = self._take_id()
        try:
            sock.settimeout(self.connect_timeout + 5.0)
            sock.sendall(_encode({"jsonrpc": "2.0", "id": req_id, "method": "auth", "params": {"token": token}}))
            resp = self._read_response(req_id)
        except (OSError, ConnectionError, ValueError) as e:
            self._drop()
            raise BridgeUnavailable(self._unavailable_message()) from e
        if "error" in resp:
            self._drop()
            err = resp["error"] or {}
            code = err.get("code", UNAUTHORIZED)
            message = err.get("message", "unauthorized")
            if code == UNAUTHORIZED:
                message = (
                    f"{message}: ClaudeBridge rejected the token in {self.token_path}. "
                    "Re-run bash scripts/install.sh, then reopen the Live set."
                )
            raise BridgeError(code, message, err.get("data"))
        self.hello = resp.get("result")
        log.info("connected to ClaudeBridge at %s:%d (%s)", self.host, self.port, self.hello)

    def _read_token(self) -> str:
        try:
            with open(self.token_path, encoding="utf-8") as f:
                token = f.read().strip()
        except OSError as e:
            raise BridgeUnavailable(
                f"ClaudeBridge token not found at {self.token_path}. Run bash scripts/install.sh "
                "and select ClaudeBridge as a control surface in Live."
            ) from e
        if not token:
            raise BridgeUnavailable(f"ClaudeBridge token file {self.token_path} is empty. Run bash scripts/install.sh.")
        return token

    def _await(self, req_id: int, method: str, timeout: float) -> Any:
        try:
            resp = self._read_response(req_id)
        except socket.timeout as e:
            self._drop()
            raise BridgeTimeout(
                f"ClaudeBridge did not answer '{method}' within {timeout:g}s. It may still run in Live; "
                "check the current state with a get_* tool before retrying."
            ) from e
        except (OSError, ConnectionError, ValueError) as e:
            self._drop()
            raise BridgeUnavailable(
                f"Connection to ClaudeBridge was lost while waiting for '{method}'; it may or may not "
                "have run. Is Live still running? Check the state with a get_* tool before retrying."
            ) from e
        if "error" in resp:
            err = resp["error"] or {}
            raise BridgeError(err.get("code", -32603), err.get("message", "unknown error"), err.get("data"))
        return resp.get("result")

    def _read_response(self, req_id: int) -> dict[str, Any]:
        assert self._sock is not None
        while True:
            while b"\n" not in self._buf:
                chunk = self._sock.recv(65536)
                if not chunk:
                    raise ConnectionError("bridge closed the connection")
                self._buf += chunk
            line, self._buf = self._buf.split(b"\n", 1)
            if not line.strip():
                continue
            resp = json.loads(line.decode("utf-8"))
            if not isinstance(resp, dict):
                continue
            if resp.get("id") == req_id:
                return resp
            if resp.get("id") is None and "error" in resp:
                return resp  # connection-level error (e.g. message too large)
            log.debug("ignoring unrelated bridge message: %s", line[:200])

    def _drop(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
        self._sock = None
        self._buf = b""


def _encode(obj: dict[str, Any]) -> bytes:
    return (json.dumps(obj, separators=(",", ":")) + "\n").encode("utf-8")
