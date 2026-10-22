# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Phase 1 smoke test against a running Live with ClaudeBridge (use an empty set).

    uv run --python 3.11 scripts/smoke_live.py

Every step is a separate request (separate Live tick). Temporary objects are named CC_SMOKE_* and
removed at the end; the set's track and scene counts must be unchanged afterwards.
"""

import sys
import time

from bridge_rpc import BridgeClient, BridgeError

PREFIX = "CC_SMOKE_"


class Smoke:
    def __init__(self, client):
        self.c = client
        self.results = []

    def call(self, method, params=None, timeout=15.0):
        return self.c.call(method, params or {}, timeout=timeout)

    def check(self, name, ok, evidence=""):
        status = "pass" if ok else "fail"
        self.results.append((status, name, evidence))
        print(f"[{status}] {name} — {evidence}", flush=True)
        return ok

    def step(self, name, fn):
        try:
            fn()
        except BridgeError as e:
            detail = e.data.get("message") if isinstance(e.data, dict) else ""
            self.check(name, False, f"BridgeError {e.code}: {e.message} {detail or ''}".strip())
        except Exception as e:  # noqa: BLE001 - report and keep going
            self.check(name, False, f"{type(e).__name__}: {e}")

    def expect_invalid(self, name, method, params):
        try:
            self.call(method, params)
        except BridgeError as e:
            return self.check(name, e.code == -32602, f"code {e.code}: {e.message}")
        return self.check(name, False, "call succeeded")

    def track_index(self, name):
        for t in self.call("session.overview", {"include_clips": False})["tracks"]:
            if t["name"] == name:
                return t["i"]
        return None

    def track_names(self):
        return [t["name"] for t in self.call("session.overview", {"include_clips": False})["tracks"]]


def run(s):
    st = {}

    def baseline():
        st["tracks0"] = s.call("ping")["tracks"]
        ov = s.call("session.overview", {"include_clips": False})
        st["scenes0"] = ov["counts"]["scenes"]
        st["returns0"] = ov["counts"]["returns"]
        state = s.call("session.get")
        st["state0"] = state
        mode = s.call("bridge.undo_mode")["mode"]
        s.check("1 baseline", mode == "deferred_end",
                f"tracks={st['tracks0']} scenes={st['scenes0']} returns={st['returns0']} undo_mode={mode}")

    def create_track():
        t = s.call("tracks.create", {"kind": "midi", "name": PREFIX + "MIDI"})
        st["n"] = t["index"]
        s.check("2 tracks.create midi", t["kind"] == "midi" and t["name"] == PREFIX + "MIDI"
                and t["path"] == f"live_set tracks {t['index']}", t["path"])

    def set_track():
        t = s.call("tracks.set", {"track": st["n"], "mute": True, "volume_db": -6.0, "pan": -0.25, "color_index": 5})
        s.check("3 tracks.set volume_db/mute/pan/color", t["volume"]["text"] == "-6.0 dB" and t["mute"]
                and t["color_index"] == 5, f"vol={t['volume']['text']} pan={t['pan']['text']} color={t['color_index']}")
        s.call("tracks.set", {"track": st["n"], "mute": False})

    def session_clip_and_notes():
        clip = s.call("clips.create_session", {"track": st["n"], "slot": 0, "length_beats": 16,
                                               "name": PREFIX + "CLIP"})
        st["clip"] = clip["path"]
        s.check("4a clips.create_session path (session clip canonical_parent)",
                clip["path"] == f"live_set tracks {st['n']} clip_slots 0 clip", clip["path"])
        notes = [{"pitch": p, "start": bar * 4.0, "duration": 4.0, "velocity": 90}
                 for bar in range(4) for p in (48, 51, 55)]
        notes[0]["probability"] = 0.5
        added = s.call("notes.add", {"clip": st["clip"], "notes": notes})
        got = s.call("notes.get", {"clip": st["clip"]})
        probabilities = [n.get("probability", 1.0) for n in got["notes"]]
        st["note_ids"] = [n["id"] for n in got["notes"]]
        s.check("4b notes.add 12 + probability kwarg", added["added"] == 12 and got["count"] == 12
                and 0.5 in probabilities, f"added={added['added']} count={got['count']} prob={probabilities[:3]}")

    def modify_notes():
        first = s.call("notes.get", {"clip": st["clip"], "limit": 1})["notes"][0]
        mod = s.call("notes.modify", {"clip": st["clip"], "notes": [{"id": first["id"], "pitch": first["pitch"] + 12}]})
        s.check("5a notes.modify (get_notes_by_id + apply)", mod["notes"][0]["pitch"] == first["pitch"] + 12,
                f"{first['pitch']} -> {mod['notes'][0]['pitch']}")
        removed = s.call("notes.remove", {"clip": st["clip"], "ids": [first["id"]]})
        s.check("5b notes.remove by id", removed["note_count"] == 11, f"note_count={removed['note_count']}")

    def clip_loop():
        c = s.call("clips.set", {"clip": st["clip"], "looping": True, "loop_start": 4.0, "loop_end": 8.0})
        ok = c["loop"] == [4.0, 8.0]
        c = s.call("clips.set", {"clip": st["clip"], "loop_start": 0.0, "loop_end": 16.0})
        s.check("6 clips.set loop setters + order", ok and c["loop"] == [0.0, 16.0], f"restored loop={c['loop']}")

    def arrangement():
        arr = s.call("clips.create_arrangement", {"track": st["n"], "start_beats": 0, "length_beats": 8})
        dup = s.call("clips.duplicate_to_arrangement", {"clip": st["clip"], "start_beats": 16})
        count = len(s.call("tracks.get", {"track": st["n"]})["arrangement_clips"])
        s.check("7a create_arrangement + duplicate_clip_to_arrangement",
                arr["is_arrangement"] and dup.get("start_time") == 16.0 and count == 2,
                f"dup.start_time={dup.get('start_time')} arrangement_clips={count}")
        s.call("clips.delete", {"clip": arr["path"]})
        count = len(s.call("tracks.get", {"track": st["n"]})["arrangement_clips"])
        s.check("7b clips.delete arrangement (Track.delete_clip)", count == 1, f"arrangement_clips={count}")

    def fire_clip():
        s.call("clips.fire", {"slot": st["clip"], "action": "fire"})
        time.sleep(0.3)
        c = s.call("clips.get", {"clip": st["clip"]})
        s.check("8 clips.fire starts the clip", c["is_playing"] or c["is_triggered"],
                f"is_playing={c['is_playing']} is_triggered={c['is_triggered']}")
        s.call("clips.fire", {"slot": st["clip"], "action": "stop"})
        s.call("session.transport", {"action": "stop"})

    def scenes():
        sc = s.call("scenes.create", {"name": PREFIX + "SCENE"})
        dup = s.call("scenes.duplicate", {"scene": sc["index"]})
        count = s.call("session.overview", {"include_clips": False})["counts"]["scenes"]
        s.check("9a scenes.create + duplicate", count == st["scenes0"] + 2 and dup["index"] == sc["index"] + 1
                and dup["name"].startswith(PREFIX + "SCENE"), f"scenes={count} dup={dup['name']!r}")
        fired = s.call("scenes.fire", {"scene": sc["index"]})
        time.sleep(0.3)
        s.check("9b scenes.fire", fired["fired"], f"is_playing right after fire={fired['is_playing']}")
        s.call("session.transport", {"action": "stop"})
        s.call("scenes.delete", {"scene": dup["index"]})
        s.call("scenes.delete", {"scene": sc["index"]})

    def duplicate_track():
        dup = s.call("tracks.duplicate", {"track": st["n"]})
        tracks = s.call("ping")["tracks"]
        s.check("10 tracks.duplicate", dup["index"] == st["n"] + 1 and dup["name"].startswith(PREFIX + "MIDI")
                and tracks == st["tracks0"] + 2, f"dup={dup['name']!r} tracks={tracks}")
        s.call("tracks.delete", {"track": dup["index"]})

    def batch_undo():
        # volume_db is in the batch on purpose: a parameter change must land in the same undo step
        # as the track creation (see docs/escalations/001-batch-undo-duplicate-track.md).
        before = s.track_names()
        r = s.call("batch", {"ops": [
            {"method": "tracks.create", "params": {"kind": "audio", "name": PREFIX + "AUDIO"}},
            {"method": "tracks.set", "params": {"track": "$0.path", "name": PREFIX + "AUDIO2", "volume_db": -6.0}},
            {"method": "tracks.set", "params": {"track": "live_set tracks 999", "mute": True}},
        ]}, timeout=35.0)
        oks = [x["ok"] for x in r["results"]]
        after = s.track_names()
        s.check("11a batch $0.path + stop_on_error", oks == [True, True, False] and r["failed_at"] == 2
                and after == before + [PREFIX + "AUDIO2"],
                f"ok={oks} failed_at={r['failed_at']} tracks_added={after[len(before):]}")
        s.call("session.transport", {"action": "undo"})
        undone = s.track_names()
        # Exactly the batch must be reverted: not less (batch track or its volume left) and not more
        # (earlier requests reverted, or tracks deleted earlier restored). Compare the whole list.
        leftover = s.track_index(PREFIX + "AUDIO2")
        extra = ""
        if leftover is not None:
            extra = f" leftover_volume={s.call('tracks.get', {'track': leftover})['volume']['text']}"
        s.check("11b one undo reverts exactly the batch", undone == before,
                f"before={before} after_undo={undone}{extra}")

    def session_setters():
        state0 = st["state0"]
        # loop/position apply on the next tick, so those are verified with a separate read.
        # record_mode is not toggled: turning it on starts Arrangement recording and playback.
        checks = [
            ("tempo", {"tempo": state0["tempo"] + 1}, lambda g: abs(g["tempo"] - (state0["tempo"] + 1)) < 1e-6,
             {"tempo": state0["tempo"]}, False),
            ("root_note", {"root_note": (state0["scale"]["root"] + 1) % 12},
             lambda g: g["scale"]["root"] == (state0["scale"]["root"] + 1) % 12,
             {"root_note": state0["scale"]["root"]}, False),
            ("scale_name", {"scale_name": "Dorian"}, lambda g: g["scale"]["name"] == "Dorian",
             {"scale_name": state0["scale"]["name"]}, False),
            ("metronome", {"metronome": not state0["metronome"]}, lambda g: g["metronome"] != state0["metronome"],
             {"metronome": state0["metronome"]}, False),
            ("loop_start/length", {"loop_start": 4.0, "loop_length": 8.0},
             lambda g: g["loop"]["start"] == 4.0 and g["loop"]["length"] == 8.0,
             {"loop_start": state0["loop"]["start"], "loop_length": state0["loop"]["length"]}, False),
            ("loop (next tick)", {"loop": not state0["loop"]["on"]}, lambda g: g["loop"]["on"] != state0["loop"]["on"],
             {"loop": state0["loop"]["on"]}, True),
            ("position (next tick)", {"position": 8.0}, lambda g: abs(g["time"] - 8.0) < 1e-6, {"position": 0.0}, True),
        ]
        for name, change, ok, restore, deferred in checks:
            def one(name=name, change=change, ok=ok, restore=restore, deferred=deferred):
                got = s.call("session.set", change)
                pending_ok = (not deferred) or set(change) <= set(got.get("pending", {}))
                if deferred:
                    time.sleep(0.2)
                    got = s.call("session.get")
                s.call("session.set", restore)
                s.check(f"12 session.set {name}", ok(got) and pending_ok,
                        f"pending reported={pending_ok}" if deferred else "read back in the same request")
            s.step(f"12 session.set {name}", one)

    def lom_generic():
        desc = s.call("lom.describe", {"path": "live_set"})
        props = {p["name"]: p for p in desc["props"]}
        # is_playing is writable in the LOM, so can_undo is the read-only reference property.
        s.check("13a lom.describe settable (Boost property fset)",
                props.get("tempo", {}).get("settable") is True and props.get("can_undo", {}).get("settable") is False,
                f"tempo={props.get('tempo', {}).get('settable')} can_undo={props.get('can_undo', {}).get('settable')}")
        view = s.call("lom.get", {"path": "live_set view", "props": ["selected_track"]})["props"]["selected_track"]
        s.check("13a2 lom.get object property serializes as ref", isinstance(view, dict) and "path" in view, str(view))
        path = f"live_set tracks {st['n']}"
        got = s.call("lom.get", {"path": path, "props": ["name", "mute"]})
        s.call("lom.set", {"path": "live_set view", "prop": "selected_track", "value": path})
        selected = s.call("session.get")["selected"]["track"]["path"]
        s.check("13b lom.get + lom.set object by path", got["props"]["name"] == PREFIX + "MIDI" and selected == path,
                f"selected={selected}")
        created = s.call("lom.call", {"path": path + " clip_slots 1", "method": "create_clip", "args": [4.0]})
        s.check("13c lom.call create_clip", created["result"]["path"] == path + " clip_slots 1 clip",
                str(created["result"]))
        s.expect_invalid("13d lom.call rejects _private", "lom.call", {"path": "live_set", "method": "_private"})
        s.expect_invalid("13e lom.call rejects listeners", "lom.call",
                         {"path": "live_set", "method": "add_tempo_listener"})

    def return_track():
        r = s.call("tracks.create", {"kind": "return", "name": PREFIX + "RET"})
        returns = s.call("session.overview", {"include_clips": False})["counts"]["returns"]
        s.check("14 tracks.create return (create_return_track)", r["kind"] == "return" and returns == st["returns0"] + 1,
                f"returns={returns} path={r['path']}")
        s.call("tracks.delete", {"track": r["path"]})

    for name, fn in (("1 baseline", baseline), ("2 tracks.create", create_track), ("3 tracks.set", set_track),
                     ("4 clips/notes", session_clip_and_notes), ("5 notes.modify/remove", modify_notes),
                     ("6 clips.set loop", clip_loop), ("7 arrangement", arrangement), ("8 clips.fire", fire_clip),
                     ("9 scenes", scenes), ("10 tracks.duplicate", duplicate_track), ("11 batch + undo", batch_undo),
                     ("12 session.set", session_setters), ("13 lom", lom_generic), ("14 return track", return_track)):
        if name != "1 baseline" and "tracks0" not in st:
            break
        if name not in ("1 baseline", "2 tracks.create", "12 session.set", "14 return track") and "n" not in st:
            s.check(name, False, "skipped: no CC_SMOKE_MIDI track")
            continue
        s.step(name, fn)
    return st


def cleanup(s, st):
    try:
        s.call("session.transport", {"action": "stop"})
        s.call("session.set", {"record_mode": False, "position": 0.0})
        ov = s.call("session.overview", {"include_clips": False})
        for t in reversed(ov["tracks"]):
            if t["name"].startswith(PREFIX):
                s.call("tracks.delete", {"track": t["i"]})
        for r in reversed(ov["returns"]):
            if r["name"].startswith(PREFIX):
                s.call("tracks.delete", {"track": f"live_set return_tracks {r['i']}"})
        for sc in reversed(ov.get("scenes", [])):
            if sc["name"].startswith(PREFIX):
                s.call("scenes.delete", {"scene": sc["i"]})
        state0 = st.get("state0")
        if state0:
            s.call("session.set", {"tempo": state0["tempo"], "root_note": state0["scale"]["root"],
                                   "scale_name": state0["scale"]["name"]})
            if state0["selected"]["track"] and state0["selected"]["track"]["path"]:
                s.call("session.set", {"selected_track": state0["selected"]["track"]["path"]})
        if "tracks0" in st:
            ov = s.call("session.overview", {"include_clips": False})
            s.check("15 cleanup: counts unchanged",
                    ov["counts"]["tracks"] == st["tracks0"] and ov["counts"]["scenes"] == st["scenes0"]
                    and ov["counts"]["returns"] == st["returns0"],
                    f"tracks {st['tracks0']}->{ov['counts']['tracks']} scenes {st['scenes0']}->{ov['counts']['scenes']}"
                    f" returns {st['returns0']}->{ov['counts']['returns']}")
    except Exception as e:  # noqa: BLE001
        s.check("15 cleanup", False, f"{type(e).__name__}: {e}")


def main():
    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    print(f"bridge {hello.get('bridge_version')} on Live {hello.get('live_version')}")
    s = Smoke(client)
    st = {}
    try:
        st = run(s)
    finally:
        cleanup(s, st)
        client.close()
    failed = [r for r in s.results if r[0] == "fail"]
    print(f"\n{len(s.results) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
