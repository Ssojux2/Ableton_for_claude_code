import threading
import time

import pytest
from conftest import TOKEN
from fake_bridge import DropConnection, FakeBridgeError

from ableton_cc.bridge_client import (
    BridgeClient,
    BridgeError,
    BridgeTimeout,
    BridgeUnavailable,
    timeout_for,
)
from ableton_cc.tools._common import tool_error


def test_connect_is_lazy_and_auth_comes_first(fake_bridge, bridge_client):
    assert fake_bridge.connections == 0  # constructing the client does not connect
    result = bridge_client.call("ping")
    assert result == {"echo": "ping", "params": {}}
    assert fake_bridge.connections == 1
    assert fake_bridge.auths == [TOKEN]  # token file newline stripped; fake rejects non-auth first messages
    assert bridge_client.hello == {"ok": True, "bridge_version": "fake"}

    bridge_client.call("session.get", {"a": 1})
    assert fake_bridge.connections == 1  # connection reused, no second auth
    assert fake_bridge.auths == [TOKEN]
    assert fake_bridge.requests == [
        {"method": "ping", "params": {}},
        {"method": "session.get", "params": {"a": 1}},
    ]


def test_wrong_token_is_unauthorized(fake_bridge, tmp_path):
    bad = tmp_path / "bad"
    bad.write_text("nope")
    client = BridgeClient(port=fake_bridge.port, token_path=bad)
    with pytest.raises(BridgeError) as ei:
        client.call("ping")
    assert ei.value.code == -32000
    assert str(bad) in ei.value.message
    assert fake_bridge.requests == []


def test_missing_token_file(fake_bridge, tmp_path):
    client = BridgeClient(port=fake_bridge.port, token_path=tmp_path / "missing")
    with pytest.raises(BridgeUnavailable, match="token"):
        client.call("ping")
    assert fake_bridge.connections == 0


def test_bridge_down_message(free_port, token_file):
    client = BridgeClient(port=free_port, token_path=token_file, connect_timeout=0.5)
    with pytest.raises(BridgeUnavailable) as ei:
        client.call("ping")
    msg = str(ei.value)
    assert "Live" in msg and "ClaudeBridge" in msg and str(free_port) in msg


def test_reconnects_once_when_peer_closed_idle_connection(fake_bridge, bridge_client):
    bridge_client.call("ping")
    fake_bridge.drop_connections()  # e.g. Live reloaded the Remote Script
    assert bridge_client.call("session.get") == {"echo": "session.get", "params": {}}
    assert fake_bridge.connections == 2
    assert fake_bridge.auths == [TOKEN, TOKEN]
    assert fake_bridge.methods == ["ping", "session.get"]  # sent exactly once


def test_reconnects_after_bridge_restart(fake_bridge, bridge_client):
    bridge_client.call("ping")
    fake_bridge.restart()
    bridge_client.call("ping")
    assert fake_bridge.methods == ["ping", "ping"]


class _BrokenSocket:
    """Looks alive to the pre-send check but fails on sendall."""

    def __init__(self):
        self.sends = 0

    def setblocking(self, flag):
        pass

    def settimeout(self, t):
        pass

    def recv(self, n, flags=0):
        raise BlockingIOError

    def sendall(self, data):
        self.sends += 1
        raise BrokenPipeError("broken pipe")

    def close(self):
        pass


def test_send_failure_reconnects_once_and_resends(fake_bridge, bridge_client):
    broken = _BrokenSocket()
    bridge_client._sock = broken
    assert bridge_client.call("tracks.get", {"track": 0}) == {"echo": "tracks.get", "params": {"track": 0}}
    assert broken.sends == 1
    assert fake_bridge.connections == 1
    assert fake_bridge.methods == ["tracks.get"]


def test_send_failure_then_bridge_down(free_port, token_file):
    client = BridgeClient(port=free_port, token_path=token_file, connect_timeout=0.5)
    client._sock = _BrokenSocket()
    with pytest.raises(BridgeUnavailable, match="Live"):
        client.call("ping")


def test_no_retry_when_connection_drops_while_waiting(fake_bridge, bridge_client):
    def handler(method, params):
        if method == "tracks.delete":
            raise DropConnection
        return {"ok": True}

    fake_bridge.handler = handler
    with pytest.raises(BridgeUnavailable) as ei:
        bridge_client.call("tracks.delete", {"track": 1})
    assert "may or may not" in str(ei.value) and "Live" in str(ei.value)
    assert fake_bridge.methods == ["tracks.delete"]  # not resent
    assert fake_bridge.connections == 1

    assert bridge_client.call("ping") == {"ok": True}  # next call reconnects
    assert fake_bridge.connections == 2
    assert fake_bridge.methods == ["tracks.delete", "ping"]


def test_timeout_raises_and_does_not_retry(fake_bridge, bridge_client):
    def handler(method, params):
        if method == "slow":
            time.sleep(1.0)
        return {"m": method}

    fake_bridge.handler = handler
    t0 = time.monotonic()
    with pytest.raises(BridgeTimeout, match="slow"):
        bridge_client.call("slow", timeout=0.2)
    assert time.monotonic() - t0 < 0.9
    assert fake_bridge.methods == ["slow"]

    assert bridge_client.call("ping") == {"m": "ping"}  # fresh connection, no stale reply mixed in
    assert fake_bridge.connections == 2


def test_error_response_maps_to_bridge_error(fake_bridge, bridge_client):
    def handler(method, params):
        raise FakeBridgeError(-32602, "track: expected int, got str", {"key": "track"})

    fake_bridge.handler = handler
    with pytest.raises(BridgeError) as ei:
        bridge_client.call("tracks.get", {"track": "x"})
    assert ei.value.code == -32602
    assert ei.value.message == "track: expected int, got str"
    assert ei.value.data == {"key": "track"}
    # the connection survives an error response
    fake_bridge.handler = lambda m, p: {"ok": True}
    bridge_client.call("ping")
    assert fake_bridge.connections == 1


def test_tool_error_text():
    live = BridgeError(-32003, "live error", {
        "type": "RuntimeError", "message": "Invalid loop end\nmore detail", "traceback": "Traceback ...",
    })
    assert str(tool_error(live)) == "[-32003] live error: RuntimeError: Invalid loop end"
    assert str(tool_error(BridgeError(-32004, "busy"))) == "[-32004] busy"
    assert str(tool_error(BridgeError(-32601, "method not found: x", {"type": "ignored"}))) == "[-32601] method not found: x"
    assert str(tool_error(BridgeTimeout("too slow"))) == "too slow"
    assert str(tool_error(BridgeUnavailable("Is Live running?"))) == "Is Live running?"


def test_method_timeouts():
    assert timeout_for("batch") == 35
    assert timeout_for("session.overview") == 15
    assert timeout_for("notes.add") == 20
    assert timeout_for("notes.get") == 20
    assert timeout_for("tracks.get") == 15
    assert timeout_for("ping") == 15


def test_concurrent_calls_are_serialized(fake_bridge, bridge_client):
    fake_bridge.handler = lambda m, p: {"n": p["n"]}
    results = {}

    def worker(n):
        results[n] = bridge_client.call("echo", {"n": n})

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(16)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(5)
    assert results == {n: {"n": n} for n in range(16)}
    assert fake_bridge.connections == 1
