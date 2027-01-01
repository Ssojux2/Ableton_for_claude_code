"""Smoke test of the MCP tools against a running Live (bridge >= 0.3.0, empty set): phase 7b and the way from
Session to the Arrangement.

    uv run --project mcp_server python scripts/smoke_mcp.py [--yes] [--midi]

It needs the `mcp` package, so it runs in the environment of mcp_server/, unlike the other smoke scripts. Do not
add inline script metadata (`# /// script`): uv would then ignore --project.

The MCP server runs inside this process and every step is an MCP tool call, so this covers what smoke_ext.py
(direct bridge calls) does not: transport with position, re_enable, and what `batch` refuses. Steps M1-M12 of
docs/design/phase-7.md 6.3, and steps H0-H9 of docs/design/arrange-handover.md 7.3 (launched Session clips, Back to
Arrangement, the main view). It does not cover permission prompts, hooks, the panel policy, or sound.

H0 finds out whether Live has loaded the Remote Script with the new view and arrangement_overridden fields. On an
older one the parts that need it are printed as "[info] ... skipped"; open a new Live set and run this again.

[info] lines carry results for docs/api-findings.md and do not fail the run. Temporary tracks are named CC_MCP_*
and the scene with the automation clips CC_MCP_AUTO; both are removed at the end, nothing else is deleted. The
tempo is 60 and the Arrangement loop off while the script plays; both are put back. Playback starts at beat 0
before it jumps to beat 16. H6 shows the Arrangement view for a moment and goes back.

M1a, M1b, M9 and H3 use `transport action=undo`, only to take back what this script has just done to its own tracks.
--midi also loads the Claude MIDI device (phase 7b-3) and writes a CC 1 envelope. It is not played, but the first
value goes out on that track's MIDI output at once.
"""

import argparse
import math
import sys
import time
from functools import partial

import anyio
from mcp import Client

from ableton_cc.server import create_server
from smoke_ext import WAV, ensure_wav, falling, moves, playing_state, rising, show

PREFIX = "CC_MCP_"
AUTO_SCENE = PREFIX + "AUTO"
ENV_CLIP = PREFIX + "ENV"
PAUSE = 0.3
START = 16.0  # where the envelope clip sits in the Arrangement
LENGTH = 8.0
MAX_UNDO = 4
PLAY_TRIES = 3
# Seconds after the jump at which a sample starts. A sample is up to 3 requests of 0.3-0.4 s, and the playhead is
# already up to 1.2 beats past START when transport returns (bridge 0.3.0 needs one more read than a reloaded one),
# so the last one still ends inside the clip.
SAMPLE_AT = (1.0, 3.0, 5.0)


LAUNCHED = 1.0  # seconds a launched Session clip plays
SKIPPED = "skipped (not run: reload the Remote Script)"


class ToolFailed(Exception):
    """An MCP tool answered with an error."""


class Smoke:
    def __init__(self, client):
        self.client = client
        self.results = []

    async def tool(self, tool_name, /, **args):
        result = await self.client.call_tool(tool_name, args)
        if result.is_error:
            raise ToolFailed(" ".join(getattr(c, "text", "") for c in result.content))
        return result.structured_content

    async def refusal(self, tool_name, /, **args):
        """The error text of a call that must be refused; "" when it was accepted."""
        try:
            await self.tool(tool_name, **args)
        except ToolFailed as e:
            return str(e)
        return ""

    async def batch(self, *ops):
        """Results of a batch of (tool, params). Raises when an op failed: what follows would measure nothing."""
        r = await self.tool("batch", ops=[{"tool": name, "params": params} for name, params in ops])
        bad = [f"{x['tool']}: {x.get('error') or 'skipped'}" for x in r["results"] if not x.get("ok")]
        if bad:
            raise RuntimeError(f"batch failed, not measured: {'; '.join(bad)}")
        return [x["result"] for x in r["results"]]

    def check(self, name, ok, evidence=""):
        self.say("pass" if ok else "fail", name, evidence)
        return ok

    def info(self, name, evidence):
        self.say("info", name, evidence)

    def say(self, status, name, evidence):
        self.results.append((status, name, evidence))
        print(f"[{status}] {name} — {evidence}", flush=True)

    async def step(self, name, fn, soft=False):
        """Run one step. soft: a tool error is a finding ([info]), not a failure."""
        try:
            await fn()
        except ToolFailed as e:
            if soft:
                self.info(name, f"refused: {e}")
            else:
                self.check(name, False, str(e))
        except Exception as e:  # noqa: BLE001
            self.check(name, False, f"{type(e).__name__}: {e}")

    async def children(self, prop):
        """[{path, type, name}] of the set's tracks or scenes (get_session_overview stops at 64)."""
        return (await self.tool("lom_children", path="live_set", prop=prop, limit=512))["items"]

    async def names(self, prop="tracks"):
        return [item["name"] for item in await self.children(prop)]

    async def create_track(self, suffix):
        return (await self.tool("create_track", kind="midi", name=PREFIX + suffix))["path"]

    async def stop(self):
        await self.tool("transport", action="stop")

    async def lit(self):
        """Is Live's Back to Arrangement button lit? Works on every bridge."""
        return (await self.tool("lom_get", path="live_set", props=["back_to_arranger"]))["props"]["back_to_arranger"]

    async def launch_and_stop(self, clip):
        try:
            await self.tool("fire_clip", slot=clip)
            await anyio.sleep(LAUNCHED)
        finally:
            await self.stop()


def ramp(clip, first, last, **target):
    """A set_automation op with re_enable over the whole clip."""
    return ("set_automation", {"clip": clip, "mode": "linear", "re_enable": True, **target, "points": [
        {"time": 0, "norm": first}, {"time": LENGTH - 0.25, "norm": last}]})


def copy_to_start(clip):
    return ("duplicate_clip_to_arrangement", {"clip": clip, "start_beats": START})


def state_change(item, before, called):
    """Did this re_enable item start from `before` (None: any), call or not, and end switched on?"""
    return (str(item.get("param", "")).startswith("live_set ") and item.get("called") is called
            and item.get("automation_state") == 1 and (before is None or item.get("before") == before))


async def run(s, st, midi):
    async def volume():
        """Operator Volume."""
        d = (await s.tool("get_device", device=st["op"], names=["Volume"]))["detail"][0]
        return {"value": d["value"], "text": d["text"], "state": d["automation_state"]}

    async def mixer():
        p = (await s.tool("lom_get", path=st["mixer"], props=["value", "automation_state"]))["props"]
        return {"value": p["value"], "text": p["text"], "state": p["automation_state"]}

    async def mixer_and_volume():
        return {**await mixer(), "volume": await volume()}

    def one(reading):
        return f"value={reading['value']} ({reading['text']}) automation_state={reading['state']!r}"

    async def play_from_start():
        """Play the Arrangement from START (design 3.3, step 6.2): up to 3 tries until the playhead is there."""
        for _ in range(PLAY_TRIES):
            await s.stop()
            try:
                position = (await s.tool("transport", action="play", position=START))["position"]
            except ToolFailed as e:
                if "playback started" not in str(e):
                    raise
                position = str(e)
            else:
                if position["jumped"]:
                    return
        raise RuntimeError(f"playback did not jump to beat {START} in {PLAY_TRIES} tries; not measured ({position})")

    async def play_and_read(read=volume):
        """Three readings during Arrangement playback from START. `beat` is read after the value."""
        samples = []
        try:
            await play_from_start()
            t0 = time.monotonic()
            for at in SAMPLE_AT:
                await anyio.sleep(max(0.0, t0 + at - time.monotonic()))
                out = await read()
                now = await s.tool("get_session_state")
                if not now["is_playing"] or not START < now["time"] < START + LENGTH:
                    raise RuntimeError(f"playhead outside the clip: time={now['time']} "
                                       f"is_playing={now['is_playing']}; read so far: {show(samples)}")
                samples.append({**out, "beat": now["time"]})
        finally:
            await s.stop()
        return samples

    async def batch_refuses_transport():
        before = await s.names()
        text = await s.refusal("batch", ops=[
            {"tool": "create_track", "params": {"kind": "midi", "name": PREFIX + "Refused"}},
            {"tool": "transport", "params": {"action": "play"}}])
        # "Nothing was run" is the MCP server's wording; the bridge would refuse this batch too, without it.
        s.check("M4 batch refuses transport before running anything",
                "ops[1]" in text and "transport" in text and "Nothing was run" in text
                and await s.names() == before, text or "accepted")

    async def undo_once():
        """One undo; False when there is nothing to undo."""
        if not (await s.tool("get_session_state"))["can_undo"]:
            return False
        await s.tool("transport", action="undo")
        await anyio.sleep(PAUSE)
        return True

    async def undo_create(step, track):
        """Undo until `track`, made by this script, is gone (at most MAX_UNDO). Returns the count, None if it stayed."""
        name = PREFIX + track
        for count in range(1, MAX_UNDO + 1):
            if not await undo_once():
                s.info(step, f"can_undo is false after {count - 1} undo; {name} is still there")
                return None
            names = await s.names()
            if name not in names:
                s.check(f"{step}: the undo took back nothing but this script's track", names == st["names0"],
                        f"tracks {st['names0']} -> {names}")
                return count
        s.info(step, f"{name} is still there after {MAX_UNDO} undo; cleanup deletes it")
        return None

    async def undo_of_position():
        step = "M1a undo steps of transport play position"
        await s.create_track("U1")
        await s.tool("transport", action="play", position=8.0)
        await s.stop()
        count = await undo_create(step, "U1")
        if count is not None:
            s.info(step, f"{count} undo removed the track: play with a position (and stop) adds {count - 1} step(s)")

    async def undo_of_loop():
        step = "M1b undo steps of a loop write"
        loop = (await s.tool("get_session_state"))["loop"]["on"]
        await s.create_track("U2")
        for value in (not loop, loop):
            await s.tool("set_session_state", loop=value)
            await anyio.sleep(PAUSE)  # applied on Live's next tick
        count = await undo_create(step, "U2")
        if count is not None:
            s.info(step, f"{count} undo removed the track: one loop write adds {(count - 1) / 2:g} step(s)")

    async def detect():
        methods = (await s.tool("lom_describe", path="live_app view"))["methods"]
        st["new"] = "focus_view" in methods
        s.info("H0 Remote Script", f"{'reloaded: has' if st['new'] else 'older: does not have'} the new fields; "
                                   f"methods of live_app view: {methods}")

    async def undo_of_hand_over():
        step = "H3 undo steps of back_to_arrangement and view"

        async def count(label, hand_over):
            """Undo needed to take back a track with a clip, after launching it and calling hand_over()."""
            _, clip = await s.batch(
                ("create_track", {"kind": "midi", "name": PREFIX + "U3"}),
                ("create_session_clip", {"track": "$0.path", "slot": 0, "length_beats": LENGTH}))
            await s.launch_and_stop(clip["path"])
            await hand_over()
            return await undo_create(f"{step} ({label})", "U3")

        async def nothing():
            pass

        async def back():
            s.info(step, f"before back_to_arrangement the button was {'lit' if await s.lit() else 'NOT lit'}")
            await s.tool("set_session_state", back_to_arrangement=True)

        async def back_and_view():
            await back()
            view = st["state0"]["view"]
            for name in ("session" if view == "arrangement" else "arrangement", view):
                await s.tool("set_session_state", view=name)

        try:
            base = await count("a: launch and stop only", nothing)
            if base is None:
                return
            pressed = await count("b: and back_to_arrangement", back)
            if pressed is None:
                return
            s.info(step, f"a={base} b={pressed}: back_to_arrangement adds {pressed - base} step(s)")
            if not st.get("new"):
                s.info(f"{step} (c: and two view writes)", SKIPPED)
            elif not st["state0"].get("view"):
                s.info(f"{step} (c: and two view writes)", "skipped: the view at the start could not be read")
            else:
                both = await count("c: and two view writes", back_and_view)
                if both is not None:
                    s.info(step, f"b={pressed} c={both}: one view write adds {(both - pressed) / 2:g} step(s)")
        finally:
            await s.tool("set_session_state", back_to_arrangement=True)

    async def prepare():
        await s.stop()
        await s.tool("set_session_state", tempo=60.0, loop=False)
        track = await s.create_track("Op")
        device = (await s.tool("insert_device", track=track, name="Operator"))["path"]
        st.update(track=track, op=device, mixer=f"{track} mixer_device volume")
        s.info("prepare", f"track={track} device={device}")

    async def position():
        try:
            await s.stop()
            for label in ("from stopped", "while playing"):
                got = (await s.tool("transport", action="play", position=START))["position"]
                s.check(f"M2 play position={START:g} {label}",
                        got["jumped"] is True and START <= got["time"] < START + 2, got)
            await anyio.sleep(0.5)
            later = (await s.tool("get_session_state"))["time"]
            s.check("M2 the playhead goes on", later > got["time"], f"{got['time']} -> {later}")
        finally:
            await s.stop()

    async def position_zero():
        try:
            await s.stop()
            got = (await s.tool("transport", action="play", position=0.0))["position"]
            s.check("M3 play position=0", got["jumped"] is True and got["time"] < 2, got)
        finally:
            await s.stop()

    async def place():
        scene, clip, env, _ = await s.batch(
            ("create_scene", {"name": AUTO_SCENE}),
            ("create_session_clip", {"track": st["track"], "slot": "$0.index", "length_beats": LENGTH,
                                     "name": ENV_CLIP}),
            ramp("$1.path", 0.0, 1.0, device=st["op"], param="Volume"), copy_to_start("$1.path"))
        st.update(scene=scene["index"], clip=clip["path"])
        samples = await play_and_read()
        s.check("M5 place: automation on, Volume rises",
                state_change(env["re_enable"][0], None, False) and rising(samples) and playing_state(samples),
                f"re_enable={env['re_enable']}; {show(samples)}")

    def volume_batch(first, last):
        return s.batch(ramp(st["clip"], first, last, device=st["op"], param="Volume"), copy_to_start(st["clip"]))

    async def fix():
        env, _ = await volume_batch(1.0, 0.0)
        samples = await play_and_read()
        s.check("M5 fix: turned back on, Volume falls",
                state_change(env["re_enable"][0], 2, True) and falling(samples) and playing_state(samples),
                f"re_enable={env['re_enable']}; {show(samples)}")

    async def undo_of_fix():
        """Nothing may be written between the batch and the undo."""
        name = "M9 one undo takes back a fix batch and its re_enable"
        before = await s.names()
        env, _ = await volume_batch(0.0, 1.0)
        if not await undo_once():
            s.check(name, False, "can_undo is false")
            return
        names = await s.names()
        if names != before:
            s.check(name, False, f"the undo changed the tracks: {before} -> {names}")
            return
        s.info("M9 Volume after the undo", f"re_enable was {env['re_enable']}; now {one(await volume())}")
        samples = await play_and_read()
        s.check(name, falling(samples), f"Volume falls again when it works: {show(samples)}")

    async def write_then_re_enable():
        half = {"Volume": {"norm": 0.5}}
        await s.tool("set_device", device=st["op"], params=half)
        written = await volume()
        got = await s.tool("set_device", device=st["op"], re_enable=["Volume"])
        samples = await play_and_read()
        s.check("M7 set_device: a write overrides, re_enable turns back on, Volume moves",
                written["state"] == 2 and state_change(got["re_enable"][0], 2, True) and moves(samples)
                and playing_state(samples), f"after the write: {one(written)}; {got}; {show(samples)}")
        text = await s.refusal("set_device", device=st["op"], params=half, re_enable=["Volume"])
        s.check("M7 set_device refuses params with re_enable", "cannot be combined" in text, text or "accepted")

    async def re_enable_in_batch():
        await s.tool("set_device", device=st["op"], params={"Volume": {"norm": 0.5}})
        got, = await s.batch(("set_device", {"device": st["op"], "re_enable": ["Volume"]}))
        s.check("M7 batch: set_device re_enable",
                set(got) == {"path", "re_enable"} and state_change(got["re_enable"][0], 2, True), got)
        results = await s.batch(
            ("create_track", {"kind": "midi", "name": PREFIX + "Batch"}),
            ("insert_device", {"track": "$0.path", "name": "Operator"}),
            ("create_session_clip", {"track": "$0.path", "slot": st["scene"], "length_beats": LENGTH,
                                     "name": ENV_CLIP}),
            ramp("$2.path", 0.0, 1.0, device="$1.path", param="Volume"), copy_to_start("$2.path"))
        item = results[3]["re_enable"][0]
        s.check("M7 batch: from a new track to the Arrangement copy", item.get("automation_state") == 1, item)

    async def write_then_copy():
        _, params = ramp(st["clip"], 0.0, 1.0, device=st["op"], param="Volume")
        env = await s.tool("set_automation", **params)
        await s.tool("duplicate_clip_to_arrangement", clip=st["clip"], start_beats=START)
        idle = await volume()
        samples = await play_and_read()
        s.check("M8 without batch, re_enable before the copy: automation on, Volume rises",
                idle["state"] == 1 and rising(samples) and playing_state(samples),
                f"re_enable={env['re_enable']}; after the copy: {one(idle)}; {show(samples)}")

    def mixer_batch(first, last):
        return s.batch(ramp(st["clip"], first, last, param=st["mixer"]), copy_to_start(st["clip"]))

    async def mixer_volume():
        for label, first, last, before, called, direction in (
                ("place: automation on, track volume rises", 0.2, 0.8, None, False, rising),
                ("fix: turned back on, track volume falls", 0.8, 0.2, 2, True, falling)):
            env, _ = await mixer_batch(first, last)
            samples = await play_and_read(mixer_and_volume)
            s.check(f"M6 {label}", state_change(env["re_enable"][0], before, called) and direction(samples)
                    and playing_state(samples), f"re_enable={env['re_enable']}; {show(samples)}")
            other = [{**x["volume"], "beat": x["beat"]} for x in samples]
            follows = rising(other) and playing_state(other)
            s.info("M6 Operator Volume, the other envelope of the same clip",
                   f"{'still follows' if follows else 'does NOT follow'} the rising envelope of M8: {show(other)}")

    async def set_track_volume():
        await s.tool("set_track", track=st["track"], volume_db=-6.0)
        written = await mixer()
        env, _ = await mixer_batch(0.8, 0.2)
        s.info("M10 set_track on an automated track volume",
               f"{'overrides' if written['state'] == 2 else 'does NOT override'} it: {one(written)}; then the fix "
               f"batch {'turns it back on' if env['re_enable'][0].get('automation_state') == 1 else 'does NOT turn it on'}: "
               f"{env['re_enable']}")

    async def batch_refuses_renumbering():
        before = await s.names()
        name, params = ramp(st["clip"], 0.0, 1.0, device=st["op"], param="Volume")
        text = await s.refusal("batch", ops=[
            {"tool": name, "params": params},
            {"tool": "create_track", "params": {"kind": "midi", "name": PREFIX + "Refused"}}])
        s.check("M11 batch refuses create_track after re_enable",
                "ops[1] (create_track)" in text and "ops[0]" in text and await s.names() == before,
                text or "accepted")

    async def play_arrangement():
        """transport play from 0, then the launched track while it plays."""
        try:
            played = await s.tool("transport", action="play", position=0.0)
            return played, await s.tool("get_track", track=st["h"])
        finally:
            await s.stop()

    async def read_overridden(name, track, expected):
        """The fields only a reloaded bridge has; the overview leaves the key out when it is false."""
        if not st.get("new"):
            s.info(f"{name}: get_session_state, get_session_overview, get_track", SKIPPED)
            return
        got = {"get_session_state": (await s.tool("get_session_state")).get("arrangement_overridden", "no key"),
               "get_session_overview": (await s.tool("get_session_overview")).get("arrangement_overridden", "no key"),
               "get_track": track.get("arrangement_overridden", "no key")}
        s.check(f"{name}: get_session_state, get_session_overview, get_track",
                got == {"get_session_state": expected, "get_session_overview": expected or "no key",
                        "get_track": expected}, got)

    async def launched_track_ignores_arrangement():
        track, clip, _ = await s.batch(
            ("create_track", {"kind": "midi", "name": PREFIX + "H"}),
            ("create_session_clip", {"track": "$0.path", "slot": 0, "length_beats": LENGTH}),
            ("add_notes", {"clip": "$1.path", "notes": [{"pitch": 60, "start": 0, "duration": 1}]}))
        st.update(h=track["path"], h_clip=clip["path"])
        await s.launch_and_stop(st["h_clip"])
        arranged = await s.tool("arrange_sections", sections=[{"name": "H", "bars": 2, "clips": [st["h_clip"]]}])
        played, track = await play_arrangement()

        def warns(result):
            return (result.get("arrangement_overridden") is True
                    and any("back_to_arrangement" in w for w in result.get("warnings", [])))
        s.check("H1 a launched track keeps off the Arrangement, and the results say so",
                warns(arranged) and warns(played) and track["playing_slot_index"] == 0,
                f"arrangement_overridden: arrange_sections {arranged.get('arrangement_overridden')}, transport "
                f"{played.get('arrangement_overridden')}; warnings: {len(arranged.get('warnings', []))}, "
                f"{len(played.get('warnings', []))}; playing_slot_index={track['playing_slot_index']}")
        await read_overridden("H1", track, True)

    async def hand_back():
        got = await s.tool("set_session_state", back_to_arrangement=True)
        played, track = await play_arrangement()
        s.check("H2 back_to_arrangement gives the track back",
                got["arrangement_overridden"] is False and "warnings" not in got
                and played["arrangement_overridden"] is False and "warnings" not in played
                and track["playing_slot_index"] == -1,
                f"arrangement_overridden: set_session_state {got['arrangement_overridden']}, transport "
                f"{played['arrangement_overridden']}; warnings: {got.get('warnings')}, {played.get('warnings')}; "
                f"playing_slot_index={track['playing_slot_index']}")
        await read_overridden("H2", track, False)

    async def stop_is_read_back():
        try:
            played = await s.tool("transport", action="play")
        finally:
            stopped = await s.tool("transport", action="stop")
        s.check("H9 transport stop returns is_playing=false", stopped["is_playing"] is False,
                f"is_playing={stopped['is_playing']}")
        s.info("H9 transport play", f"is_playing={played['is_playing']}")

    async def hand_back_while_playing():
        try:
            await s.tool("fire_clip", slot=st["h_clip"])
            await anyio.sleep(LAUNCHED)
            got = await s.tool("set_session_state", back_to_arrangement=True)
            track, now = await s.tool("get_track", track=st["h"]), await s.tool("get_session_state")
        finally:
            await s.stop()
        s.info("H4 back_to_arrangement while the Session clip plays",
               f"arrangement_overridden={got['arrangement_overridden']} warnings={got.get('warnings')} "
               f"playing_slot_index={track['playing_slot_index']} is_playing={now['is_playing']} "
               f"time {got['time']} -> {now['time']}")

    async def lom_set_back_to_arranger():
        await s.launch_and_stop(st["h_clip"])
        before = await s.lit()
        target = {"path": "live_set", "prop": "back_to_arranger"}
        got = await s.tool("lom_set", **target, value=False)
        s.check("H5 lom_set returns the value Live ended up with",
                before is True and got["value"] is False and bool(got.get("note")), f"before: {before}; {got}")
        name = "H5 lom_set takes 0 for a bool"
        text = await s.refusal("lom_set", **target, value=0)
        if st.get("new"):
            s.check(name, not text, text or "accepted")
        else:
            s.info(name, f"{SKIPPED}; this bridge: {text or 'accepted'}")

    async def main_view():
        name = "H6 set_session_state view"
        if not st.get("new"):
            text = await s.refusal("set_session_state", view="arrangement")
            s.check(f"{name}: an older bridge says what to do", "needs a newer ClaudeBridge" in text, text or "accepted")
            s.info(f"{name}: switching", SKIPPED)
            return
        seen, warnings = [], []
        for view in ("arrangement", "session"):
            for result in (await s.tool("set_session_state", view=view), await s.tool("get_session_state")):
                seen.append(result.get("view"))
                warnings += result.get("warnings", [])
        s.check(name, seen == ["arrangement", "arrangement", "session", "session"] and not warnings,
                f"view after each call: {seen}; warnings: {warnings}")

    async def lom_views():
        if not st.get("new"):
            s.info("H7 lom_* on the views", SKIPPED)
            return
        app_view = (await s.tool("lom_get", path="live_app view"))["props"]
        s.check("H7 lom_get live_app view", "focused_document_view" in app_view, app_view)
        clip = (await s.tool("get_track", track=st["h"]))["arrangement_clips"][0]["path"]
        for label, path in (("Track.View", st["h"]), ("Clip.View", clip), ("Device.View", st["op"])):
            props = (await s.tool("lom_get", path=f"{path} view"))["props"]
            s.check(f"H7 lom_get {label}", bool(props), props)
            described = await s.tool("lom_describe", path=f"{path} view")
            s.info(f"H7 lom_describe {label}", f"props {[p['name'] for p in described['props']]} "
                                               f"methods {described['methods']}")
        for method, args in (("available_main_views", []), ("is_view_visible", ["Arranger"])):
            try:
                result = (await s.tool("lom_call", path="live_app view", method=method, args=args))["result"]
            except ToolFailed as e:
                result = f"refused: {e}"
            s.info(f"H7 lom_call {method}", result)
        text = await s.refusal("lom_call", path="live_app view", method="scroll_view")
        s.check("H7 scroll_view stays refused", "not allowed" in text, text or "accepted")

    async def envelopes_on_arrangement_clip():
        target = {"param": f"{st['h']} mixer_device volume"}

        async def volume_now():
            p = (await s.tool("lom_get", path=target["param"], props=["value", "automation_state"]))["props"]
            return {"value": p["value"], "automation_state": p["automation_state"]}

        _, params = ramp(st["h_clip"], 0.2, 0.8, **target)
        await s.tool("set_automation", **params)
        await s.tool("arrange_sections", sections=[{"name": "H", "bars": 2, "clips": [st["h_clip"]]}])
        clip = (await s.tool("get_track", track=st["h"]))["arrangement_clips"][0]["path"]
        got = await s.tool("get_automation", clip=clip, **target)
        s.check("H8 get_automation on an Arrangement clip: note", got["exists"] is False and "note" in got, got)
        for what in (target, {"all": True}):
            got = await s.tool("clear_automation", clip=clip, **what)
            s.check(f"H8 clear_automation {'all' if 'all' in what else 'param'} on an Arrangement clip: note",
                    "note" in got, got)
        before = await volume_now()
        _, params = ramp(clip, 0.5, 0.8, **target)  # 0.5 differs from the start of the Session envelope
        text = await s.refusal("set_automation", **params)
        s.check("H8 set_automation on an Arrangement clip: says what to do instead",
                "Arrangement clips cannot take envelopes" in text, text or "accepted")
        after = await volume_now()
        s.check("H8 the refused set_automation left the parameter alone", after == before, f"{before} -> {after}")

    async def simpler():
        ensure_wav()
        device = (await s.tool("insert_device", track=await s.create_track("Simpler"), name="Simpler"))["path"]

        async def parameters():
            return [p[1] for p in (await s.tool("get_device", device=device))["params"]]

        lists = {"empty": await parameters()}
        for mode in (1, 2):
            await s.tool("simpler_set_sample", device=device, path=str(WAV), playback_mode=mode)
            await anyio.sleep(PAUSE)
            lists[f"sample, playback_mode={mode}"] = await parameters()
        first = lists["empty"]
        changed = {label: names for label, names in lists.items() if names != first}
        s.info("M12 Simpler parameter names and order",
               f"the same {len(first)} before and after simpler_set_sample" if not changed else
               f"CHANGED, so simpler_set_sample belongs in RENUMBERING: empty: {first}; {changed}")

    async def claude_midi():
        name = "M5 --midi: CC 1 of Claude MIDI"
        found = (await s.tool("browser_search", query="Claude MIDI"))["items"]
        item = next((i for i in found if i["name"].removesuffix(".amxd").casefold() == "claude midi"), None)
        if item is None:
            s.check(name, False, f"no Claude MIDI device in the browser (phase 7b-3, install.sh); found {found}")
            return
        track = await s.create_track("Midi")
        loaded = (await s.tool("load_browser_item", uri=item["uri"], root=item["root"], name_path=item["path"],
                               track=track))["loaded"]
        for _ in range(10):  # Max devices can arrive after the request
            if loaded:
                break
            await anyio.sleep(0.5)
            loaded = next(iter((await s.tool("get_track", track=track))["devices"]), None)
        if not loaded:
            s.check(name, False, "the device did not load within 5 s")
            return
        _, env, _ = await s.batch(
            ("create_session_clip", {"track": track, "slot": st.get("scene", 0), "length_beats": LENGTH,
                                     "name": ENV_CLIP}),
            ramp("$0.path", 0.0, 1.0, device=loaded["path"], param="CC 1"), copy_to_start("$0.path"))
        got = env["re_enable"][0]
        s.check(name, str(got.get("param", "")).startswith("live_set ") and got.get("automation_state") == 1, got)

    await s.step("H0 Remote Script", detect)
    await s.step("M4 batch refuses transport", batch_refuses_transport)
    await s.step("M1a undo of a position write", undo_of_position, soft=True)
    await s.step("M1b undo of loop writes", undo_of_loop, soft=True)
    await s.step("H3 undo of back_to_arrangement and view", undo_of_hand_over, soft=True)
    await s.step("prepare", prepare)
    creators = {"op": "prepare", "clip": "M5 place", "h": "H1"}
    for needs, name, fn in (
            ("op", "M2 position", position), ("op", "M3 position 0", position_zero), ("op", "M5 place", place),
            ("clip", "M5 fix", fix), ("clip", "M9 undo", undo_of_fix), ("clip", "M7 set_device", write_then_re_enable),
            ("clip", "M7 batch", re_enable_in_batch), ("clip", "M8 order", write_then_copy),
            ("clip", "M6 mixer", mixer_volume), ("clip", "M10 set_track", set_track_volume),
            ("clip", "M11 renumbering", batch_refuses_renumbering),
            ("op", "H1 a launched track", launched_track_ignores_arrangement), ("h", "H2 hand back", hand_back),
            ("op", "H9 stop", stop_is_read_back), ("h", "H4 while playing", hand_back_while_playing),
            ("h", "H5 lom_set", lom_set_back_to_arranger), ("op", "H6 view", main_view), ("h", "H7 lom", lom_views),
            ("h", "H8 envelopes", envelopes_on_arrangement_clip)):
        if needs in st:
            await s.step(name, fn, soft=fn in (set_track_volume, hand_back_while_playing))
        else:
            s.check(name, False, f"not run: {creators[needs]} failed")
    await s.step("M12 Simpler", simpler, soft=True)
    if midi:
        await s.step("M5 --midi", claude_midi)


async def cleanup(s, st):
    """Every part runs on its own, so one failure does not leave the rest undone."""
    state0 = st["state0"]

    async def hand_back():
        if await s.lit():  # a step stopped halfway; smoke() refused to start with the button lit
            await s.tool("set_session_state", back_to_arrangement=True)

    async def restore_view():
        if state0.get("view"):  # a reloaded bridge
            await s.tool("set_session_state", view=state0["view"])

    async def restore_tempo():
        await s.tool("set_session_state", tempo=st["tempo0"])

    async def remove_tracks():
        # smoke() refused to start with any CC_MCP_ track or scene in the set, so these are ours.
        for t in reversed(await s.children("tracks")):
            if t["name"].startswith(PREFIX):
                await s.tool("delete_track", track=t["path"])

    async def remove_scene():
        """Only when its row is empty: deleting a scene deletes the clips of every track in it."""
        for scene in reversed(await s.children("scenes")):
            if not scene["name"].startswith(PREFIX):
                continue
            if (await s.tool("lom_get", path=scene["path"], props=["is_empty"]))["props"]["is_empty"]:
                await s.tool("delete_scene", scene=scene["path"])
            else:
                s.check("cleanup: scene", False, f"{scene['name']} still holds clips; not deleted")

    async def restore_selection():
        selected = {f"selected_{k}": v["path"] for k in ("track", "scene")
                    if (v := state0["selected"][k]) and v["path"]}
        if selected:
            await s.tool("set_session_state", **selected)

    async def restore_position():
        await s.tool("set_session_state", position=max(0.0, state0["time"]), loop=state0["loop"]["on"])

    async def verify():
        await anyio.sleep(PAUSE)
        now, tracks, scenes = await s.tool("get_session_state"), await s.names(), await s.names("scenes")
        lit = await s.lit()
        s.check("cleanup: tracks, scenes, tempo, loop, position, view and Back to Arrangement as before",
                tracks == st["names0"] and scenes == st["scenes0"]
                and math.isclose(now["tempo"], state0["tempo"], abs_tol=1e-3)
                and now["loop"]["on"] == state0["loop"]["on"] and not now["is_playing"]
                and abs(now["time"] - state0["time"]) < 0.01
                and now.get("view") == state0.get("view") and not lit,
                f"tracks {len(st['names0'])}->{len(tracks)} scenes {len(st['scenes0'])}->{len(scenes)} "
                f"tempo {state0['tempo']}->{now['tempo']} loop {state0['loop']['on']}->{now['loop']['on']} "
                f"time {state0['time']}->{now['time']} is_playing={now['is_playing']} "
                f"view {state0.get('view')}->{now.get('view')} back_to_arranger={lit}")

    for name, fn in (("stop", s.stop), ("Back to Arrangement", hand_back), ("tempo", restore_tempo), ("tracks", remove_tracks), ("scene", remove_scene),
                     ("selection", restore_selection), ("position and loop", restore_position),
                     ("view", restore_view), ("check", verify)):
        await s.step(f"cleanup: {name}", fn)


async def smoke(args):
    """The exit code. It is returned, not raised: SystemExit inside the client's task group becomes a group."""
    async with Client(create_server()) as client:
        s = Smoke(client)
        try:
            hello = await s.tool("bridge_status")
            names, scenes = await s.names(), await s.names("scenes")
            st = {"names0": names, "scenes0": scenes, "state0": await s.tool("get_session_state"),
                  "tempo0": (await s.tool("lom_get", path="live_set", props=["tempo"]))["props"]["tempo"]}
            lit = await s.lit()
        except ToolFailed as e:
            print(f"could not read the set: {e}", file=sys.stderr)
            return 2
        print(f"bridge {hello.get('bridge_version')} on Live {hello.get('live_version')}")
        left = [n for n in names + scenes if n.startswith(PREFIX)]
        if left:
            print(f"the set already has tracks or scenes named {left}; delete or rename them first", file=sys.stderr)
            return 2
        if st["state0"]["record_mode"]:
            print("Arrangement Record is on and this script plays the Arrangement; turn it off first", file=sys.stderr)
            return 2
        if lit:  # the script cannot put this back
            print("Back to Arrangement is lit; press it in Live first", file=sys.stderr)
            return 2
        print(f"set has {len(names)} tracks: {names}")
        question = ("Run on this set? Playback stops, temporary tracks and a scene are created, played and deleted, "
                    "undo is used on them, and the main view switches back and forth. [y/N] ")
        if not args.yes and input(question).lower() != "y":
            return 1
        try:
            await run(s, st, args.midi)
        finally:
            with anyio.CancelScope(shield=True):  # also after Ctrl-C
                await cleanup(s, st)
    counts = {k: sum(r[0] == k for r in s.results) for k in ("pass", "fail", "info")}
    print(f"\n{counts['pass']} passed, {counts['fail']} failed, {counts['info']} info")
    print("Live's undo history now holds these changes: close the set instead of pressing Cmd+Z.")
    return 1 if counts["fail"] else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--yes", action="store_true", help="skip the empty-set confirmation")
    parser.add_argument("--midi", action="store_true", help="also write a CC 1 envelope with the Claude MIDI device")
    return anyio.run(partial(smoke, parser.parse_args()))


if __name__ == "__main__":
    sys.exit(main())
