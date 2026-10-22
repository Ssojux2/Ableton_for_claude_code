# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Phase 2 smoke test against a running Live with ClaudeBridge (use an empty set).

    uv run --python 3.11 scripts/smoke_compose.py

Imports only ableton_cc.theory (standard library only) and talks to the bridge directly.
Temporary objects are named CC_SMOKE_* and removed at the end.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server/src"))

from bridge_rpc import BridgeClient, BridgeError  # noqa: E402

from ableton_cc import theory  # noqa: E402

PREFIX = "CC_SMOKE_"
PAUSE = 0.3
DRUMS = {"kick": "x...x...x...x...", "snare": "....x.......x...", "hh": "x.x.x.x.x.x.x.x."}


class Smoke:
    def __init__(self, client):
        self.c = client
        self.results = []

    def call(self, method, params=None, timeout=35.0):
        return self.c.call(method, params or {}, timeout=timeout)

    def check(self, name, ok, evidence="", info=False):
        status = "info" if info else ("pass" if ok else "fail")
        self.results.append((status, name, evidence))
        print(f"[{status}] {name} — {evidence}", flush=True)
        return ok

    def step(self, name, fn):
        try:
            fn()
        except BridgeError as e:
            detail = e.data.get("message") if isinstance(e.data, dict) else ""
            self.check(name, False, f"BridgeError {e.code}: {e.message} {detail or ''}".strip())
        except Exception as e:  # noqa: BLE001
            self.check(name, False, f"{type(e).__name__}: {e}")


def wire(notes):
    return [{"pitch": n["pitch"], "start": round(n["start"], 4), "duration": round(n["duration"], 4),
             "velocity": int(n["velocity"])} for n in notes]


def run(s, st):
    def baseline():
        st["tracks0"] = s.call("ping")["tracks"]
        ov = s.call("session.overview", {"include_clips": False})
        st["scenes0"] = ov["counts"]["scenes"]
        st["state0"] = s.call("session.get")
        mode = s.call("bridge.undo_mode")["mode"]
        props = s.call("lom.get", {"path": "live_set", "props": ["root_note", "scale_name", "scale_intervals"]})["props"]
        intervals = props["scale_intervals"]
        s.check("1 baseline + scale_intervals serialization", mode == "deferred_end"
                and isinstance(intervals, list) and all(isinstance(i, int) for i in intervals),
                f"undo_mode={mode} scale={props['scale_name']} intervals={intervals}")

    def scale_table():
        bad = []
        for name, intervals in theory.SCALES.items():
            try:
                s.call("session.set", {"scale_name": name})
                got = s.call("lom.get", {"path": "live_set", "props": ["scale_name", "scale_intervals"]})["props"]
                if got["scale_name"] != name or tuple(got["scale_intervals"]) != tuple(intervals):
                    bad.append(f"{name}: live={got['scale_name']} {got['scale_intervals']} ours={list(intervals)}")
            except BridgeError as e:
                bad.append(f"{name}: rejected ({e.message})")
        state0 = st["state0"]
        s.call("session.set", {"root_note": state0["scale"]["root"], "scale_name": state0["scale"]["name"]})
        s.check("2 SCALES names/intervals match Live", not bad,
                f"{len(theory.SCALES)} scales checked" + (": " + "; ".join(bad) if bad else ""))

    def batch_undo_redo():
        t = s.call("tracks.create", {"kind": "midi", "name": PREFIX + "COMPOSE"})
        st["n"] = t["index"]
        time.sleep(PAUSE)
        key = theory.parse_key("A minor")
        chords = [theory.parse_chord(c) for c in ("Am7", "Dm7")]
        drums = wire(theory.drum_notes(DRUMS, length_beats=8))
        bass = wire(theory.bass_notes(chords, [4.0, 4.0], key, "1...5...8...5..."))
        voicings = theory.voice_progression(chords, "close", 0, 55, 79, True)
        chord_notes = wire(theory.chord_notes(chords, [4.0, 4.0], voicings))
        st["expected"] = {0: len(drums), 1: len(bass), 2: len(chord_notes)}
        ops = []
        for slot, (label, notes) in enumerate((("DRUMS", drums), ("BASS", bass), ("CHORDS", chord_notes))):
            ops.append({"method": "clips.create_session",
                        "params": {"track": st["n"], "slot": slot, "length_beats": 8, "name": PREFIX + label}})
            ops.append({"method": "notes.add", "params": {"clip": f"${2 * slot}.path", "notes": notes}})
        r = s.call("batch", {"ops": ops})
        time.sleep(PAUSE)
        counts = {slot: s.call("clips.get", {"clip": f"live_set tracks {st['n']} clip_slots {slot} clip"})["note_count"]
                  for slot in range(3)}
        s.check("3a batch of 3 clips + generated notes", r["failed_at"] is None and counts == st["expected"],
                f"note_count={counts} expected={st['expected']}")
        s.call("session.transport", {"action": "undo"})
        time.sleep(PAUSE)
        slots = s.call("tracks.get", {"track": st["n"]})["clips"]
        s.check("3b one undo removes the whole batch", slots == [], f"clips after undo={slots}")
        s.call("session.transport", {"action": "redo"})
        time.sleep(PAUSE)
        slots = s.call("tracks.get", {"track": st["n"]})["clips"]
        s.check("3c redo restores the batch", len(slots) == 3, f"clips after redo={[c['name'] for c in slots]}")

    def transform_round_trip():
        clip = f"live_set tracks {st['n']} clip_slots 1 clip"
        before = s.call("notes.get", {"clip": clip, "limit": 4096})["notes"]
        moved = theory.transpose(before, 12)
        s.call("notes.modify", {"clip": clip, "notes": [{"id": n["id"], "pitch": n["pitch"]} for n in moved]})
        after = s.call("notes.get", {"clip": clip, "limit": 4096})["notes"]
        s.check("4a transpose +12 via notes.modify", sorted(n["pitch"] for n in after)
                == sorted(n["pitch"] + 12 for n in before), f"{[n['pitch'] for n in before]} -> {[n['pitch'] for n in after]}")
        s.call("notes.modify", {"clip": clip, "notes": [{"id": n["id"], "start": round(n["start"] + 0.07, 4)}
                                                       for n in after]})
        pushed = s.call("notes.get", {"clip": clip, "limit": 4096})["notes"]
        snapped = theory.quantize(pushed, 0.25)
        s.call("notes.modify", {"clip": clip, "notes": [{"id": n["id"], "start": round(n["start"], 4)} for n in snapped]})
        final = s.call("notes.get", {"clip": clip, "limit": 4096})["notes"]
        s.check("4b quantize round trip", sorted(n["start"] for n in final) == sorted(n["start"] for n in after),
                f"starts={[n['start'] for n in final]}")

    def arrangement():
        drums = f"live_set tracks {st['n']} clip_slots 0 clip"
        placed = [s.call("clips.duplicate_to_arrangement", {"clip": drums, "start_beats": t}) for t in (0, 8, 16, 24)]
        s.check("5a duplicate_clip_to_arrangement copies are the clip length",
                [p["start_time"] for p in placed] == [0, 8, 16, 24] and all(p["length"] == 8.0 for p in placed),
                f"starts={[p['start_time'] for p in placed]} lengths={[p['length'] for p in placed]}")
        chords = f"live_set tracks {st['n']} clip_slots 2 clip"
        s.call("clips.set", {"clip": chords, "loop_end": 4.0})
        info = s.call("clips.get", {"clip": chords})
        copy = s.call("clips.duplicate_to_arrangement", {"clip": chords, "start_beats": 32})
        s.check("5b copy length after loop_end=4", True,
                f"clip length={info['length']} markers={info['markers']} copy length={copy['length']}", info=True)
        ops = [{"method": "clips.duplicate_to_arrangement", "params": {"clip": drums, "start_beats": 64 + 8 * i}}
               for i in range(40)]
        started = time.monotonic()
        r = s.call("batch", {"ops": ops, "stop_on_error": False})
        elapsed = time.monotonic() - started
        s.check("5c batch of 40 arrangement copies within 30 s", r["completed"] == 40 and elapsed < 30,
                f"completed={r['completed']} in {elapsed:.2f}s")

    for name, fn in (("1 baseline", baseline), ("2 scale table", scale_table), ("3 batch undo/redo", batch_undo_redo),
                     ("4 transform", transform_round_trip), ("5 arrangement", arrangement)):
        if name != "1 baseline" and "state0" not in st:
            break
        if name in ("4 transform", "5 arrangement") and "n" not in st:
            s.check(name, False, "skipped: no CC_SMOKE_COMPOSE track")
            continue
        s.step(name, fn)


def cleanup(s, st):
    try:
        s.call("session.transport", {"action": "stop"})
        ov = s.call("session.overview", {"include_clips": False})
        for t in reversed(ov["tracks"]):
            if t["name"].startswith(PREFIX):
                s.call("tracks.delete", {"track": t["i"]})
        state0 = st.get("state0")
        if state0:
            s.call("session.set", {"tempo": state0["tempo"], "root_note": state0["scale"]["root"],
                                   "scale_name": state0["scale"]["name"]})
            if state0["selected"]["track"] and state0["selected"]["track"]["path"]:
                s.call("session.set", {"selected_track": state0["selected"]["track"]["path"]})
        if "tracks0" in st:
            ov = s.call("session.overview", {"include_clips": False})
            s.check("6 cleanup: counts unchanged", ov["counts"]["tracks"] == st["tracks0"]
                    and ov["counts"]["scenes"] == st["scenes0"],
                    f"tracks {st['tracks0']}->{ov['counts']['tracks']} scenes {st['scenes0']}->{ov['counts']['scenes']}")
    except Exception as e:  # noqa: BLE001
        s.check("6 cleanup", False, f"{type(e).__name__}: {e}")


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
        run(s, st)
    finally:
        cleanup(s, st)
        client.close()
    failed = [r for r in s.results if r[0] == "fail"]
    passed = [r for r in s.results if r[0] == "pass"]
    print(f"\n{len(passed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
