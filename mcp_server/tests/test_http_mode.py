"""HTTP mode for the Live panel (docs/design/phase-5.md 2, 6.1): bearer token, /health, tools over streamable HTTP."""

import json
import os
import socket
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
import uvicorn
from conftest import TOKEN
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.shared._httpx_utils import create_mcp_http_client
from test_tools import DESTRUCTIVE, EXPECTED_TOOL_COUNT

from ableton_cc.http import _port_in_use, build_http_app, watch_stdin
from ableton_cc.server import create_server, parse_args
from ableton_cc.tools import TOOLS

REPO = Path(__file__).resolve().parents[2]
RESERVED_PORTS = {9890, 8765}  # the real bridge and the panel's default HTTP port


@pytest.fixture
def http_server(fake_bridge, token_file):
    """The HTTP app on a free loopback port, served by uvicorn in a background thread."""
    app = build_http_app(create_server(port=fake_bridge.port, token_path=token_file), token_file)
    config = uvicorn.Config(app, host="127.0.0.1", port=0, log_config=None, lifespan="on",
                            timeout_graceful_shutdown=1)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, name="http-mode-test", daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not server.started:
        assert thread.is_alive(), "uvicorn exited during startup"
        assert time.monotonic() < deadline, "uvicorn did not start"
        time.sleep(0.02)
    port = server.servers[0].sockets[0].getsockname()[1]
    assert port not in RESERVED_PORTS
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(10)
    assert not thread.is_alive()


def _request(url: str, method: str = "GET", headers: dict[str, str] | None = None, body: bytes | None = None):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


INIT = json.dumps({
    "jsonrpc": "2.0", "id": 1, "method": "initialize",
    "params": {"protocolVersion": "2025-06-18", "capabilities": {},
               "clientInfo": {"name": "test", "version": "0"}},
}).encode()
MCP_HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}


def test_requires_bearer_token(http_server, fake_bridge):
    status, body = _request(f"{http_server}/mcp", "POST", MCP_HEADERS, INIT)
    assert status == 401
    assert json.loads(body) == {"error": "unauthorized"}

    status, _ = _request(f"{http_server}/mcp", "POST", {**MCP_HEADERS, "Authorization": "Bearer wrong"}, INIT)
    assert status == 401
    status, _ = _request(f"{http_server}/mcp", "POST", {**MCP_HEADERS, "Authorization": f"Basic {TOKEN}"}, INIT)
    assert status == 401

    status, _ = _request(f"{http_server}/health")
    assert status == 401
    status, _ = _request(f"{http_server}/health", headers={"Authorization": "Bearer wrong"})
    assert status == 401

    status, body = _request(f"{http_server}/health", headers={"Authorization": f"Bearer {TOKEN}"})
    assert status == 200
    assert json.loads(body) == {"ok": True, "server": "ableton", "transport": "streamable-http"}
    assert fake_bridge.connections == 0  # /health never touches the bridge

    # With the token, the request reaches the MCP transport.
    status, _ = _request(f"{http_server}/mcp", "POST", {**MCP_HEADERS, "Authorization": f"Bearer {TOKEN}"}, INIT)
    assert status == 200


def test_health_challenge_proves_the_token_without_receiving_it(http_server, fake_bridge):
    import hashlib
    import hmac

    nonce = "ab" * 16
    status, body = _request(f"{http_server}/health?nonce={nonce}")  # no Authorization header
    assert status == 200
    expected = hmac.new(TOKEN.encode(), b"ableton-cc-health:" + nonce.encode(), hashlib.sha256).hexdigest()
    assert json.loads(body)["proof"] == expected
    assert fake_bridge.connections == 0
    for bad in ("xyz", "ab" * 8, "AB" * 16):  # not lowercase hex 32..128: falls back to the bearer check
        status, _ = _request(f"{http_server}/health?nonce={bad}")
        assert status == 401


def test_dns_rebinding_still_rejected(http_server):
    """The SDK's default loopback TransportSecuritySettings stay active behind the token check."""
    headers = {**MCP_HEADERS, "Authorization": f"Bearer {TOKEN}", "Host": "evil.example:80"}
    status, _ = _request(f"{http_server}/mcp", "POST", headers, INIT)
    assert status in (403, 421)
    headers = {**MCP_HEADERS, "Authorization": f"Bearer {TOKEN}", "Origin": "http://evil.example"}
    status, _ = _request(f"{http_server}/mcp", "POST", headers, INIT)
    assert status == 403


@pytest.mark.anyio
async def test_tools_over_http(http_server, fake_bridge):
    async with create_mcp_http_client(headers={"Authorization": f"Bearer {TOKEN}"}) as http_client:
        async with Client(streamable_http_client(f"{http_server}/mcp", http_client=http_client)) as client:
            tools = (await client.list_tools()).tools
            assert len(tools) == EXPECTED_TOOL_COUNT
            by_name = {t.name: t for t in tools}
            assert set(by_name) == set(TOOLS)
            assert by_name["get_track"].annotations.read_only_hint is True
            assert by_name["delete_track"].annotations.destructive_hint is True

            result = await client.call_tool("get_session_state", {})
            assert not result.is_error
    assert fake_bridge.methods == ["session.get"]

    # A second MCP session reuses the BridgeClient from the app lifespan (entered once per process).
    async with create_mcp_http_client(headers={"Authorization": f"Bearer {TOKEN}"}) as http_client:
        async with Client(streamable_http_client(f"{http_server}/mcp", http_client=http_client)) as client:
            assert not (await client.call_tool("bridge_status", {})).is_error
    assert fake_bridge.methods == ["session.get", "ping"]
    assert fake_bridge.connections == 1


def test_cli_defaults(monkeypatch):
    monkeypatch.delenv("ABLETON_CC_HTTP_PORT", raising=False)
    args = parse_args([])
    assert args.http is False

    args = parse_args(["--http"])
    assert (args.http, args.host, args.port, args.exit_with_stdin) == (True, "127.0.0.1", 8765, False)

    args = parse_args(["--http", "--port", "9001", "--host", "::1", "--exit-with-stdin"])
    assert (args.host, args.port, args.exit_with_stdin) == ("::1", 9001, True)

    monkeypatch.setenv("ABLETON_CC_HTTP_PORT", "9002")
    assert parse_args(["--http"]).port == 9002

    for bad in (["--http", "--host", "0.0.0.0"], ["--http", "--host", "192.168.1.5"], ["--port", "9001"]):
        with pytest.raises(SystemExit) as exc:
            parse_args(bad)
        assert exc.value.code == 2


def test_build_http_app_refuses_non_loopback(fake_bridge, token_file):
    server = create_server(port=fake_bridge.port, token_path=token_file)
    with pytest.raises(SystemExit):
        build_http_app(server, token_file, host="0.0.0.0")


def test_missing_token_file_exits(fake_bridge, tmp_path):
    server = create_server(port=fake_bridge.port, token_path=tmp_path / "missing")
    with pytest.raises(SystemExit, match="install.sh"):
        build_http_app(server, tmp_path / "missing")


def test_watch_stdin_fires_on_eof():
    r, w = os.pipe()
    fired = threading.Event()
    calls = []

    def on_close():
        calls.append(1)
        fired.set()

    with os.fdopen(r, "rb", buffering=0) as stream:
        thread = watch_stdin(stream, on_close)
        os.write(w, b"ignored bytes\n")
        time.sleep(0.05)
        assert not fired.is_set()
        os.close(w)
        assert fired.wait(5)
        thread.join(5)
    assert calls == [1]


def test_panel_policy_matches_settings():
    policy = json.loads((REPO / "m4l/ClaudePanel/policy.json").read_text(encoding="utf-8"))
    settings = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))
    prefix = "mcp__ableton__"
    ask = settings["permissions"]["ask"]
    assert all(name.startswith(prefix) for name in ask)
    ask_names = {name[len(prefix):] for name in ask}

    confirm = policy["confirm"]
    assert len(confirm) == len(set(confirm))
    assert set(confirm) == ask_names == DESTRUCTIVE | {"lom_set", "lom_call"}
    assert set(confirm) <= set(TOOLS)
    assert len(TOOLS) == EXPECTED_TOOL_COUNT == 56


def test_port_in_use_ignores_time_wait():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # like uvicorn
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        assert port not in RESERVED_PORTS
        assert _port_in_use("127.0.0.1", port) is True
        with socket.create_connection(("127.0.0.1", port), timeout=5) as conn:
            accepted, _ = listener.accept()
            accepted.close()  # the server closes first, so its end goes to TIME_WAIT
            assert conn.recv(1) == b""
        assert _port_in_use("127.0.0.1", port) is True  # still listening
    time.sleep(0.05)
    assert _port_in_use("127.0.0.1", port) is False
