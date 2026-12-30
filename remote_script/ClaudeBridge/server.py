import hmac
import json
import socket
import threading
import time

from . import config
from .dispatcher import (
    INTERNAL_ERROR,
    INVALID_PARAMS,
    INVALID_REQUEST,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    UNAUTHORIZED,
    RpcError,
)


def _read_token():
    try:
        with open(config.TOKEN_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def _error(req_id, code, message, data=None):
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


class BridgeServer:
    """Accepts local TCP connections and spawns one ClientSession reader thread per client."""

    def __init__(self, dispatcher, logger, hello_info):
        self._dispatcher = dispatcher
        self._log = logger
        self._hello_info = hello_info  # dict returned with a successful auth
        self._stop = threading.Event()
        self._sock = None
        self._accept_thread = None
        self._sessions = set()
        self._sessions_lock = threading.Lock()

    @property
    def stopping(self):
        return self._stop.is_set()

    def start(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((config.HOST, config.PORT))
            sock.listen(8)
            sock.settimeout(config.ACCEPT_POLL)
        except OSError as e:
            self._log.error("could not listen on %s:%d: %s" % (config.HOST, config.PORT, e))
            return False
        self._sock = sock
        self._accept_thread = threading.Thread(target=self._accept_loop, name="ClaudeBridge-accept", daemon=True)
        self._accept_thread.start()
        self._log.info("listening on %s:%d" % (config.HOST, config.PORT))
        return True

    def _accept_loop(self):
        while not self._stop.is_set():
            try:
                conn, addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            session = ClientSession(self, conn, addr)
            with self._sessions_lock:
                self._sessions.add(session)
            session.start()

    def forget(self, session):
        with self._sessions_lock:
            self._sessions.discard(session)

    def stop(self):
        self._stop.set()
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
        with self._sessions_lock:
            sessions = list(self._sessions)
        for session in sessions:
            session.close()
        if self._accept_thread is not None:
            self._accept_thread.join(config.JOIN_TIMEOUT)
        for session in sessions:
            session.join(config.JOIN_TIMEOUT)
        self._log.info("server stopped")


class ClientSession:
    def __init__(self, server, conn, addr):
        self._server = server
        self._conn = conn
        self._addr = addr
        self._log = server._log
        self._dispatcher = server._dispatcher
        self._write_lock = threading.Lock()
        self._authed = False
        self._closed = False
        self._thread = threading.Thread(target=self._run, name="ClaudeBridge-client-%s:%s" % addr, daemon=True)

    def start(self):
        self._log.info("client connected %s:%s" % self._addr)
        self._thread.start()

    def join(self, timeout):
        self._thread.join(timeout)

    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            self._conn.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self._conn.close()
        except OSError:
            pass

    def send(self, obj):
        data = (json.dumps(obj, separators=(",", ":"), default=str) + "\n").encode("utf-8")
        with self._write_lock:
            self._conn.sendall(data)

    def _run(self):
        self._conn.settimeout(config.READ_POLL)
        connected_at = time.monotonic()
        buf = b""
        try:
            while not self._server.stopping and not self._closed:
                if not self._authed and time.monotonic() - connected_at > config.AUTH_DEADLINE:
                    self._log.warn("auth deadline passed for %s:%s" % self._addr)
                    break
                try:
                    chunk = self._conn.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if line.strip() and not self._handle_line(line):
                        return
                if len(buf) > config.MAX_LINE_BYTES:
                    self.send(_error(None, INVALID_REQUEST, "message too large"))
                    break
        except OSError as e:
            if not self._closed:
                self._log.info("client %s:%s socket error: %s" % (self._addr[0], self._addr[1], e))
        finally:
            self.close()
            self._server.forget(self)
            self._log.info("client disconnected %s:%s" % self._addr)

    def _handle_line(self, line):
        """Handle one line. Returns False when the connection must close."""
        if len(line) > config.MAX_LINE_BYTES:
            self.send(_error(None, INVALID_REQUEST, "message too large"))
            return False
        msg = None
        try:
            try:
                msg = json.loads(line.decode("utf-8"))
            except (ValueError, RecursionError):  # RecursionError: nested too deep
                self.send(_error(None, PARSE_ERROR, "parse error"))
                return self._authed
            return self._handle_message(msg)
        except OSError:
            raise  # the socket is gone; _run ends the session
        except Exception:
            self._log.exception("unexpected error while handling a message")
            req_id = msg.get("id") if isinstance(msg, dict) else None
            if not isinstance(req_id, (int, float, str)):
                req_id = None
            self.send(_error(req_id, INTERNAL_ERROR, "internal error"))
            return self._authed

    def _handle_message(self, msg):
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            self.send(_error(msg.get("id") if isinstance(msg, dict) else None, INVALID_REQUEST, "invalid request"))
            return self._authed
        method = msg["method"]
        params = msg.get("params")
        has_id = "id" in msg
        req_id = msg.get("id")
        if params is None:
            params = {}
        if not isinstance(params, dict):
            if has_id:
                self.send(_error(req_id, INVALID_PARAMS, "params must be an object"))
            return self._authed

        if not self._authed:
            return self._handle_auth(req_id, method, params)
        if method == "auth":
            if has_id:
                self.send({"jsonrpc": "2.0", "id": req_id, "result": dict(self._server._hello_info, ok=True)})
            return True
        if not has_id:
            return True  # notifications are ignored in this version
        if not self._dispatcher.has(method):
            self.send(_error(req_id, METHOD_NOT_FOUND, "method not found: %s" % method))
            return True
        try:
            result = self._dispatcher.call(method, params)
        except RpcError as e:
            self.send(_error(req_id, e.code, e.message, e.data))
            return True
        self.send({"jsonrpc": "2.0", "id": req_id, "result": result})
        return True

    def _handle_auth(self, req_id, method, params):
        token = _read_token()
        given = params.get("token")
        ok = (
            method == "auth"
            and token
            and isinstance(given, str)
            # surrogatepass: a lone surrogate must compare unequal, not raise. The token file is strict UTF-8.
            and hmac.compare_digest(given.encode("utf-8", "surrogatepass"), token.encode("utf-8"))
        )
        if not ok:
            self._log.warn("auth failed for %s:%s" % self._addr)
            self.send(_error(req_id, UNAUTHORIZED, "unauthorized"))
            return False
        self._authed = True
        self.send({"jsonrpc": "2.0", "id": req_id, "result": dict(self._server._hello_info, ok=True)})
        return True
