"""In-process stand-in for the ClaudeBridge Remote Script: line-delimited JSON-RPC over TCP.

Mirrors the real server's wire behavior (remote_script/ClaudeBridge/server.py): the first message
must be `auth` with the right token, otherwise -32000 is sent and the connection closed.
"""

from __future__ import annotations

import json
import socket
import threading
import time
from typing import Any, Callable

UNAUTHORIZED = -32000
INTERNAL_ERROR = -32603


class FakeBridgeError(Exception):
    """Raise from a handler to send a JSON-RPC error response."""

    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


class DropConnection(Exception):
    """Raise from a handler to close the connection without answering."""


def echo_handler(method: str, params: dict[str, Any]) -> Any:
    return {"echo": method, "params": params}


Handler = Callable[[str, dict[str, Any]], Any]


class FakeBridge:
    def __init__(self, token: str, handler: Handler | None = None, port: int = 0):
        self.token = token
        self.handler: Handler = handler or echo_handler
        self.requests: list[dict[str, Any]] = []  # non-auth requests, in arrival order
        self.auths: list[Any] = []  # tokens given to `auth`
        self.connections = 0
        self._port = port
        self._sock: socket.socket | None = None
        self._conns: set[socket.socket] = set()
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def port(self) -> int:
        return self._port

    @property
    def methods(self) -> list[str]:
        return [r["method"] for r in self.requests]

    def start(self) -> "FakeBridge":
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", self._port))
        sock.listen(8)
        sock.settimeout(0.05)
        self._port = sock.getsockname()[1]
        self._sock = sock
        self._stop.clear()
        self._thread = threading.Thread(target=self._accept_loop, name="fake-bridge-accept", daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(2)
            self._thread = None
        if self._sock is not None:
            self._sock.close()
            self._sock = None
        self.drop_connections()

    def restart(self) -> None:
        self.stop()
        self.start()

    def drop_connections(self) -> None:
        """Close every client connection from the server side (like Live reloading the script)."""
        with self._lock:
            conns = list(self._conns)
            self._conns.clear()
        for conn in conns:
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            conn.close()
        time.sleep(0.05)  # let the FIN reach the client

    # ---------------------------------------------------------------- server

    def _accept_loop(self) -> None:
        assert self._sock is not None
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with self._lock:
                self._conns.add(conn)
                self.connections += 1
            threading.Thread(target=self._serve, args=(conn,), name="fake-bridge-conn", daemon=True).start()

    def _serve(self, conn: socket.socket) -> None:
        buf = b""
        authed = False
        try:
            while True:
                chunk = conn.recv(65536)
                if not chunk:
                    return
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if not line.strip():
                        continue
                    msg = json.loads(line)
                    req_id = msg.get("id")
                    method = msg.get("method")
                    params = msg.get("params") or {}
                    if not authed:
                        self.auths.append(params.get("token"))
                        if method != "auth" or params.get("token") != self.token:
                            self._send(conn, {"jsonrpc": "2.0", "id": req_id,
                                              "error": {"code": UNAUTHORIZED, "message": "unauthorized"}})
                            return
                        authed = True
                        self._send(conn, {"jsonrpc": "2.0", "id": req_id,
                                          "result": {"ok": True, "bridge_version": "fake"}})
                        continue
                    self.requests.append({"method": method, "params": params})
                    try:
                        result = self.handler(method, params)
                    except DropConnection:
                        return
                    except FakeBridgeError as e:
                        err = {"code": e.code, "message": e.message}
                        if e.data is not None:
                            err["data"] = e.data
                        self._send(conn, {"jsonrpc": "2.0", "id": req_id, "error": err})
                        continue
                    except Exception as e:  # noqa: BLE001
                        self._send(conn, {"jsonrpc": "2.0", "id": req_id,
                                          "error": {"code": INTERNAL_ERROR, "message": str(e)}})
                        continue
                    self._send(conn, {"jsonrpc": "2.0", "id": req_id, "result": result})
        except OSError:
            return
        finally:
            with self._lock:
                self._conns.discard(conn)
            try:
                conn.close()
            except OSError:
                pass

    @staticmethod
    def _send(conn: socket.socket, obj: dict[str, Any]) -> None:
        conn.sendall((json.dumps(obj) + "\n").encode("utf-8"))
