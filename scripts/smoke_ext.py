# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Phase 7b probe: Arrangement automation, CC Control, MIDI output routing (bridge >= 0.3.0, empty set).

    uv run --python 3.11 scripts/smoke_ext.py [--yes] [--audio] [--midi]

Steps A1-A9 of docs/design/phase-7.md 3.1, plus: A4b copy a rewritten clip again, A4c delete the copy,
A4d copy a shorter clip over old automation, A4e flatten it, A4f undo it, A10 Song.start_time.
[info] lines carry the raw results for docs/api-findings.md and do not fail the run. Temporary tracks are
named CC_EXT_* and removed at the end. The tempo is set to 60 while the script plays the Arrangement (about
100 s in all), then put back.

Live 12.4.17 ignores a position written while stopped: `play` starts at beat 0 and `continue` resumes where
playback last stopped. Only a position written during playback moves the playhead, so the script does that.

--audio also runs A9. Before that run, make an audio track named CC_EXT_Audio and drop the wav file this
script writes (the path is printed) on its first clip slot. The script never deletes that track.

--midi also runs B1-B5 on the Claude MIDI device (about 40 s more). Before that run, build and install the device
(m4l/gen/build.py, scripts/install.sh) and rebuild the browser index with Live open
(scripts/build_browser_index.py --public). The script only reads parameter values: whether MIDI really leaves the device
is for you to see in the MIDI Monitor it puts behind it on the track CC_EXT_Midi, while the script runs.
"""

import argparse
import json
import math
import sys
import time
import wave
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

PREFIX = "CC_EXT_"
AUDIO_TRACK = PREFIX + "Audio"  # made by the user for --audio; never deleted here
ENV_CLIP = PREFIX + "ENV"
SHORT_CLIP = PREFIX + "ENV4"
NOTE_CLIP = PREFIX + "NOTES"
PAUSE = 0.3
WAV = Path.home() / ".config/ableton-cc/probe/silence_8beats.wav"
START = 16.0  # where the envelope clip sits in the Arrangement
LENGTH = 8.0
COVER_START = 32.0  # A5
EPS = 1e-4
ROOT = Path(__file__).resolve().parent.parent
BROWSER_INDEX = ROOT / "catalog/browser_index.json"
MIDI_DEVICE = "Claude MIDI"
MIDI_PARAMS = ROOT / "m4l/ClaudeMIDI/params.json"
STATES = {"none": 0, "playing": 1, "overridden": 2}  # in case automation_state arrives as an enum name
# Output types that are not MIDI ports, used when the routing category cannot be read.
NOT_PORTS = {"", "none", "no output", "main", "master", "sends only", "ext. out", "configure..."}


class Smoke:
    def __init__(self, client):
        self.c = client
        self.results = []

    def call(self, method, params=None, timeout=30.0):
        return self.c.call(method, params or {}, timeout=timeout)

    def check(self, name, ok, evidence=""):
        status = "pass" if ok else "fail"
        self.results.append((status, name, evidence))
        print(f"[{status}] {name} — {evidence}", flush=True)
        return ok

    def info(self, name, evidence):
        self.results.append(("info", name, evidence))
        print(f"[info] {name} — {evidence}", flush=True)

    def step(self, name, fn, soft=False):
        """Run one step. soft: a refusal by Live is a finding ([info]), not a failure."""
        try:
            fn()
        except BridgeError as e:
            if soft:
                self.info(name, f"refused: {error_text(e)}")
            else:
                self.check(name, False, error_text(e))
        except Exception as e:  # noqa: BLE001
            self.check(name, False, f"{type(e).__name__}: {e}")

    def read_info(self, name, method, params, show=str):
        """Record what a read returns, or how it is refused. Returns the result or None."""
        try:
            result = self.call(method, params)
        except BridgeError as e:
            self.info(name, f"refused: {error_text(e)}")
            return None
        self.info(name, show(result))
        return result

    def tracks(self):
        """[{path, type, name}] of every track (session.overview stops at 64)."""
        return self.call("lom.children", {"path": "live_set", "prop": "tracks", "limit": 512})["items"]

    def create_track(self, suffix):
        return self.call("tracks.create", {"kind": "midi", "name": PREFIX + suffix})["path"]


def error_text(e):
    detail = e.data.get("message") if isinstance(e.data, dict) else ""
    return f"BridgeError {e.code}: {e.message} {detail if detail and detail != e.message else ''}".strip()


def ensure_wav():
    if WAV.exists():
        return
    WAV.parent.mkdir(parents=True, exist_ok=True)
    # The probe plays at tempo 60, where one beat lasts one second: 8 beats = 8 seconds.
    rate, seconds = 44100, 8
    with wave.open(str(WAV), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * (rate * seconds))


def brief(desc):
    """lom.describe on one line: every property with its value, kind or count."""
    props = []
    for p in desc["props"]:
        value = repr(p["value"]) if "value" in p else p["kind"] + (f"[{p['count']}]" if "count" in p else "")
        props.append(f"{p['name']}={value}{' (rw)' if p['settable'] else ''}")
    return f"type={desc['type']} methods={desc['methods']} children={desc['children']} props: {', '.join(props)}"


def state_of(raw):
    return STATES.get(raw.lower()) if isinstance(raw, str) else raw


def rising(samples):
    return all(b["value"] > a["value"] + EPS for a, b in zip(samples, samples[1:]))


def falling(samples):
    return all(b["value"] < a["value"] - EPS for a, b in zip(samples, samples[1:]))


def playing_state(samples):
    return all(state_of(x["state"]) == 1 for x in samples)


def show(samples):
    return "; ".join(f"beat {x['beat']:.2f}: value={x['value']} ({x['text']}) automation_state={x['state']!r}"
                     for x in samples)


def moves(samples):
    values = [x["value"] for x in samples]
    return max(values) - min(values) > EPS


def start_time(s):
    """Song.start_time, or None when this Live does not expose it."""
    try:
        return s.call("lom.get", {"path": "live_set", "props": ["start_time"]})["props"]["start_time"]
    except BridgeError:
        return None


def index_item(name):
    """The browser index entry of a device by name (an installed Max device is listed as <name>.amxd), or None."""
    if not BROWSER_INDEX.exists():
        return None
    items = json.loads(BROWSER_INDEX.read_text(encoding="utf-8"))["items"]
    return next((i for i in items if (i["name"] or "").removesuffix(".amxd").casefold() == name.casefold()), None)


def read_volume(s, op):
    return read_param(s, op, "Volume")


def read_param(s, device, name):
    """One parameter, read the way get_device names=[name] does."""
    d = s.call("devices.get", {"device": device, "names": [name]})["detail"][0]
    return {"value": d["value"], "text": d["text"], "state": d["automation_state"], "detail": d}


def play_from_start(s, st):
    """Play the Arrangement from START at tempo 60; returns t0, the time.monotonic() at which it was there.

    Live 12.4.17: `play` starts at beat 0 whatever position was written before (or sent with it), and `continue`
    resumes at the last stop. Writing the position during playback jumps there, so play comes first. Raises when
    the playhead is not at START: readings taken elsewhere would say nothing about the automation.
    """
    stop(s)
    params = {"tempo": 60.0}
    if st["state0"]["loop"]["on"]:
        params["loop"] = False  # an Arrangement loop could jump out of the clip; cleanup turns it on again
    s.call("session.set", params)
    s.call("session.transport", {"action": "play"})
    s.call("session.set", {"position": START})
    t0 = time.monotonic()  # the jump came up to one request (0.4 s) earlier, so the playhead is at most that far on
    time.sleep(PAUSE)
    now = s.call("session.get")
    if not now["is_playing"] or not START <= now["time"] < START + 2:
        raise RuntimeError(f"playback did not jump to beat {START}; automation not measured "
                           f"(time={now['time']} is_playing={now['is_playing']})")
    return t0


def sample(s, read, t0, at, length=LENGTH):
    """Read the parameter, then the playhead, `at` seconds after t0; raises outside the clip.

    Each request takes 0.3-0.4 s, so a sample takes up to 0.8 s and `beat` is up to 0.4 later than the value.
    Together with t0 a sample can end 1.2 beats after `at`: keep the last `at` below length - 1.2.
    """
    time.sleep(max(0.0, t0 + at - time.monotonic()))
    out = read()
    now = s.call("session.get")
    out["beat"] = now["time"]
    if not now["is_playing"] or not START < now["time"] < START + length:
        raise RuntimeError(f"playhead outside the clip: time={now['time']} is_playing={now['is_playing']}")
    return out


def stop(s):
    s.call("session.transport", {"action": "stop"})


def run(s, st, audio, midi):
    def baseline():
        mode = s.call("bridge.undo_mode")["mode"]
        version = st["bridge_version"]
        s.check("A0 baseline: bridge 0.3.x, deferred_end", version.startswith("0.3") and mode == "deferred_end",
                f"bridge={version} live={st['live_version']} undo_mode={mode}")

    def prepare():
        ops = [
            ("tracks.create", {"kind": "midi", "name": PREFIX + "Auto"}),
            ("devices.insert", {"track": "$0.path", "name": "Operator"}),
            ("clips.create_session", {"track": "$0.path", "slot": 0, "length_beats": LENGTH, "name": ENV_CLIP}),
            ("automation.set", {"clip": "$2.path", "device": "$1.path", "param": "Volume", "mode": "linear",
                                "points": [{"time": 0, "norm": 0.0}, {"time": 7.75, "norm": 1.0}]}),
            ("clips.duplicate_to_arrangement", {"clip": "$2.path", "start_beats": START}),
        ]
        r = s.call("batch", {"ops": [{"method": m, "params": p} for m, p in ops]}, timeout=40.0)
        bad = [f"{ops[i][0]}: {x.get('error') or 'skipped'}" for i, x in enumerate(r["results"]) if not x.get("ok")]
        if not s.check("A1 batch: Operator + envelope clip copied to the Arrangement", not bad,
                       "; ".join(bad) or f"{r['completed']} ops ok"):
            return
        track, device, clip, env, copy = (x["result"] for x in r["results"])
        st["op"], st["env_clip"] = device["path"], clip["path"]
        st["auto_track"], st["copy"] = track["path"], copy["path"]
        s.info("A1 set_automation", f"steps={env['steps_written']} points={env['points']} "
                                    f"aligned_start={env['aligned_start']} warnings={env['warnings']}")
        s.info("A1 Arrangement copy", f"path={copy['path']} start={copy.get('start_time')} length={copy['length']}")

    def play_and_read(op=None, points=((2.0, LENGTH), (4.0, LENGTH), (6.0, LENGTH)), param="Volume"):
        """Operator Volume (or `param` of `op`) during Arrangement playback from START.

        points: (seconds, beats it has to end within).
        """
        try:
            t0 = play_from_start(s, st)
            return [sample(s, lambda: read_param(s, op or st["op"], param), t0, at, end) for at, end in points]
        finally:
            stop(s)

    def arrangement_playback():
        idle = read_volume(s, st["op"])
        s.info("A2 before playback", f"value={idle['value']} ({idle['text']}) automation_state={idle['state']!r}")
        samples = play_and_read()
        st["a2"] = s.check("A2 Arrangement playback moves Operator Volume",
                           rising(samples) and playing_state(samples), show(samples))

    def envelopes():
        has = {}
        for label, path in (("Session clip", st["env_clip"]), ("Arrangement copy", st["copy"])):
            s.read_info(f"A3 {label} lom_describe", "lom.describe", {"path": path}, brief)
            s.read_info(f"A3 {label} lom_children automation_envelopes", "lom.children",
                        {"path": path, "prop": "automation_envelopes"})
            r = s.read_info(f"A3 {label} lom_get has_envelopes", "lom.get", {"path": path, "props": ["has_envelopes"]})
            has[label] = r["props"]["has_envelopes"] if r else None
        name, evidence = "A3 Arrangement copy has_envelopes", f"{has} (A2 passed: {st.get('a2', False)})"
        if has["Arrangement copy"] is not True and st.get("a2"):
            s.info(name, f"not true although A2 passed: {evidence}")
        else:
            s.check(name, has["Arrangement copy"] is True, evidence)

    def override_and_recover(path, label):
        """Write over the running automation, re-enable it on `path`, and report (recovered, evidence)."""
        def read():
            return read_volume(s, st["op"])

        try:
            t0 = play_from_start(s, st)
            # Times leave room for 0.4 s requests: each write has returned before the next read starts.
            before = sample(s, read, t0, 1.0)
            written = s.call("devices.set", {"device": st["op"], "params": {"Volume": {"norm": 0.5}}})["set"][0]
            held = [sample(s, read, t0, at) for at in (2.4, 3.2)]
            took = all(state_of(x["state"]) == 2 for x in held)
            s.info(f"A4 {label}: after set_device during playback",
                   f"automation {'overridden' if took else 'NOT reported as overridden'}; before: {show([before])}; "
                   f"wrote {written['value']} ({written['text']}); then: {show(held)}")
            try:
                s.call("lom.call", {"path": path, "method": "re_enable_automation"})
            except BridgeError as e:
                return False, f"refused: {error_text(e)}"
            after = [sample(s, read, t0, at) for at in (4.6, 6.0)]
        finally:
            stop(s)
        note = "" if took else " (set_device had not overridden it, so this shows no recovery)"
        return rising(after) and playing_state(after), show(after) + note

    def override():
        index = read_volume(s, st["op"])["detail"]["i"]
        ok, evidence = override_and_recover(f"{st['op']} parameters {index}", "parameter")
        s.check("A4 DeviceParameter.re_enable_automation brings the automation back", ok, evidence)

    def override_song():
        ok, evidence = override_and_recover("live_set", "song")
        s.info("A4 Song.re_enable_automation", f"{'recovered' if ok else 'NOT recovered'}: {evidence}")

    def arrangement_clips(track=None):
        """Re-listed on every call: paths shift when clips are added."""
        out = []
        for item in s.call("lom.children", {"path": track or st["auto_track"], "prop": "arrangement_clips"})["items"]:
            clip = s.call("clips.get", {"clip": item["path"]})
            notes = s.call("notes.get", {"clip": item["path"]})
            try:
                env = s.call("lom.get", {"path": item["path"], "props": ["has_envelopes"]})["props"]["has_envelopes"]
            except BridgeError as e:
                env = e.message
            out.append({"path": item["path"], "name": clip["name"], "start": clip.get("start_time"),
                        "length": clip["length"], "notes": notes["count"], "has_envelopes": env})
        return out

    def idle_volume(name, op=None, param="Volume"):
        now = read_param(s, op or st["op"], param)
        s.info(name, f"value={now['value']} ({now['text']}) automation_state={now['state']!r}")
        return now

    def re_enable_if_overridden(step, idle, op=None, param="Volume"):
        """Turn the automation of `param` back on when `idle` shows it overridden; a refusal is only recorded.

        True when re_enable_automation ran.
        """
        if state_of(idle["state"]) != 2:
            return False
        op = op or st["op"]
        try:
            s.call("lom.call", {"path": f"{op} parameters {idle['detail']['i']}", "method": "re_enable_automation"})
        except BridgeError as e:
            s.info(f"{step} re_enable_automation", f"refused: {error_text(e)}")
            return False
        time.sleep(PAUSE)
        idle_volume(f"{step} after re_enable_automation", op, param)
        return True

    def run_batch(ops):
        """One batch = one undo step. Raises when an op failed: what follows would measure nothing."""
        r = s.call("batch", {"ops": [{"method": m, "params": p} for m, p in ops]}, timeout=40.0)
        bad = [f"{ops[i][0]}: {x.get('error') or 'skipped'}" for i, x in enumerate(r["results"]) if not x.get("ok")]
        if bad:
            raise RuntimeError(f"batch failed, not measured: {'; '.join(bad)}")
        return [x["result"] for x in r["results"]]

    def ramp(clip, op, first, last, end=7.75):
        return ("automation.set", {"clip": clip, "device": op, "param": "Volume", "mode": "linear",
                                   "points": [{"time": 0, "norm": first}, {"time": end, "norm": last}]})

    def copy_to_start(clip):
        return ("clips.duplicate_to_arrangement", {"clip": clip, "start_beats": START})

    def copy_again():
        """Does copying the edited Session clip to the same place replace the automation there?"""
        idle_volume("A4b before the rewrite")
        env = s.call("automation.set", {"clip": st["env_clip"], "device": st["op"], "param": "Volume", "mode": "linear",
                                        "points": [{"time": 0, "norm": 1.0}, {"time": 7.75, "norm": 0.0}]})
        s.info("A4b set_automation", f"points={env['points']} aligned_start={env['aligned_start']} "
                                     f"warnings={env['warnings']}")
        idle_volume("A4b after set_automation (align_start wrote the first point)")
        s.info("A4b clips before the copy", arrangement_clips())
        s.call("clips.duplicate_to_arrangement", {"clip": st["env_clip"], "start_beats": START})
        time.sleep(PAUSE)
        s.info("A4b clips after the copy", arrangement_clips())
        idle = idle_volume("A4b before playback")
        samples = play_and_read()
        if state_of(idle["state"]) == 2:
            # The align_start write overrides the running automation and hides what the copy brought: record
            # that, then turn the automation back on and measure again for the verdict.
            s.info("A4b playback while overridden", show(samples))
            re_enable_if_overridden("A4b", idle)
            samples = play_and_read()
        s.check("A4b copying the rewritten clip again reverses the Arrangement automation",
                falling(samples) and playing_state(samples), show(samples))

    def delete_copy():
        """Does the track's automation outlive the Arrangement clip it came with?"""
        here = [c["path"] for c in arrangement_clips() if START <= c["start"] < START + LENGTH]
        for path in reversed(here):  # from the end, so the remaining paths stay valid
            s.call("clips.delete", {"clip": path})
        time.sleep(PAUSE)
        s.info("A4c clips after the delete", f"deleted {here}; left: {arrangement_clips()}")
        re_enable_if_overridden("A4c", idle_volume("A4c after the delete"))
        samples = play_and_read()
        s.info("A4c Volume after deleting the clip",
               f"{'still moves' if moves(samples) else 'stands still'}: {show(samples)}")

    def shorter_copy():
        """A4b left a falling ramp at 16-24. Copy a rising 4-beat clip to 16: what happens to 20-24?"""
        run_batch([("clips.create_session", {"track": st["auto_track"], "slot": 1, "length_beats": 4.0,
                                             "name": SHORT_CLIP}),
                   ramp("$0.path", st["op"], 0.0, 1.0, 3.75), copy_to_start("$0.path")])
        s.info("A4d clips after the shorter copy", arrangement_clips())
        re_enable_if_overridden("A4d", idle_volume("A4d before playback"))
        samples = play_and_read(points=((1.0, 4.0), (2.4, 4.0), (5.0, LENGTH), (6.4, LENGTH)))
        front, back = samples[:2], samples[2:]
        new = "follows the new envelope" if rising(front) else "does NOT follow the new envelope"
        old = ("unclear: Volume is overridden" if any(state_of(x["state"]) == 2 for x in samples) else
               "old automation remains after the shorter copy" if falling(back) else
               "20-24 moves, but not like the old automation" if moves(back) else
               "old automation gone (20-24 stands still)")
        s.info("A4d shorter copy", f"{old}; 16-20 {new}. 16-20: {show(front)}. 20-24: {show(back)}")

    def flat_copy():
        """Can old automation be neutralised by copying a flat envelope over it?"""
        run_batch([ramp(st["env_clip"], st["op"], 0.5, 0.5), copy_to_start(st["env_clip"])])
        s.info("A4e clips after the flat copy", arrangement_clips())
        re_enable_if_overridden("A4e", idle_volume("A4e before playback"))
        samples = play_and_read()
        middle = (samples[0]["detail"]["min"] + samples[0]["detail"]["max"]) / 2
        held = all(abs(x["value"] - middle) < 0.01 for x in samples)
        state = ("automation still there" if playing_state(samples) else
                 "no automation left" if all(state_of(x["state"]) == 0 for x in samples) else "see automation_state")
        s.info("A4e flat copy", f"{'held at' if held else 'NOT held at'} {middle}, {state}: {show(samples)}")

    def undo_steps():
        """What one undo takes back. Nothing may be written between the last request under test and the undo."""
        name = PREFIX + "Undo"
        track, device = run_batch([("tracks.create", {"kind": "midi", "name": name}),
                                   ("devices.insert", {"track": "$0.path", "name": "Operator"})])
        track, op = track["path"], device["path"]
        slot = f"{track} clip_slots 0"
        clip = f"{slot} clip"
        rise = [("clips.create_session", {"track": track, "slot": 0, "length_beats": LENGTH, "name": ENV_CLIP,
                                          "replace": True}), ramp("$0.path", op, 0.0, 1.0), copy_to_start("$0.path")]

        def look(label):
            has_clip = s.call("lom.get", {"path": slot, "props": ["has_clip"]})["props"]["has_clip"]
            env = s.call("automation.get", {"clip": clip, "device": op, "param": "Volume", "times": [1.0, 6.0]}
                         ) if has_clip else {}
            clips = arrangement_clips(track)
            s.info(f"A4f {label}", f"Session clip: {has_clip}, its envelope: {env.get('points')}; Arrangement: {clips}")
            return has_clip, [p[1] for p in env.get("points") or []], clips, idle_volume(f"A4f {label}, Volume", op)

        def undo():
            """One undo; False when there was nothing to undo or it took the whole track."""
            if not s.call("session.get")["can_undo"]:
                s.info("A4f undo", "can_undo is false; not done")
                return False
            s.call("session.transport", {"action": "undo"})
            time.sleep(PAUSE)
            if name not in [t["name"] for t in s.tracks()]:
                s.info("A4f undo", "one undo removed the track of the earlier request as well; stopped here")
                return False
            return True

        run_batch(rise)
        look("before the undo")
        if not undo():
            return
        has_clip, _, clips, _ = look("after the undo")
        samples = play_and_read(op)
        states = [state_of(x["state"]) for x in samples]
        if moves(samples):
            result = "automation survives the undo"
        elif 2 in states:
            result = "unclear: Volume stands still because it is overridden"
        elif has_clip or clips:
            result = "Volume stands still, but clips are left"
        else:
            result = "undo removed the Arrangement automation"
        s.info("A4f undo of create + set_automation + copy", f"{result}: {show(samples)}")

        run_batch(rise)
        run_batch([ramp(clip, op, 1.0, 0.0), copy_to_start(clip)])
        if not re_enable_if_overridden("A4f", idle_volume("A4f after the rewrite", op), op):
            s.info("A4f undo after re_enable_automation", "not tested: re_enable_automation did not run")
            return
        look("before the second undo")
        if not undo():
            return
        _, env, _, _ = look("after the second undo")
        samples = play_and_read(op)
        if rising(samples):
            result = "one undo took back the rewrite, so re_enable_automation makes no step of its own"
        elif falling(samples):
            result = "one undo took back re_enable_automation at most; the rewrite is still there"
        elif not moves(samples) and all(state_of(x["state"]) == 2 for x in samples):
            # Overridden either way; the Session clip's envelope tells whether the rewrite went too.
            result = ("one undo took back the rewrite, but Volume stays overridden" if len(env) == 2 and env[1] > env[0]
                      else "one undo took back only re_enable_automation")
        else:
            result = "unclear"
        s.info("A4f undo after re_enable_automation", f"{result}: {show(samples)}")

    def cover():
        clip = s.call("clips.create_arrangement", {"track": st["auto_track"], "start_beats": COVER_START,
                                                   "length_beats": LENGTH, "name": NOTE_CLIP})
        s.call("notes.add", {"clip": clip["path"], "notes": [
            {"pitch": 60 + i, "start": 2.0 * i, "duration": 1.0} for i in range(4)]})
        s.info("A5 before the copy", arrangement_clips())
        s.call("clips.duplicate_to_arrangement", {"clip": st["env_clip"], "start_beats": COVER_START})
        time.sleep(PAUSE)
        clips = arrangement_clips()
        s.info("A5 after the copy", clips)
        here = [c for c in clips if c["start"] is not None and COVER_START <= c["start"] < COVER_START + LENGTH]
        kept = [c for c in here if c["name"] == NOTE_CLIP]
        s.info("A5 note clip under an envelope-only copy",
               f"{'still there' if kept else 'gone'}; clips in {COVER_START:g}-{COVER_START + LENGTH:g}: {len(here)}, "
               f"notes left: {sum(c['notes'] for c in here)} of 4")

    def cc_control():
        dev = s.call("devices.insert", {"track": s.create_track("CC"), "name": "CC Control"})
        got = s.call("devices.get", {"device": dev["path"]})
        s.info("A6 CC Control", f"class={got['class_name']} type={got['type']} {len(got['params'])} params "
                                f"[i, name, value, text]: {got['params']}")

    def external_ports(track, types):
        """Names in `types` that are MIDI ports: category "external" [unverified name], else what is left
        after the tracks and the built-in outputs."""
        categories = []
        for i in range(len(types)):
            try:
                desc = s.call("lom.describe", {"path": f"{track} available_output_routing_types {i}"})
                categories.append(next((p.get("value") for p in desc["props"] if p["name"] == "category"), None))
            except BridgeError:
                categories.append(None)
        s.info("A7 output.types", f"{types}; category: {categories}")
        ports = [n for n, c in zip(types, categories) if str(c).lower() == "external" and n.lower() not in NOT_PORTS]
        rule = "category external"
        if not ports:
            names = [t["name"] for t in s.tracks()]
            ports = [n for n in types if n.lower() not in NOT_PORTS and not any(t and n.endswith(t) for t in names)]
            rule = "no category external; names other than tracks and built-in outputs"
        s.info("A7 ports", f"{ports} ({rule})")
        return ports

    def routing():
        # A MIDI track without an instrument: with one, the output list holds audio outputs instead of ports.
        track = s.create_track("Route")
        before = s.call("tracks.routing", {"track": track})["output"]
        old_type, old_channel = ((before[k] or {}).get("name") for k in ("type", "channel"))
        ports = external_ports(track, before["types"])
        if not ports:
            s.info("A7 set output routing", "no external MIDI port in the list; nothing written")
            return
        port = next((p for p in ports if "IAC" in p), ports[0])  # a virtual port reaches no hardware
        try:
            how = "one request"
            try:
                s.call("tracks.set_routing", {"track": track, "output_type": port, "output_channel": "Ch. 2"})
            except BridgeError as e:
                s.info("A7 type and channel in one request", f"refused: {error_text(e)}; trying two requests")
                how = "two requests"
                s.call("tracks.set_routing", {"track": track, "output_type": port})
                time.sleep(PAUSE)
                s.call("tracks.set_routing", {"track": track, "output_channel": "Ch. 2"})
            time.sleep(PAUSE)
            got = s.call("tracks.routing", {"track": track})["output"]
            s.check("A7 set output port and channel",
                    (got["type"] or {}).get("name") == port and (got["channel"] or {}).get("name") == "Ch. 2",
                    f"wrote {port!r} 'Ch. 2' in {how}; read type={got['type']} channel={got['channel']} "
                    f"channels={got['channels']}")
        finally:
            s.call("tracks.set_routing", {"track": track, "output_type": old_type})
            time.sleep(PAUSE)
            now = s.call("tracks.routing", {"track": track})["output"]
            if (now["channel"] or {}).get("name") != old_channel and old_channel in now["channels"]:
                s.call("tracks.set_routing", {"track": track, "output_channel": old_channel})
                time.sleep(PAUSE)
                now = s.call("tracks.routing", {"track": track})["output"]
            names = [(now[k] or {}).get("name") for k in ("type", "channel")]
            s.check("A7 output routing restored", names == [old_type, old_channel],
                    f"was {[old_type, old_channel]}, now {names}")

    def external_instrument():
        dev = s.call("devices.insert", {"track": s.create_track("ExtInst"), "name": "External Instrument"})
        got = s.call("devices.get", {"device": dev["path"]})
        s.info("A8 External Instrument", f"class={got['class_name']} {len(got['params'])} params "
                                         f"[i, name, value, text]: {got['params']}")
        desc = s.call("lom.describe", {"path": dev["path"]})
        s.info("A8 lom_describe", brief(desc))
        words = ("rout", "midi", "audio", "input", "output", "channel", "port")
        names = [p["name"] for p in desc["props"]] + [p[1] for p in got["params"]]
        s.info("A8 names that may be MIDI To / Audio From", [n for n in names if any(w in n.lower() for w in words)])

    def song_start_time():
        """Is Song.start_time the way to choose where `play` starts?"""
        first = st["start_time0"]
        if first is None:
            s.info("A10 Song.start_time", "not readable")
            return

        def play_time(params):
            stop(s)
            s.call("session.transport", {"action": "play", **params})
            time.sleep(PAUSE)
            now = s.call("session.get")
            stop(s)
            return now["time"], now["is_playing"]

        try:
            stop(s)
            params = {"tempo": 60.0}
            if st["state0"]["loop"]["on"]:
                params["loop"] = False
            s.call("session.set", params)
            before = start_time(s)
            s.call("session.set", {"position": START})
            time.sleep(PAUSE)
            after = start_time(s)
            s.info("A10 position written while stopped",
                   f"{'changes' if after != before else 'does not change'} start_time: {before} -> {after} "
                   f"(at the start of the run: {first})")
            try:
                s.call("lom.set", {"path": "live_set", "prop": "start_time", "value": 8.0})
            except BridgeError as e:
                s.info("A10 write start_time", f"refused: {error_text(e)}")
                return
            time.sleep(PAUSE)
            s.info("A10 write start_time", f"wrote 8.0, read {start_time(s)}")
            at, playing = play_time({})
            evidence = f"start_time 8.0: time={at} is_playing={playing} shortly after play"
            if playing and 8.0 <= at < 10.0:
                s.check("A10 play starts at Song.start_time", True, evidence)
            else:
                s.info("A10 play does not start at Song.start_time", evidence)
            held = start_time(s)
            at, playing = play_time({"position": 20.0})
            where = next((f"near {x:g}" for x in (20, 8, 0) if playing and x <= at < x + 2), "elsewhere")
            s.info("A10 play with position 20", f"starts {where}: time={at} is_playing={playing}; "
                                                f"start_time was {held}, now {start_time(s)}")
        finally:
            stop(s)
            now = start_time(s)
            if now != first:
                try:
                    s.call("lom.set", {"path": "live_set", "prop": "start_time", "value": first})
                except BridgeError:  # not writable, so it moved with the position: move it back the same way
                    s.call("session.set", {"position": first})
                time.sleep(PAUSE)
                now = start_time(s)
            s.check("A10 start_time restored", now is not None and abs(now - first) < 1e-3, f"was {first}, now {now}")

    def audio_clip():
        name = "A9 audio clip envelope"
        todo = f"make an audio track named {AUDIO_TRACK}, drop {WAV} on its first clip slot and run --audio again"
        path = next((t["path"] for t in s.tracks() if t["name"] == AUDIO_TRACK), None)
        track = s.call("tracks.get", {"track": path}) if path else None
        clip = next((c["path"] for c in track["clips"] if c["slot"] == 0), None) if track else None
        if clip is None or track["kind"] != "audio":
            s.info(name, f"not run: no audio clip in slot 0 of {AUDIO_TRACK}. The user has to place it: {todo}")
            return
        if track["arrangement_clips"]:
            s.info(name, f"not run: {AUDIO_TRACK} already has Arrangement clips; empty it and run again")
            return
        # The length follows the tempo and warping at the drop, so it is read instead of assumed to be 8.
        length = s.call("clips.get", {"clip": clip})["length"]
        s.read_info("A9 dropped clip", "lom.get",
                    {"path": clip, "props": ["name", "length", "warping", "looping", "start_marker", "end_marker"]})
        if length < 4:
            s.info(name, f"not run: the clip is {length} beats long (at least 4 needed); turn Warp on")
            return
        volume = f"{path} mixer_device volume"

        def read():
            p = s.call("lom.get", {"path": volume, "props": ["value", "automation_state"]})["props"]
            return {"value": p["value"], "text": p["text"], "state": p["automation_state"]}

        before, copy = read(), None
        old = before["value"]
        s.info("A9 track volume before", before)
        try:
            env = s.call("automation.set", {"clip": clip, "param": volume, "mode": "linear", "points": [
                {"time": 0, "norm": 0.0}, {"time": length - 0.25, "norm": 1.0}]})
            s.info("A9 set_automation", f"steps={env['steps_written']} points={env['points']} "
                                        f"aligned_start={env['aligned_start']} warnings={env['warnings']}")
            copy = s.call("clips.duplicate_to_arrangement", {"clip": clip, "start_beats": START})
            s.info("A9 Arrangement copy", f"start={copy.get('start_time')} length={copy['length']}")
            span = min(length, copy["length"])
            gap = min(2.0, (span - 1.5) / 3)  # the last sample ends up to 1.2 beats after its start
            t0 = play_from_start(s, st)
            samples = [sample(s, read, t0, gap * n, span) for n in (1, 2, 3)]
            s.check(name, rising(samples) and playing_state(samples), show(samples))
        finally:
            # The track stays, so take back what was written to it. Each undo of a write runs on its own.
            s.step("A9 stop", lambda: stop(s))
            if copy is not None:
                s.step("A9 delete the Arrangement copy", lambda: s.call("clips.delete", {"clip": copy["path"]}))
            s.step("A9 clear the envelope", lambda: s.call("automation.clear", {"clip": clip, "param": volume}))
            s.step("A9 restore the track volume",
                   lambda: s.call("tracks.set", {"track": path, "volume": old}))
            s.step("A9 after cleanup", lambda: s.info("A9 after cleanup", f"volume was {old}, now {read()}"))

    def load_item(item, track):
        return s.call("browser.load", {"uri": item["uri"], "root": item["root"], "name_path": item["path"],
                                       "track": track})["loaded"]

    def load_midi():
        track = st["midi_track"] = s.create_track("Midi")
        expected = {"Device On"} | {p["name"] for p in json.loads(MIDI_PARAMS.read_text())["params"]}
        loaded = load_item(midi, track)
        names, got = set(), None
        for _ in range(10):  # a Max device, or its parameters, can arrive after the request
            loaded = loaded or next(iter(s.call("tracks.get", {"track": track})["devices"]), None)
            if loaded:
                got = s.call("devices.get", {"device": loaded["path"]})
                names = {p[1] for p in got["params"]}
                if names == expected:
                    break
            time.sleep(0.5)
        if got is None:
            s.check("B1 load Claude MIDI", False, f"no device on the track 5 s after loading {midi['uri']}")
            return
        st["midi"] = got["path"]
        s.check("B1 load Claude MIDI: class and parameters",
                got["class_name"] == "MxDeviceMidiEffect" and names == expected,
                f"class_name={got['class_name']} type={got['type']} {len(names)} parameter names, "
                f"missing {sorted(expected - names)}, extra {sorted(names - expected)}; from {midi['uri']}")

    def midi_monitor():
        """For the user's eyes only: the script cannot read what the device sends."""
        s.call("session.set", {"selected_track": st["midi_track"]})
        try:
            s.call("devices.insert", {"track": st["midi_track"], "name": "MIDI Monitor"})
        except BridgeError as e:
            s.info("B1 insert MIDI Monitor", f"refused: {error_text(e)}; loading it from the browser")
            item = index_item("MIDI Monitor")
            if item:
                load_item(item, st["midi_track"])
        time.sleep(1.5)  # Claude MIDI starts sending 1 s after it loads
        names = [d["name"] for d in s.call("tracks.get", {"track": st["midi_track"]})["devices"]]
        s.info("B1 MIDI Monitor", f"devices on {PREFIX}Midi: {names}; watch the MIDI Monitor during B2-B5"
               if len(names) > 1 else "not on the track: this run shows nothing of what the device sends")

    def midi_write():
        s.call("devices.set", {"device": st["midi"], "params": {"CC 1 Num": 74, "CC 1": 64}})
        time.sleep(PAUSE)
        got = {d["name"]: d["value"] for d in
               s.call("devices.get", {"device": st["midi"], "names": ["CC 1 Num", "CC 1"]})["detail"]}
        s.check("B2 set_device reads back", got == {"CC 1 Num": 74, "CC 1": 64}, f"wrote 74 and 64, read {got}")
        try:
            s.call("devices.set", {"device": st["midi"], "params": {"CC 1": 63.6}})
        except BridgeError as e:
            s.info("B2 write 63.6", f"refused: {error_text(e)}")
            return
        time.sleep(PAUSE)
        now = read_param(s, st["midi"], "CC 1")
        s.info("B2 write 63.6", f"read {now['value']} ({now['text']}) quantized={now['detail']['quantized']}")

    def cc_ramp(clip, first, last):
        return ("automation.set", {"clip": clip, "device": st["midi"], "param": "CC 1", "mode": "linear",
                                   "points": [{"time": 0, "value": first}, {"time": 7.75, "value": last}]})

    def clip_position():
        return s.call("lom.get", {"path": st["midi_clip"], "props": ["is_playing", "playing_position"]})["props"]

    def play_session_clip():
        """Launch the envelope clip at tempo 60; returns t0, the time.monotonic() at which it was at its start.

        The launch may wait for the launch quantization, so t0 comes from the clip's own position.
        """
        stop(s)
        s.call("session.set", {"tempo": 60.0})
        s.call("clips.fire", {"slot": f"{st['midi_track']} clip_slots 0"})
        give_up = time.monotonic() + 8.0
        while True:
            now = clip_position()
            if now["is_playing"] and now["playing_position"] > 0:
                return time.monotonic() - now["playing_position"]
            if time.monotonic() > give_up:
                raise RuntimeError(f"the Session clip did not start within 8 s, not measured: {now}")
            time.sleep(0.1)

    def sample_session_clip(t0, at):
        """Like sample(), but `beat` is the position inside the clip, which must not have looped yet."""
        time.sleep(max(0.0, t0 + at - time.monotonic()))
        out = read_param(s, st["midi"], "CC 1")
        now = clip_position()
        out["beat"] = now["playing_position"]
        if not now["is_playing"] or not at - 0.5 < out["beat"] < LENGTH:
            raise RuntimeError(f"Session clip not where it should be {at} s after the launch, not measured: {now}")
        return out

    def leave_session():
        """Stop, and hand the track back to the Arrangement: after a launch it plays the Session clip instead."""
        stop(s)
        s.call("clips.fire", {"slot": f"{st['midi_track']} clip_slots 0", "action": "stop"})

        def lit():
            return s.call("lom.get", {"path": "live_set", "props": ["back_to_arranger"]})["props"]["back_to_arranger"]

        before = lit()
        if before:
            s.call("lom.set", {"path": "live_set", "prop": "back_to_arranger", "value": type(before)(0)})
            time.sleep(PAUSE)
        s.info("B3 back_to_arranger after the Session clip", f"{before!r}, now {lit()!r}")

    def midi_session():
        clip, *_ = run_batch([
            ("clips.create_session", {"track": st["midi_track"], "slot": 0, "length_beats": LENGTH, "name": ENV_CLIP}),
            ("notes.add", {"clip": "$0.path", "notes": [
                {"pitch": 60 + i, "start": 2.0 * i, "duration": 1.0} for i in range(4)]}),
            cc_ramp("$0.path", 0, 127)])
        st["midi_clip"] = clip["path"]
        idle_volume("B3 CC 1 after set_automation, before any copy", st["midi"], "CC 1")
        try:
            t0 = play_session_clip()
            samples = [sample_session_clip(t0, at) for at in (2.0, 4.0, 6.0)]
        finally:
            s.step("B3 leave the Session clip", leave_session)
        s.check("B3 Session playback moves CC 1", rising(samples) and playing_state(samples),
                f"{'rises' if rising(samples) else 'does NOT rise'}: {show(samples)}")

    def midi_arrangement():
        s.call("clips.duplicate_to_arrangement", {"clip": st["midi_clip"], "start_beats": START})
        time.sleep(PAUSE)
        re_enable_if_overridden("B3", idle_volume("B3 CC 1 before Arrangement playback", st["midi"], "CC 1"),
                                st["midi"], "CC 1")
        samples = play_and_read(st["midi"], param="CC 1")
        s.check("B3 Arrangement playback moves CC 1", rising(samples) and playing_state(samples),
                f"{'rises' if rising(samples) else 'does NOT rise'}: {show(samples)}")

    def midi_override():
        """Does set_device stop the envelope of a playing Session clip? (phase-7.md 9)"""
        try:
            t0 = play_session_clip()
            before = sample_session_clip(t0, 1.0)
            s.call("devices.set", {"device": st["midi"], "params": {"CC 1": 5}})
            after = [sample_session_clip(t0, at) for at in (2.4, 3.6)]
        finally:
            s.step("B3 leave the Session clip", leave_session)
        held = all(x["value"] == 5 for x in after)
        s.info("B3 set_device while the Session clip plays",
               f"wrote 5; the envelope {'stops' if held else 'does NOT stop'}. before: {show([before])}; "
               f"then: {show(after)}")

    def midi_align():
        stop(s)
        s.call("devices.set", {"device": st["midi"], "params": {"CC 1": 0}})
        time.sleep(PAUSE)
        before = read_param(s, st["midi"], "CC 1")
        method, params = cc_ramp(st["midi_clip"], 100, 127)
        env = s.call(method, params)
        time.sleep(PAUSE)
        after = read_param(s, st["midi"], "CC 1")
        s.check("B4 set_automation writes its first point at once", before["value"] != 100 and after["value"] == 100,
                f"CC 1 {before['value']} -> {after['value']} while stopped; aligned_start={env['aligned_start']} "
                f"warnings={env['warnings']}")

    def midi_resend():
        got = []
        for value in (1, 0):
            s.call("devices.set", {"device": st["midi"], "params": {"Resend": value}})
            time.sleep(2.0)  # long enough to see the messages in the MIDI Monitor
            got.append(read_param(s, st["midi"], "Resend")["value"])
        s.check("B5 Resend reads back both ways", got == [1, 0], f"wrote 1 then 0, read {got}")

    s.info("wav for A9", f"{WAV} (silence, 8 beats at tempo 60)")
    s.step("A0 baseline", baseline)
    s.step("A1 prepare", prepare)
    for name, fn in (("A2 Arrangement playback", arrangement_playback), ("A3 envelopes", envelopes),
                     ("A4 override and recover", override), ("A4 Song.re_enable_automation", override_song),
                     ("A4b copy again", copy_again), ("A4c delete the copy", delete_copy)):
        if "copy" in st:
            s.step(name, fn)
        else:
            s.info(name, "skipped: A1 failed")
    for name, fn in (("A4d shorter copy", shorter_copy), ("A4e flat copy", flat_copy),
                     ("A4f undo", undo_steps), ("A5 cover a note clip", cover)):
        if "copy" in st:
            s.step(name, fn, soft=True)
        else:
            s.info(name, "skipped: A1 failed")
    s.step("A6 CC Control", cc_control, soft=True)
    s.step("A7 output routing", routing)
    s.step("A8 External Instrument", external_instrument, soft=True)
    s.step("A10 Song.start_time", song_start_time)
    if audio:
        s.step("A9 audio clip envelope", audio_clip)
    if midi:
        s.step("B1 load Claude MIDI", load_midi)
        for name, fn, needs, soft in (
                ("B1 MIDI Monitor", midi_monitor, "midi", True), ("B2 write parameters", midi_write, "midi", False),
                ("B3 Session clip", midi_session, "midi", False),
                ("B3 Arrangement", midi_arrangement, "midi_clip", False),
                ("B3 set_device while playing", midi_override, "midi_clip", True),
                ("B4 align_start", midi_align, "midi_clip", False), ("B5 Resend", midi_resend, "midi", False)):
            if needs in st:
                s.step(name, fn, soft=soft)
            else:
                s.info(name, f"skipped: {'B1' if needs == 'midi' else 'B1 or the B3 batch'} failed")


def cleanup(s, st):
    """Every part runs on its own, so one failure does not leave the rest undone."""
    state0 = st["state0"]

    def remove_tracks():
        # main() refused to start with any CC_EXT_ track other than the user's audio track, so these are ours.
        for t in reversed(s.tracks()):
            if t["name"].startswith(PREFIX) and t["name"] != AUDIO_TRACK:
                s.call("tracks.delete", {"track": t["path"]})

    def restore_selection():
        selected = state0["selected"]["track"]
        if selected and selected["path"]:
            s.call("session.set", {"selected_track": selected["path"]})

    def restore_position():
        params = {"position": max(0.0, state0["time"])}
        if state0["loop"]["on"]:
            params["loop"] = True
        s.call("session.set", params)

    def verify():
        time.sleep(PAUSE)
        now, names = s.call("session.get"), [t["name"] for t in s.tracks()]
        s.check("cleanup: tracks, tempo, loop and position as before",
                names == st["names0"] and math.isclose(now["tempo"], state0["tempo"], abs_tol=1e-3)
                and now["loop"]["on"] == state0["loop"]["on"] and not now["is_playing"]
                and abs(now["time"] - state0["time"]) < 0.01,
                f"tracks {len(st['names0'])}->{len(names)} tempo {state0['tempo']}->{now['tempo']} "
                f"loop {state0['loop']['on']}->{now['loop']['on']} time {state0['time']}->{now['time']} "
                f"is_playing={now['is_playing']}")

    for name, fn in (("stop", lambda: stop(s)), ("tempo", lambda: s.call("session.set", {"tempo": st["tempo0"]})),
                     ("tracks", remove_tracks), ("selected track", restore_selection),
                     ("position and loop", restore_position), ("check", verify)):
        s.step(f"cleanup: {name}", fn)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--yes", action="store_true", help="skip the empty-set confirmation")
    parser.add_argument("--audio", action="store_true", help=f"also run A9 on the clip you put in {AUDIO_TRACK}")
    parser.add_argument("--midi", action="store_true", help=f"also run B1-B5 on the installed {MIDI_DEVICE} device")
    args = parser.parse_args()

    midi = index_item(MIDI_DEVICE) if args.midi else None
    if args.midi and midi is None:
        print(f"{MIDI_DEVICE} is not in {BROWSER_INDEX}. With Live open run: bash scripts/install.sh, then "
              "uv run --python 3.11 scripts/build_browser_index.py --public", file=sys.stderr)
        return 2

    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    print(f"bridge {hello.get('bridge_version')} on Live {hello.get('live_version')}")
    s = Smoke(client)
    try:
        names = [t["name"] for t in s.tracks()]
        st = {"bridge_version": str(hello.get("bridge_version")), "live_version": hello.get("live_version"),
              "names0": names, "state0": s.call("session.get"), "start_time0": start_time(s),
              "tempo0": s.call("lom.get", {"path": "live_set", "props": ["tempo"]})["props"]["tempo"]}
        left = [n for n in names if n.startswith(PREFIX) and n != AUDIO_TRACK]
        if left:
            print(f"the set already has tracks named {left}; delete or rename them first", file=sys.stderr)
            return 2
        if st["state0"]["record_mode"]:
            print("Arrangement Record is on and this script plays the Arrangement; turn it off first", file=sys.stderr)
            return 2
        print(f"set has {len(names)} tracks: {names}")
        question = "Run on this set? Playback stops, and temporary tracks are created and deleted. [y/N] "
        if not args.yes and input(question).lower() != "y":
            return 1
        ensure_wav()
        try:
            run(s, st, args.audio, midi)
        finally:
            cleanup(s, st)
    finally:
        client.close()
    counts = {k: sum(r[0] == k for r in s.results) for k in ("pass", "fail", "info")}
    print(f"\n{counts['pass']} passed, {counts['fail']} failed, {counts['info']} info")
    print("Live's undo history now holds these changes: close the set instead of pressing Cmd+Z.")
    return 1 if counts["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
