# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Undo-step experiments for escalation 001 (run on an empty set with ClaudeBridge >= the undo-mode build).

    uv run --python 3.11 scripts/undo_experiments.py

For each bridge undo mode (none / per_job / deferred_end) it runs a few scenarios, each starting
from a closed undo step (undo + redo), and records the track list after one undo. Temporary
tracks are named CC_UNDO_*. Results go to docs/undo-experiments.json and stdout.
"""

import json
import sys
import threading
import time
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

PREFIX = "CC_UNDO_"
OUT = Path(__file__).resolve().parent.parent / "docs/undo-experiments.json"
PAUSE = 0.3


class Runner:
    def __init__(self, client):
        self.c = client

    def call(self, method, params=None):
        return self.c.call(method, params or {}, timeout=20.0)

    def tracks(self):
        out = []
        for t in self.call("session.overview", {"include_clips": False})["tracks"]:
            if t["name"].startswith(PREFIX):
                out.append({"name": t["name"], "vol": t["vol"], "pan": t["pan"]})
        return out

    def names(self):
        return [t["name"] for t in self.tracks()]

    def index_of(self, name):
        for t in self.call("session.overview", {"include_clips": False})["tracks"]:
            if t["name"] == name:
                return t["i"]
        raise LookupError(name)

    def transport(self, action):
        self.call("session.transport", {"action": action})
        time.sleep(PAUSE)

    def close_step(self):
        """undo + redo: leaves the set as it was but closes Live's open undo step."""
        if self.call("session.get")["can_undo"]:
            self.transport("undo")
            self.transport("redo")

    def create(self, name, kind="midi"):
        self.call("tracks.create", {"kind": kind, "name": name})
        time.sleep(PAUSE)

    def cleanup(self):
        mode = self.call("bridge.undo_mode")["mode"]
        self.call("bridge.undo_mode", {"mode": "per_job"})
        for t in reversed(self.call("session.overview", {"include_clips": False})["tracks"]):
            if t["name"].startswith(PREFIX):
                self.call("tracks.delete", {"track": t["i"]})
                time.sleep(0.1)
        time.sleep(PAUSE)
        self.close_step()
        self.call("bridge.undo_mode", {"mode": mode})


def scenarios(r):
    def s1_requests():
        r.create(PREFIX + "X")
        r.create(PREFIX + "Y")
        return {"expect_bracketed": [PREFIX + "X"]}

    def s2_batch_with_params():
        r.create(PREFIX + "X")
        r.call("batch", {"ops": [
            {"method": "tracks.create", "params": {"kind": "audio", "name": PREFIX + "A"}},
            {"method": "tracks.set", "params": {"track": "$0.path", "volume_db": -6.0, "pan": 0.3}},
        ]})
        time.sleep(PAUSE)
        return {"expect_bracketed": [PREFIX + "X"]}

    def s3_reads_between():
        r.create(PREFIX + "X")
        r.call("session.overview")
        r.call("tracks.get", {"track": -1})
        r.call("lom.get", {"path": "live_set", "props": ["tempo"]})
        time.sleep(PAUSE)
        return {"expect_bracketed": []}

    def s4_open_step_before_bracket():
        mode = r.call("bridge.undo_mode")["mode"]
        r.call("bridge.undo_mode", {"mode": "none"})
        r.create(PREFIX + "X")  # unbracketed change leaves Live's step open
        r.call("bridge.undo_mode", {"mode": mode})
        r.create(PREFIX + "Y")
        return {"expect_bracketed": [PREFIX + "X"], "note": "does begin_undo_step close an already-open step?"}

    def s5_back_to_back():
        r.call("tracks.create", {"kind": "midi", "name": PREFIX + "X"})
        r.call("tracks.create", {"kind": "midi", "name": PREFIX + "Y"})  # no pause: may share a tick
        time.sleep(PAUSE)
        return {"expect_bracketed": [PREFIX + "X"]}

    def s6_duplicate():
        r.create(PREFIX + "X")
        r.close_step()
        r.call("tracks.duplicate", {"track": r.index_of(PREFIX + "X")})
        time.sleep(PAUSE)
        return {"expect_bracketed": [PREFIX + "X"]}

    def s7_duplicate_in_batch():
        r.create(PREFIX + "X")
        r.close_step()
        r.call("batch", {"ops": [
            {"method": "tracks.duplicate", "params": {"track": r.index_of(PREFIX + "X")}},
            {"method": "tracks.set", "params": {"track": "$0.path", "name": PREFIX + "D"}},
        ]})
        time.sleep(PAUSE)
        return {"expect_bracketed": [PREFIX + "X"]}

    def s8_two_clients_same_tick():
        clients = [BridgeClient(), BridgeClient()]
        for c in clients:
            c.connect()
            c.auth()
        barrier = threading.Barrier(2)

        def send(c, name):
            barrier.wait()
            c.call("tracks.create", {"kind": "midi", "name": name}, timeout=20.0)

        threads = [threading.Thread(target=send, args=(c, PREFIX + n)) for c, n in zip(clients, ("X", "Y"))]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        for c in clients:
            c.close()
        time.sleep(PAUSE)
        return {"expect_one_left": True}

    if r.call("bridge.undo_mode")["mode"] == "deferred_end":
        extra = [("s6_duplicate", s6_duplicate), ("s7_duplicate_in_batch", s7_duplicate_in_batch),
                 ("s8_two_clients_same_tick", s8_two_clients_same_tick)]
    else:
        extra = []
    return [("s1_requests", s1_requests), ("s2_batch_with_params", s2_batch_with_params),
            ("s3_reads_between", s3_reads_between), ("s4_open_step_before_bracket", s4_open_step_before_bracket),
            ("s5_back_to_back", s5_back_to_back)] + extra


def main():
    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    r = Runner(client)
    try:
        r.call("bridge.undo_mode")
    except BridgeError:
        print("this bridge has no bridge.undo_mode; open a new Live set to load the new code", file=sys.stderr)
        return 2
    results = {"bridge": hello, "runs": []}
    results["default_mode"] = r.call("bridge.undo_mode")["mode"]
    print(f"default undo mode: {results['default_mode']}")
    tracks0 = r.call("ping")["tracks"]
    try:
        r.cleanup()
        for mode in ("none", "per_job", "deferred_end"):
            r.call("bridge.undo_mode", {"mode": mode})
            for name, fn in scenarios(r):
                r.close_step()
                entry = {"mode": mode, "scenario": name}
                try:
                    entry.update(fn())
                    entry["before_undo"] = r.tracks()
                    r.transport("undo")
                    entry["after_undo_1"] = r.tracks()
                    r.transport("undo")
                    entry["after_undo_2"] = r.tracks()
                    left = [t["name"] for t in entry["after_undo_1"]]
                    if entry.get("expect_one_left"):
                        entry["ok_bracketed"] = len(left) == 1 and not entry["after_undo_2"]
                    else:
                        entry["ok_bracketed"] = left == entry["expect_bracketed"]
                except BridgeError as e:
                    entry["error"] = f"{e.code}: {e.message}"
                results["runs"].append(entry)
                after1 = [t["name"].replace(PREFIX, "") for t in entry.get("after_undo_1", [])]
                before = [t["name"].replace(PREFIX, "") for t in entry.get("before_undo", [])]
                print(f"{mode:13} {name:30} before={before} undo1={after1} "
                      f"ok={entry.get('ok_bracketed')} {entry.get('error', '')}", flush=True)
                r.cleanup()
    finally:
        try:
            r.cleanup()
            r.call("bridge.undo_mode", {"mode": results["default_mode"]})
            results["tracks"] = {"start": tracks0, "end": r.call("ping")["tracks"]}
            print(f"tracks {tracks0} -> {results['tracks']['end']}")
        finally:
            client.close()
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
