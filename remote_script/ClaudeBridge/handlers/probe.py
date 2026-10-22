"""Phase 0 probe: checks which Live Object Model APIs exist and work in this Live version.

`probe.capabilities` only introspects classes. `probe.functional` creates temporary tracks named
CC_PROBE_* at the end of the set, runs isolated checks on them and removes them again. It runs in
stages because undo and some loads can only be observed on a later tick.
"""

import os
import time
from collections import deque

import Live

from ..dispatcher import INVALID_PARAMS, RpcError

PREFIX = "CC_PROBE_"
MIDI_NAME = PREFIX + "MIDI"
AUDIO_NAME = PREFIX + "AUDIO"
UNDO_NAME = PREFIX + "UNDO"

STAGES = ("main", "recheck", "undo_prepare", "undo_apply", "undo_verify", "cleanup")

# (row prefix, path below the Live module, member names)
CAPABILITY_TARGETS = [
    ("Song", ("Song", "Song"), [
        "begin_undo_step", "end_undo_step", "undo", "can_undo", "move_device", "create_midi_track",
        "create_audio_track", "delete_track", "scale_name", "root_note", "scale_mode", "scale_intervals",
        "tuning_system"]),
    ("Track", ("Track", "Track"), [
        "insert_device", "delete_device", "create_midi_clip", "create_audio_clip", "take_lanes",
        "create_take_lane", "arrangement_clips", "duplicate_clip_to_arrangement"]),
    ("Clip", ("Clip", "Clip"), [
        "get_notes_extended", "add_new_notes", "apply_note_modifications", "remove_notes_extended",
        "automation_envelope", "create_automation_envelope", "clear_envelope", "is_arrangement_clip"]),
    ("AutomationEnvelope", ("Clip", "AutomationEnvelope"), ["insert_step", "value_at_time"]),
    ("DeviceParameter", ("DeviceParameter", "DeviceParameter"), ["display_value", "str_for_value"]),
    ("SimplerDevice", ("SimplerDevice", "SimplerDevice"), ["replace_sample", "sample"]),
    ("RackDevice", ("RackDevice", "RackDevice"), ["insert_chain", "chains", "can_have_chains"]),
    ("Browser", ("Browser", "Browser"), [
        "load_item", "audio_effects", "instruments", "drums", "sounds", "user_library"]),
    ("Application", ("Application", "Application"), ["browser"]),
]

MEMBER_DUMP = [
    ("Song.Song", ("Song", "Song")),
    ("Song.Song.View", ("Song", "Song", "View")),
    ("Track.Track", ("Track", "Track")),
    ("Clip.Clip", ("Clip", "Clip")),
    ("Clip.AutomationEnvelope", ("Clip", "AutomationEnvelope")),
    ("ClipSlot.ClipSlot", ("ClipSlot", "ClipSlot")),
    ("Device.Device", ("Device", "Device")),
    ("DeviceParameter.DeviceParameter", ("DeviceParameter", "DeviceParameter")),
    ("SimplerDevice.SimplerDevice", ("SimplerDevice", "SimplerDevice")),
    ("RackDevice.RackDevice", ("RackDevice", "RackDevice")),
    ("Browser.Browser", ("Browser", "Browser")),
    ("Browser.BrowserItem", ("Browser", "BrowserItem")),
    ("Application.Application", ("Application", "Application")),
    ("Application.Application.View", ("Application", "Application", "View")),
    ("Scene.Scene", ("Scene", "Scene")),
]


def _resolve(path):
    obj = Live
    for name in path:
        obj = getattr(obj, name)
    return obj


def _kind(attr):
    if isinstance(attr, property):
        return "property"
    if callable(attr):
        return "method"
    return "other"


def _find_track(song, name):
    for track in song.tracks:
        if track.name == name:
            return track
    return None


def _cleanup_leftovers(song):
    deleted = 0
    for index in range(len(song.tracks) - 1, -1, -1):
        if song.tracks[index].name.startswith(PREFIX):
            song.delete_track(index)
            deleted += 1
    return deleted


def _new_track(song, kind):
    """Create a track at the end. Older APIs return None, so fall back to the last track."""
    before = len(song.tracks)
    ret = song.create_midi_track(-1) if kind == "midi" else song.create_audio_track(-1)
    if len(song.tracks) != before + 1:
        return ret, None
    return ret, song.tracks[len(song.tracks) - 1]


def _find_browser_item(root, name, max_depth=3, max_visits=500):
    """Breadth-first search for a loadable item called `name`; falls back to the first loadable item."""
    fallback = None
    visits = 0
    todo = deque((child, 1) for child in root.children)
    while todo and visits < max_visits:
        item, depth = todo.popleft()
        visits += 1
        if item.is_loadable:
            if item.name == name:
                return item, visits
            if fallback is None:
                fallback = item
        if depth < max_depth:
            todo.extend((child, depth + 1) for child in item.children)
    return fallback, visits


def _class_names(track):
    return [d.class_name for d in track.devices]


class _Ctx:
    def __init__(self, song, app, audio_file):
        self.song = song
        self.app = app
        self.audio_file = audio_file
        self.tm = None
        self.ta = None
        self.clip = None
        self.simpler = None


class Probe:
    def __init__(self, surface, logger):
        self._surface = surface
        self._log = logger
        self._deferred = {}
        self._undo_state = {}

    # ---- capabilities ---------------------------------------------------------------------

    def capabilities(self, params):
        checks = {}
        for prefix, path, names in CAPABILITY_TARGETS:
            try:
                cls = _resolve(path)
            except AttributeError:
                cls = None
            for name in names:
                key = "%s.%s" % (prefix, name)
                if cls is None or not hasattr(cls, name):
                    checks[key] = {"exists": False, "kind": "missing"}
                else:
                    checks[key] = {"exists": True, "kind": _kind(getattr(cls, name))}
        members = {}
        for label, path in MEMBER_DUMP:
            try:
                members[label] = sorted(n for n in dir(_resolve(path)) if not n.startswith("_"))
            except AttributeError:
                members[label] = None
        return {
            "version": {"live": self._surface.live_version, "python": self._surface.python_version},
            "checks": checks,
            "members": members,
        }

    # ---- functional -----------------------------------------------------------------------

    def functional(self, params):
        stage = params.get("stage")
        if stage not in STAGES:
            raise RpcError(INVALID_PARAMS, "stage must be one of %s" % ", ".join(STAGES))
        audio_file = params.get("audio_file")
        if audio_file is not None and not isinstance(audio_file, str):
            raise RpcError(INVALID_PARAMS, "audio_file must be a string path")
        song = self._surface.song()
        result = {"stage": stage, "tracks_before": len(song.tracks), "checks": []}
        getattr(self, "_stage_" + stage)(song, params, result["checks"])
        result["tracks_after"] = len(song.tracks)
        return result

    def _run(self, out, status, name, fn, needs=()):
        entry = {"name": name, "status": "skip", "detail": {}, "exc_type": None, "exc_msg": None, "ms": 0.0}
        missing = [n for n in needs if status.get(n) != "pass"]
        if missing:
            entry["detail"]["skipped_because"] = missing
        else:
            started = time.perf_counter()
            try:
                entry["status"] = fn(entry["detail"])
            except Exception as e:
                entry["status"] = "error"
                entry["exc_type"] = type(e).__name__
                entry["exc_msg"] = str(e)
            entry["ms"] = round((time.perf_counter() - started) * 1000.0, 2)
        status[name] = entry["status"]
        out.append(entry)
        return entry["status"]

    def _stage_main(self, song, params, out):
        _cleanup_leftovers(song)
        self._deferred = {}
        ctx = _Ctx(song, Live.Application.get_application(), params.get("audio_file"))
        status = {}
        tm_ok = ("create_midi_track",)
        ok = False
        try:
            self._run(out, status, "create_midi_track", lambda d: self._c_create_midi_track(ctx, d))
            self._run(out, status, "insert_device_simpler", lambda d: self._c_insert_simpler(ctx, d), tm_ok)
            self._run(out, status, "insert_device_utility", lambda d: self._c_insert_utility(ctx, d), tm_ok)
            self._run(out, status, "move_device", lambda d: self._c_move_device(ctx, d),
                      ("insert_device_simpler", "insert_device_utility"))
            self._run(out, status, "create_midi_clip_arrangement", lambda d: self._c_arrangement_clip(ctx, d), tm_ok)
            self._run(out, status, "notes_api", lambda d: self._c_notes(ctx, d), tm_ok)
            self._run(out, status, "clip_envelope", lambda d: self._c_clip_envelope(ctx, d), ("notes_api",))
            self._run(out, status, "display_value", lambda d: self._c_display_value(ctx, d), tm_ok)
            self._run(out, status, "scale_props", lambda d: self._c_scale_props(ctx, d))
            self._run(out, status, "take_lanes", lambda d: self._c_take_lanes(ctx, d), tm_ok)
            self._run(out, status, "rack_insert_chain", lambda d: self._c_rack_insert_chain(ctx, d), tm_ok)
            # Browser load goes last among checks that change tm's device count, so recheck can
            # compare against a fixed expected count.
            self._run(out, status, "browser_load_item", lambda d: self._c_browser_load(ctx, d), tm_ok)
            self._run(out, status, "create_audio_clip", lambda d: self._c_audio_clip(ctx, d))
            self._run(out, status, "simpler_replace_sample", lambda d: self._c_replace_sample(ctx, d),
                      ("insert_device_simpler",))
            ok = True
        finally:
            if not ok:
                _cleanup_leftovers(song)

    def _stage_recheck(self, song, params, out):
        status = {}
        try:
            for name, info in sorted(self._deferred.items()):
                self._run(out, status, name + "_recheck", lambda d, n=name, i=info: self._recheck(song, n, i, d))
        finally:
            self._deferred = {}
            _cleanup_leftovers(song)

    def _stage_undo_prepare(self, song, params, out):
        _cleanup_leftovers(song)
        self._undo_state = {}
        group = params.get("group", True)

        def check(d):
            n0 = len(song.tracks)
            self._undo_state["n0"] = n0
            d["group"] = bool(group)
            if group:
                song.begin_undo_step()
            try:
                _, t = _new_track(song, "midi")
                t.name = UNDO_NAME
                t.clip_slots[0].create_clip(4.0)
                t.mixer_device.volume.value = 0.5
            finally:
                if group:
                    song.end_undo_step()
            d["n0"] = n0
            d["n1"] = len(song.tracks)
            d["state"] = self._undo_track_state(song)
            return "pass" if len(song.tracks) == n0 + 1 else "fail"

        self._run(out, {}, "undo_prepare", check)

    def _undo_track_state(self, song):
        t = _find_track(song, UNDO_NAME)
        if t is None:
            return {"track": False}
        return {
            "track": True,
            "has_clip": bool(t.clip_slots[0].has_clip),
            "volume": round(t.mixer_device.volume.value, 4),
        }

    def _stage_undo_apply(self, song, params, out):
        def check(d):
            d["can_undo"] = bool(song.can_undo)
            song.undo()
            return "pass"

        self._run(out, {}, "undo_apply", check)

    def _stage_undo_verify(self, song, params, out):
        # keep=True leaves the state in place so the host can undo again and see how many
        # undo steps the grouped change really took.
        keep = bool(params.get("keep", False))

        def check(d):
            n0 = self._undo_state.get("n0")
            d["n0"] = n0
            d["n_now"] = len(song.tracks)
            d["state"] = self._undo_track_state(song)
            d["can_undo"] = bool(song.can_undo)
            d["can_redo"] = bool(song.can_redo)
            d["undo_track_left"] = d["state"]["track"]
            if n0 is None:
                d["reason"] = "undo_prepare did not run"
                return "skip"
            return "pass" if d["n_now"] == n0 and not d["undo_track_left"] else "fail"

        try:
            self._run(out, {}, "undo_verify", check)
        finally:
            if not keep:
                self._undo_state = {}
                _cleanup_leftovers(song)

    def _stage_cleanup(self, song, params, out):
        def check(d):
            d["deleted"] = _cleanup_leftovers(song)
            return "pass"

        self._run(out, {}, "cleanup", check)

    # ---- main-stage checks (each returns "pass" | "fail" | "skip") ------------------------

    def _c_create_midi_track(self, ctx, d):
        ret, tm = _new_track(ctx.song, "midi")
        d["return_type"] = type(ret).__name__
        if tm is None:
            return "fail"
        tm.name = MIDI_NAME
        ctx.tm = tm
        d["has_midi_input"] = bool(tm.has_midi_input)
        return "pass" if tm.has_midi_input else "fail"

    def _c_insert_simpler(self, ctx, d):
        tm = ctx.tm
        n = len(tm.devices)
        ret = tm.insert_device("Simpler", 0)
        d["return_type"] = type(ret).__name__
        d["devices"] = _class_names(tm)
        if len(tm.devices) == n + 1 and tm.devices[0].class_name == "OriginalSimpler":
            ctx.simpler = tm.devices[0]
            return "pass"
        return "fail"

    def _c_insert_utility(self, ctx, d):
        tm = ctx.tm
        n = len(tm.devices)
        ret = tm.insert_device("Utility", n)
        d["return_type"] = type(ret).__name__
        d["devices"] = _class_names(tm)
        if len(tm.devices) != n + 1:
            return "fail"
        d["class_name"] = tm.devices[n].class_name
        # Utility's internal class name is StereoGain.
        return "pass" if d["class_name"] in ("StereoGain", "Utility") else "fail"

    def _c_move_device(self, ctx, d):
        # An audio effect cannot sit before the instrument, so insert EQ Eight after Utility and move
        # it between Simpler and Utility: [Simpler, Utility, EQ8] -> [Simpler, EQ8, Utility].
        tm = ctx.tm
        tm.insert_device("EQ Eight", len(tm.devices))
        d["before"] = _class_names(tm)
        moved = tm.devices[len(tm.devices) - 1]
        moved_class = moved.class_name
        ret = ctx.song.move_device(moved, tm, 1)
        d["return_type"] = type(ret).__name__
        d["after"] = _class_names(tm)
        return "pass" if len(tm.devices) > 1 and tm.devices[1].class_name == moved_class else "fail"

    def _c_arrangement_clip(self, ctx, d):
        tm = ctx.tm
        clip = tm.create_midi_clip(0.0, 4.0)
        d["return_type"] = type(clip).__name__
        d["arrangement_clips"] = len(tm.arrangement_clips)
        if clip is None:
            return "fail"
        d["is_arrangement_clip"] = bool(clip.is_arrangement_clip)
        return "pass" if clip.is_arrangement_clip and len(tm.arrangement_clips) == 1 else "fail"

    def _c_notes(self, ctx, d):
        tm = ctx.tm
        slot = tm.clip_slots[0]
        slot.create_clip(4.0)
        clip = slot.clip
        ctx.clip = clip
        spec = Live.Clip.MidiNoteSpecification(pitch=60, start_time=0.0, duration=1.0, velocity=100, mute=False)
        ids = clip.add_new_notes((spec,))
        d["add_return"] = repr(ids)
        notes = clip.get_notes_extended(0, 128, 0.0, 4.0)
        d["first_read"] = [n.pitch for n in notes]
        if len(notes) != 1 or notes[0].pitch != 60:
            return "fail"
        notes[0].pitch = 62
        clip.apply_note_modifications(notes)
        d["second_read"] = [n.pitch for n in clip.get_notes_extended(0, 128, 0.0, 4.0)]
        return "pass" if d["second_read"] == [62] else "fail"

    def _c_clip_envelope(self, ctx, d):
        clip = ctx.clip
        param = ctx.tm.mixer_device.volume
        d["before"] = repr(clip.automation_envelope(param))
        env = clip.create_automation_envelope(param)
        d["create_return"] = type(env).__name__
        env.insert_step(0.0, 1.0, 0.5)
        d["value_at_0.5"] = env.value_at_time(0.5)
        exists_now = clip.automation_envelope(param) is not None
        d["envelope_exists_after"] = exists_now
        return "pass" if abs(d["value_at_0.5"] - 0.5) < 1e-3 and exists_now else "fail"

    def _c_display_value(self, ctx, d):
        # Live 12.4.6: display_value is a number in display units (e.g. 0.0 for "0.0 dB");
        # the text form comes from str_for_value(value).
        param = ctx.tm.mixer_device.volume
        d["display_value"] = param.display_value
        d["display_value_type"] = type(param.display_value).__name__
        d["str_for_value"] = param.str_for_value(param.value)
        is_number = isinstance(param.display_value, (int, float)) and not isinstance(param.display_value, bool)
        return "pass" if is_number and d["str_for_value"] else "fail"

    def _c_scale_props(self, ctx, d):
        song = ctx.song
        d["scale_name"] = song.scale_name
        d["root_note"] = song.root_note
        d["scale_mode"] = song.scale_mode
        d["scale_intervals"] = list(song.scale_intervals)
        try:
            d["tuning_system"] = repr(song.tuning_system)
        except Exception as e:
            d["tuning_system_error"] = "%s: %s" % (type(e).__name__, e)
        old = song.root_note
        try:
            song.root_note = (old + 1) % 12
            written = song.root_note
        finally:
            song.root_note = old
        d["written"] = written
        d["restored"] = song.root_note
        return "pass" if written == (old + 1) % 12 and song.root_note == old else "fail"

    def _c_take_lanes(self, ctx, d):
        tm = ctx.tm
        n = len(tm.take_lanes)
        ret = tm.create_take_lane()
        d["return_type"] = type(ret).__name__
        d["before"] = n
        d["after"] = len(tm.take_lanes)
        return "pass" if d["after"] == n + 1 else "fail"

    def _c_rack_insert_chain(self, ctx, d):
        tm = ctx.tm
        n_dev = len(tm.devices)
        tm.insert_device("Audio Effect Rack", n_dev)
        if len(tm.devices) != n_dev + 1:
            d["devices"] = _class_names(tm)
            return "fail"
        rack = tm.devices[n_dev]
        d["class_name"] = rack.class_name
        d["can_have_chains"] = bool(rack.can_have_chains)
        if not rack.can_have_chains:
            return "fail"
        n = len(rack.chains)
        ret = rack.insert_chain(n)
        d["return_type"] = type(ret).__name__
        d["chains_before"] = n
        d["chains_after"] = len(rack.chains)
        return "pass" if d["chains_after"] == n + 1 else "fail"

    def _c_browser_load(self, ctx, d):
        song, tm = ctx.song, ctx.tm
        browser = ctx.app.browser
        item, visits = _find_browser_item(browser.audio_effects, "Utility")
        d["visits"] = visits
        if item is None:
            d["reason"] = "no loadable item under audio_effects"
            return "fail"
        d["item_name"] = item.name
        d["item_uri"] = item.uri
        prev = song.view.selected_track
        d["prev_selected"] = prev.name
        n = len(tm.devices)
        try:
            song.view.selected_track = tm
            browser.load_item(item)
        finally:
            song.view.selected_track = prev
        d["devices_before"] = n
        d["devices_after"] = len(tm.devices)
        if len(tm.devices) == n + 1:
            return "pass"
        d["deferred"] = True
        self._deferred["browser_load_item"] = {"expected_devices": n + 1}
        return "fail"

    def _c_audio_clip(self, ctx, d):
        path = ctx.audio_file
        if not path or not os.path.exists(path):
            d["reason"] = "audio_file missing: %r" % (path,)
            return "skip"
        _, ta = _new_track(ctx.song, "audio")
        if ta is None:
            d["reason"] = "create_audio_track did not add a track"
            return "fail"
        ta.name = AUDIO_NAME
        ctx.ta = ta
        clip = ta.create_audio_clip(path, 0.0)
        d["return_type"] = type(clip).__name__
        d["arrangement_clips"] = len(ta.arrangement_clips)
        if len(ta.arrangement_clips) == 1:
            return "pass"
        d["deferred"] = True
        self._deferred["create_audio_clip"] = {}
        return "fail"

    def _c_replace_sample(self, ctx, d):
        path = ctx.audio_file
        if not path or not os.path.exists(path):
            d["reason"] = "audio_file missing: %r" % (path,)
            return "skip"
        simpler = ctx.simpler
        ret = simpler.replace_sample(path)
        d["return_type"] = type(ret).__name__
        sample = simpler.sample
        d["sample_file"] = sample.file_path if sample is not None else None
        if sample is not None and sample.file_path.endswith(os.path.basename(path)):
            return "pass"
        d["deferred"] = True
        self._deferred["simpler_replace_sample"] = {"basename": os.path.basename(path)}
        return "fail"

    # ---- recheck ----------------------------------------------------------------------------

    def _recheck(self, song, name, info, d):
        if name == "browser_load_item":
            tm = _find_track(song, MIDI_NAME)
            d["devices"] = len(tm.devices) if tm is not None else None
            d["expected"] = info["expected_devices"]
            return "pass" if tm is not None and len(tm.devices) == info["expected_devices"] else "fail"
        if name == "create_audio_clip":
            ta = _find_track(song, AUDIO_NAME)
            d["arrangement_clips"] = len(ta.arrangement_clips) if ta is not None else None
            return "pass" if ta is not None and len(ta.arrangement_clips) == 1 else "fail"
        if name == "simpler_replace_sample":
            tm = _find_track(song, MIDI_NAME)
            simplers = [dev for dev in (tm.devices if tm is not None else []) if dev.class_name == "OriginalSimpler"]
            sample = simplers[0].sample if simplers else None
            d["sample_file"] = sample.file_path if sample is not None else None
            return "pass" if sample is not None and sample.file_path.endswith(info["basename"]) else "fail"
        d["reason"] = "no recheck rule"
        return "skip"


def register(dispatcher, surface, logger):
    probe = Probe(surface, logger)
    dispatcher.register("probe.capabilities", probe.capabilities, timeout=15.0, batchable=False, undo_step=False)
    dispatcher.register("probe.functional", probe.functional, timeout=120.0, batchable=False, undo_step=False)
