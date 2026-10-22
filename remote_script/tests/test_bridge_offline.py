"""Offline tests for ClaudeBridge: run the real socket/queue/auth code against stub Live modules (fake_live).

    uv run --python 3.11 python -m unittest discover -s remote_script/tests -v
"""

import json
import os
import socket
import sys
import tempfile
import threading
import time
import unittest

import fake_live  # noqa: E402  (installs stub Live/_Framework modules)
from fake_live import FakeCInstance, Track  # noqa: E402

from ClaudeBridge import config  # noqa: E402
from ClaudeBridge import create_instance  # noqa: E402


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Client:
    def __init__(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.buf = b""
        self.next_id = 1

    def send_raw(self, data):
        self.sock.sendall(data)

    def read(self):
        while b"\n" not in self.buf:
            chunk = self.sock.recv(65536)
            if not chunk:
                return None
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def call(self, method, params=None):
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        self.next_id += 1
        if params is not None:
            msg["params"] = params
        self.send_raw((json.dumps(msg) + "\n").encode())
        return self.read()

    def close(self):
        self.sock.close()


class BridgeOfflineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.token = "test-token-123"
        token_path = os.path.join(self.tmp.name, "token")
        with open(token_path, "w") as f:
            f.write(self.token + "\n")
        self._saved = {k: getattr(config, k) for k in ("TOKEN_PATH", "PORT", "LOG_DIR", "LOG_FILE", "METHOD_TIMEOUTS")}
        config.TOKEN_PATH = token_path
        config.PORT = _free_port()
        config.LOG_DIR = self.tmp.name
        config.LOG_FILE = os.path.join(self.tmp.name, "bridge.log")
        config.METHOD_TIMEOUTS = dict(self._saved["METHOD_TIMEOUTS"])
        self.c_instance = FakeCInstance()
        self.bridge = create_instance(self.c_instance)
        self.ticking = threading.Event()
        self.ticking.set()
        self.stop_ticks = threading.Event()
        self.tick_thread = threading.Thread(target=self._tick, daemon=True)
        self.tick_thread.start()

    def _tick(self):
        # Stands in for Live's main thread calling update_display.
        while not self.stop_ticks.is_set():
            if self.ticking.is_set():
                self.bridge.update_display()
            time.sleep(0.02)

    def tearDown(self):
        self.stop_ticks.set()
        self.tick_thread.join(1)
        self.bridge.disconnect()
        for k, v in self._saved.items():
            setattr(config, k, v)
        self.tmp.cleanup()

    def authed_client(self):
        c = Client(config.PORT)
        resp = c.call("auth", {"token": self.token})
        self.assertTrue(resp["result"]["ok"])
        return c

    def test_auth_rejects_wrong_token_and_closes(self):
        c = Client(config.PORT)
        resp = c.call("auth", {"token": "nope"})
        self.assertEqual(resp["error"]["code"], -32000)
        self.assertIsNone(c.read())
        c.close()

    def test_first_message_must_be_auth(self):
        c = Client(config.PORT)
        resp = c.call("ping")
        self.assertEqual(resp["error"]["code"], -32000)
        c.close()

    def test_auth_and_ping(self):
        c = self.authed_client()
        resp = c.call("ping")
        self.assertTrue(resp["result"]["pong"])
        self.assertEqual(resp["result"]["tracks"], 2)
        self.assertEqual(resp["result"]["live_version"], "12.4.6")
        c.close()

    def test_errors(self):
        c = self.authed_client()
        self.assertEqual(c.call("nope")["error"]["code"], -32601)
        self.assertEqual(c.call("ping", [1])["error"]["code"], -32602)
        c.send_raw(b"{not json\n")
        self.assertEqual(c.read()["error"]["code"], -32700)
        self.assertEqual(c.call("probe.functional", {"stage": "bogus"})["error"]["code"], -32602)
        c.close()

    def test_capabilities_reports_missing_classes(self):
        c = self.authed_client()
        checks = c.call("probe.capabilities")["result"]["checks"]
        self.assertEqual(checks["Song.begin_undo_step"], {"exists": True, "kind": "method"})
        self.assertEqual(checks["Song.root_note"], {"exists": True, "kind": "property"})
        self.assertFalse(checks["Song.move_device"]["exists"])
        self.assertEqual(checks["Clip.add_new_notes"]["kind"], "missing")
        c.close()

    def test_cleanup_removes_only_probe_tracks(self):
        song = self.bridge.song()
        song.tracks.append(Track(song, "CC_PROBE_MIDI"))
        song.tracks.append(Track(song, "CC_PROBE_AUDIO"))
        c = self.authed_client()
        result = c.call("probe.functional", {"stage": "cleanup"})["result"]
        self.assertEqual(result["checks"][0]["detail"]["deleted"], 2)
        self.assertEqual([t.name for t in song.tracks], ["1-MIDI", "2-MIDI"])
        c.close()

    def test_timeout_abandons_job(self):
        config.METHOD_TIMEOUTS["ping"] = 0.2
        self.ticking.clear()
        c = self.authed_client()
        self.assertEqual(c.call("ping")["error"]["code"], -32001)
        self.ticking.set()
        time.sleep(0.1)
        self.assertTrue(c.call("auth", {"token": self.token})["result"]["ok"])  # connection still usable
        c.close()

    def test_disconnect_frees_port(self):
        c = self.authed_client()
        self.bridge.disconnect()
        self.assertIsNone(c.read())
        c.close()
        # A fresh instance (as after a Live restart) can bind the same port again.
        self.bridge = create_instance(FakeCInstance())
        c2 = self.authed_client()
        self.assertTrue(c2.call("ping")["result"]["pong"])
        c2.close()

    def test_private_method_names_rejected(self):
        with self.assertRaises(ValueError):
            self.bridge._dispatcher.register("probe._secret", lambda p: None)


if __name__ == "__main__":
    unittest.main()
