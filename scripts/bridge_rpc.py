"""Minimal blocking JSON-RPC client for the ClaudeBridge Remote Script (used by scripts/*.py)."""

import json
import socket
from pathlib import Path

TOKEN_PATH = Path.home() / ".config/ableton-cc/token"


class BridgeError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.data = data


class BridgeClient:
    def __init__(self, host="127.0.0.1", port=9890):
        self.host = host
        self.port = port
        self._sock = None
        self._buf = b""
        self._next_id = 1

    def connect(self, timeout=5.0):
        self._sock = socket.create_connection((self.host, self.port), timeout=timeout)

    def close(self):
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def call(self, method, params=None, timeout=10.0):
        req_id = self._next_id
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
        self._sock.settimeout(timeout)
        self._sock.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        while True:
            while b"\n" not in self._buf:
                chunk = self._sock.recv(65536)
                if not chunk:
                    raise ConnectionError("bridge closed the connection")
                self._buf += chunk
            line, self._buf = self._buf.split(b"\n", 1)
            resp = json.loads(line)
            if resp.get("id") != req_id:
                continue
            if "error" in resp:
                err = resp["error"]
                raise BridgeError(err.get("code"), err.get("message"), err.get("data"))
            return resp["result"]

    def auth(self, token_path=TOKEN_PATH):
        return self.call("auth", {"token": Path(token_path).read_text().strip()})
