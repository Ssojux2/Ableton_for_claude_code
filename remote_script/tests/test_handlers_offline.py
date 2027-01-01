"""Domain, lom and batch handlers against the fake Live set (handlers called through the dispatcher)."""

import json
import os
import socket
import tempfile
import threading
import time
import unittest

import fake_live  # noqa: F401  (installs stubs)
from fake_live import FakeCInstance

from ClaudeBridge import config, create_instance
from ClaudeBridge import dispatcher as dispatcher_module


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


C_MINOR_BAR = [{"pitch": p, "start": 0.0, "duration": 4.0, "velocity": 90} for p in (48, 51, 55)]


class _BridgeTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._saved = {k: getattr(config, k) for k in ("TOKEN_PATH", "PORT", "LOG_DIR", "LOG_FILE")}
        config.TOKEN_PATH = os.path.join(self.tmp.name, "token")
        with open(config.TOKEN_PATH, "w") as f:
            f.write("tok\n")
        config.PORT = _free_port()
        config.LOG_DIR = self.tmp.name
        config.LOG_FILE = os.path.join(self.tmp.name, "bridge.log")
        self.bridge = create_instance(FakeCInstance())
        self.song = self.bridge.song()

    def tearDown(self):
        self.bridge.disconnect()
        for k, v in self._saved.items():
            setattr(config, k, v)
        self.tmp.cleanup()

    def call(self, method, params=None):
        result = self.bridge._dispatcher.handler(method)(params or {})
        json.dumps(result)  # results must be JSON-serializable
        return result

    def assertInvalid(self, method, params, fragment=""):
        # create_instance hot-reloads modules, so look the class up after the reload.
        with self.assertRaises(dispatcher_module.RpcError) as ctx:
            self.call(method, params)
        self.assertEqual(ctx.exception.code, -32602)
        self.assertIn(fragment, ctx.exception.message)


class HandlerTest(_BridgeTestBase):
    # ---- session -------------------------------------------------------------------------

    def test_overview_shape(self):
        self.song.tracks[0].clip_slots[0].create_clip(16.0).name = "Intro"
        self.song.tracks[1].mute = True
        ov = self.call("session.overview")
        self.assertEqual(ov["sig"], "4/4")
        self.assertEqual(ov["scale"], {"root": "C", "name": "Major", "on": True})
        self.assertIsNone(ov["loop"])
        t0, t1 = ov["tracks"]
        self.assertEqual(t0["clips"], [[0, "Intro", 16.0]])
        self.assertNotIn("mute", t0)
        self.assertTrue(t1["mute"])
        self.assertEqual(t0["vol"], "0.0 dB")
        self.assertEqual(ov["counts"], {"tracks": 2, "returns": 1, "scenes": 8, "slots_scanned": 8})
        self.assertLess(len(json.dumps(ov)), 2048)

    def test_session_set_and_transport(self):
        state = self.call("session.set", {"tempo": 98.5, "root_note": 9, "scale_name": "Minor", "loop": True})
        self.assertEqual(state["tempo"], 98.5)
        self.assertEqual(state["scale"]["root_name"], "A")
        self.assertTrue(state["loop"]["on"])
        self.assertEqual(state["pending"], {"loop": True})
        self.assertInvalid("session.set", {"tempo": 5}, "out of range")
        self.assertTrue(self.call("session.transport", {"action": "play"})["is_playing"])
        self.assertTrue(self.call("session.transport", {"action": "undo"})["changed"])
        self.assertInvalid("session.transport", {"action": "rewind"})

    # ---- tracks --------------------------------------------------------------------------

    def test_track_create_set_delete(self):
        t = self.call("tracks.create", {"kind": "midi", "name": "Bass", "color_index": 5})
        self.assertEqual((t["path"], t["name"], t["kind"], t["color_index"]), ("live_set tracks 2", "Bass", "midi", 5))
        t = self.call("tracks.set", {"track": 2, "volume_db": -6.0, "pan": -0.5, "mute": True})
        self.assertEqual(t["volume"]["text"], "-6.0 dB")
        self.assertEqual(t["pan"]["text"], "25L")
        self.assertTrue(t["mute"])
        self.assertInvalid("tracks.set", {"track": 2, "volume": 0.5, "volume_db": -3.0}, "not both")
        r = self.call("tracks.create", {"kind": "return"})
        self.assertEqual(r["kind"], "return")
        self.assertEqual(self.call("tracks.delete", {"track": "live_set tracks 2"})["tracks"], 2)
        self.assertInvalid("tracks.delete", {"track": "live_set master_track"}, "master")
        self.assertEqual(self.call("tracks.duplicate", {"track": 0})["path"], "live_set tracks 1")

    def test_numeric_string_refs_are_indexes(self):
        self.assertEqual(self.call("tracks.set", {"track": "1", "mute": True})["path"], "live_set tracks 1")
        self.assertEqual(self.call("tracks.set", {"track": " -1 ", "solo": True})["path"], "live_set tracks 1")
        self.assertInvalid("tracks.set", {"track": "7", "mute": True}, "out of range")
        self.assertEqual(self.call("scenes.set", {"scene": "0", "name": "Intro"})["path"], "live_set scenes 0")
        self.assertInvalid("clips.get", {"clip": "0"}, "live_set")

    # ---- clips & notes -------------------------------------------------------------------

    def test_clip_and_notes(self):
        clip = self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 16, "name": "Cm"})
        path = clip["path"]
        self.assertEqual(path, "live_set tracks 0 clip_slots 0 clip")
        self.assertInvalid("clips.create_session", {"track": 0, "slot": 0, "length_beats": 4}, "replace")
        notes = [dict(n, start=bar * 4.0) for bar in range(4) for n in C_MINOR_BAR]
        added = self.call("notes.add", {"clip": path, "notes": notes})
        self.assertEqual((added["added"], added["note_count"]), (12, 12))
        got = self.call("notes.get", {"clip": path})
        self.assertEqual(got["count"], 12)
        self.assertEqual([n["pitch"] for n in got["notes"][:3]], [48, 51, 55])
        self.assertNotIn("mute", got["notes"][0])
        first = got["notes"][0]["id"]
        mod = self.call("notes.modify", {"clip": path, "notes": [{"id": first, "pitch": 60, "velocity": 50}]})
        self.assertEqual((mod["notes"][0]["pitch"], mod["notes"][0]["velocity"]), (60, 50.0))
        self.assertEqual(self.call("notes.remove", {"clip": path, "ids": [first]})["note_count"], 11)
        self.assertEqual(self.call("notes.remove", {"clip": path, "start": 12.0, "end": 16.0})["note_count"], 8)
        replaced = self.call("notes.add", {"clip": path, "notes": C_MINOR_BAR, "replace": "all"})
        self.assertEqual((replaced["removed"], replaced["note_count"]), (8, 3))
        self.assertInvalid("notes.add", {"clip": path, "notes": [{"pitch": 128, "start": 0, "duration": 1}]}, "pitch")

    def test_clip_loop_order(self):
        path = self.call("clips.create_session", {"track": 0, "slot": 1, "length_beats": 16})["path"]
        c = self.call("clips.set", {"clip": path, "loop_start": 20.0, "loop_end": 24.0})  # end first
        self.assertEqual(c["loop"], [20.0, 24.0])
        c = self.call("clips.set", {"clip": path, "loop_start": 0.0, "loop_end": 8.0})  # start first
        self.assertEqual(c["loop"], [0.0, 8.0])
        self.assertInvalid("clips.set", {"clip": path, "loop_start": 8.0, "loop_end": 4.0}, "greater")

    def test_arrangement_clips(self):
        session = self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 8})["path"]
        arr = self.call("clips.create_arrangement", {"track": 0, "start_beats": 0, "length_beats": 8})
        self.assertTrue(arr["is_arrangement"])
        dup = self.call("clips.duplicate_to_arrangement", {"clip": session, "start_beats": 16})
        self.assertEqual(dup["start_time"], 16.0)
        self.call("clips.delete", {"clip": arr["path"]})
        self.assertEqual(len(self.song.tracks[0].arrangement_clips), 1)
        self.call("clips.delete", {"clip": session})
        self.assertFalse(self.song.tracks[0].clip_slots[0].has_clip)

    def test_scenes(self):
        s = self.call("scenes.create", {"name": "Drop"})
        self.assertEqual((s["index"], s["name"]), (8, "Drop"))
        self.assertEqual(self.call("scenes.duplicate", {"scene": 8})["index"], 9)
        self.assertTrue(self.call("scenes.fire", {"scene": 8})["fired"])
        self.assertEqual(self.call("scenes.delete", {"scene": 9})["scenes"], 9)

    # ---- lom ------------------------------------------------------------------------------

    def test_lom_generic(self):
        got = self.call("lom.get", {"path": "live_set", "props": ["tempo", "is_playing"]})
        self.assertEqual(got["props"], {"tempo": 120.0, "is_playing": False})
        self.assertEqual(self.call("lom.get", {"path": "live_set tracks 0 mixer_device volume"})["props"]["text"],
                         "0.0 dB")
        self.assertEqual(self.call("lom.set", {"path": "live_set", "prop": "tempo", "value": 100})["value"], 100)
        view = self.call("lom.get", {"path": "live_set view", "props": ["selected_track"]})
        self.assertEqual(view["props"]["selected_track"]["path"], "live_set tracks 0")
        moved = self.call("lom.set", {"path": "live_set view", "prop": "selected_track", "value": "live_set tracks 1"})
        self.assertEqual(moved["value"]["path"], "live_set tracks 1")
        for value in (1, 0):  # Max writes bools as 0 and 1
            self.assertIs(self.call("lom.set", {"path": "live_set", "prop": "loop", "value": value})["value"],
                          bool(value))
        for value in (2, -1, 1.0, "true"):
            self.assertInvalid("lom.set", {"path": "live_set", "prop": "loop", "value": value},
                               "value: 'loop' is a bool; pass true or false")
        created = self.call("lom.call", {"path": "live_set tracks 0 clip_slots 3", "method": "create_clip",
                                         "args": [4.0]})
        self.assertEqual(created["result"]["path"], "live_set tracks 0 clip_slots 3 clip")
        self.assertInvalid("lom.call", {"path": "live_set", "method": "_private"}, "not allowed")
        self.assertInvalid("lom.call", {"path": "live_set", "method": "add_tempo_listener"}, "not allowed")
        self.assertInvalid("lom.call", {"path": "live_set", "method": "create_midi_track", "args": []}, "argument")
        desc = self.call("lom.describe", {"path": "live_set"})
        props = {p["name"]: p for p in desc["props"]}
        self.assertTrue(props["tempo"]["settable"])
        self.assertFalse(props["is_playing"]["settable"])
        self.assertIn("create_midi_track", desc["methods"])
        self.assertEqual(self.call("lom.children", {"path": "live_set"})["children"]["tracks"], 2)
        items = self.call("lom.children", {"path": "live_set", "prop": "tracks", "limit": 1})
        self.assertEqual((items["total"], len(items["items"])), (2, 1))

    # ---- batch ----------------------------------------------------------------------------

    def test_batch_refs_and_stop_on_error(self):
        result = self.call("batch", {"ops": [
            {"method": "tracks.create", "params": {"kind": "midi", "name": "Chords"}},
            {"method": "clips.create_session", "params": {"track": "$0.path", "slot": 0, "length_beats": 16}},
            {"method": "notes.add", "params": {"clip": "$1.path", "notes": C_MINOR_BAR}},
            {"method": "tracks.set", "params": {"track": "live_set tracks 99", "mute": True}},
            {"method": "tracks.set", "params": {"track": 0, "mute": True}},
        ]})
        self.assertEqual(result["completed"], 3)
        self.assertEqual(result["failed_at"], 3)
        self.assertEqual(result["results"][2]["result"]["added"], 3)
        self.assertFalse(result["results"][3]["ok"])
        self.assertTrue(result["results"][4]["skipped"])
        self.assertFalse(self.song.tracks[0].mute)

    def test_batch_rejects_non_batchable_before_running(self):
        self.assertInvalid("batch", {"ops": [{"method": "tracks.create", "params": {"kind": "midi"}},
                                             {"method": "tracks.delete", "params": {"track": 0}}]}, "cannot run")
        self.assertEqual(len(self.song.tracks), 2)
        self.assertInvalid("batch", {"ops": [{"method": "batch", "params": {}}]}, "cannot run")

    def test_batch_bad_reference(self):
        result = self.call("batch", {"ops": [{"method": "tracks.get", "params": {"track": "$3.path"}}],
                                     "stop_on_error": False})
        self.assertIn("$3", result["results"][0]["error"]["message"])

    def test_registered_timeouts(self):
        dispatcher = self.bridge._dispatcher
        self.assertEqual(dispatcher.timeout_for("batch"), 30.0)
        self.assertEqual(dispatcher.timeout_for("tracks.get"), config.DEFAULT_TIMEOUT)
        config.METHOD_TIMEOUTS["tracks.get"] = 1.0
        try:
            self.assertEqual(dispatcher.timeout_for("tracks.get"), 1.0)
        finally:
            del config.METHOD_TIMEOUTS["tracks.get"]


class HandoverTest(_BridgeTestBase):
    """Session -> Arrangement: the five classes named View, and the new result fields
    (docs/design/arrange-handover.md 7.1, R1-R11)."""

    def setUp(self):
        super().setUp()
        # The fake Application is shared by every test.
        saved = fake_live.APP.view
        self.addCleanup(setattr, fake_live.APP, "view", saved)
        fake_live.APP.view = fake_live.ApplicationView(fake_live.APP)

    def fire(self):
        self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 4})
        self.call("clips.fire", {"slot": "live_set tracks 0 clip_slots 0"})

    def lom(self, path):
        """(type, props of the default summary, methods) of one object."""
        got, described = self.call("lom.get", {"path": path}), self.call("lom.describe", {"path": path})
        self.assertEqual(got["type"], described["type"])
        return got["type"], got["props"], described["methods"]

    def test_application_view(self):
        kind, props, methods = self.lom("live_app view")
        self.assertEqual(kind, "View")
        self.assertEqual(props, {"focused_document_view": "Session", "browse_mode": False})
        self.assertEqual(methods, ["available_main_views", "focus_view", "hide_view", "is_view_visible", "show_view"])

    def test_song_view(self):
        kind, props, methods = self.lom("live_set view")
        self.assertEqual(kind, "View")
        self.assertEqual(props["selected_track"]["path"], "live_set tracks 0")
        self.assertEqual(methods, ["select_device"])

    def test_other_views_have_a_summary_but_no_methods(self):
        kind, props, methods = self.lom("live_set tracks 0 view")
        self.assertEqual((kind, props, methods), ("View", {"is_collapsed": False}, []))
        self.assertInvalid("lom.call", {"path": "live_set tracks 0 view", "method": "focus_view", "args": ["Session"]},
                           "method not allowed: View.focus_view")

    def call_app_view(self, method, *args):
        return self.call("lom.call", {"path": "live_app view", "method": method, "args": list(args)})["result"]

    def test_focus_view(self):
        for name, view in (("Arranger", "arrangement"), ("Session", "session")):
            self.call_app_view("focus_view", name)
            self.assertEqual(self.call("session.get")["view"], view)
        self.assertTrue(self.call_app_view("is_view_visible", "Session"))
        self.assertIn("Arranger", self.call_app_view("available_main_views"))

    def test_view_methods_that_imitate_the_mouse_are_refused(self):
        for method in ("scroll_view", "zoom_view", "toggle_browse"):
            self.assertInvalid("lom.call", {"path": "live_app view", "method": method}, "not allowed")

    def test_state(self):
        state = self.call("session.get")
        self.assertIs(state["arrangement_overridden"], False)
        self.assertEqual(state["view"], "session")
        self.fire()
        self.assertIs(self.call("session.get")["arrangement_overridden"], True)
        lit = {"path": "live_set", "prop": "back_to_arranger"}
        self.call("lom.set", dict(lit, value=True))  # does nothing, like in Live
        self.assertIs(self.call("session.get")["arrangement_overridden"], True)
        self.call("lom.set", dict(lit, value=False))
        self.assertIs(self.call("session.get")["arrangement_overridden"], False)

    def test_overview_has_the_key_only_when_overridden(self):
        self.assertNotIn("arrangement_overridden", self.call("session.overview"))
        self.fire()
        self.assertIs(self.call("session.overview")["arrangement_overridden"], True)

    def test_track(self):
        self.fire()
        self.assertIs(self.call("tracks.get", {"track": 0})["arrangement_overridden"], True)
        self.assertIs(self.call("tracks.get", {"track": 1})["arrangement_overridden"], False)
        for path in ("live_set return_tracks 0", "live_set master_track"):
            self.assertNotIn("arrangement_overridden", self.call("tracks.get", {"track": path}))

    def test_scene_overrides_every_track(self):
        self.call("scenes.fire", {"scene": 3})
        self.assertTrue(all(self.call("tracks.get", {"track": i})["arrangement_overridden"] for i in (0, 1)))

    def test_what_cannot_be_read_is_null(self):
        fake_live.APP.view.focused_document_view = "Detail"
        self.assertIsNone(self.call("session.get")["view"])
        del fake_live.APP.view
        self.assertIsNone(self.call("session.get")["view"])


class MixerTest(_BridgeTestBase):
    """Phase 3: sends, routing, meters, mixer snapshot (docs/design/phase-3.md 5)."""

    def test_track_sends(self):
        t = self.call("tracks.set", {"track": 0, "sends_db": {"A-Reverb": -12}})
        self.assertEqual(t["sends"][0]["text"], "-12.0 dB")
        self.assertEqual(self.call("tracks.set", {"track": 0, "sends": {"0": 0.5}})["sends"][0]["value"], 0.5)
        self.assertEqual(self.call("tracks.set", {"track": 0, "sends": {"A": 0.25}})["sends"][0]["value"], 0.25)
        self.assertEqual(self.call("tracks.set", {"track": 0, "sends": {"reverb": 0.3}})["sends"][0]["value"], 0.3)
        self.call("tracks.create", {"kind": "return", "name": "B-Delay"})
        t = self.call("tracks.set", {"track": 1, "sends_db": {"B": -6}, "sends": {"A-Reverb": 0.1}})
        self.assertEqual([s["name"] for s in t["sends"]], ["A-Reverb", "B-Delay"])
        self.assertEqual((t["sends"][0]["value"], t["sends"][1]["text"]), (0.1, "-6.0 dB"))
        self.assertInvalid("tracks.set", {"track": 0, "sends": {"C": 0.1}}, "out of range")
        self.assertInvalid("tracks.set", {"track": 0, "sends": {"Nope": 0.1}}, "no return track 'Nope'")
        self.assertInvalid("tracks.set", {"track": 0, "sends": {"-": 0.1}}, "ambiguous send")
        self.assertInvalid("tracks.set", {"track": 0, "mute": True, "sends": {"0": 2.0}}, "out of range")
        self.assertFalse(self.song.tracks[0].mute)  # sends are validated before anything is written

    def test_crossfade_assign(self):
        t = self.call("tracks.set", {"track": 0, "crossfade_assign": "B"})
        self.assertEqual((t["crossfade_assign"], self.song.tracks[0].mixer_device.crossfade_assign), ("B", 2))
        self.assertInvalid("tracks.set", {"track": 0, "crossfade_assign": "C"}, "crossfade_assign")
        self.assertInvalid("tracks.set", {"track": "live_set master_track", "crossfade_assign": "A"}, "master")

    def test_track_get_routing_summary(self):
        routing = self.call("tracks.get", {"track": 0})["routing"]
        self.assertEqual(routing, {"input": "All Ins", "input_channel": "All Channels", "output": "Master",
                                   "output_channel": "Track In", "monitor": "auto"})
        master = self.call("tracks.get", {"track": "live_set master_track"})["routing"]
        self.assertEqual((master["input"], master["output"], master["monitor"]), (None, "Master", None))

    def test_routing_get_and_set(self):
        r = self.call("tracks.routing", {"track": 0})
        self.assertEqual(r["input"]["type"], {"name": "All Ins", "id": 1})
        self.assertEqual(r["input"]["types"], ["All Ins", "Computer Keyboard", "No Input"])
        self.assertEqual(r["output"]["types"], ["Master", "Sends Only"])
        self.assertEqual((r["monitor"], r["monitors"]), ("auto", ["in", "auto", "off"]))
        master = self.call("tracks.routing", {"track": "live_set master_track"})
        self.assertNotIn("input", master)
        self.assertIsNone(master["monitor"])
        r = self.call("tracks.set_routing", {"track": 0, "output_type": "sends only", "input_type": "All Ins",
                                             "input_channel": "ch. 1", "monitor": "in"})
        self.assertEqual((r["output"]["type"]["name"], r["output"]["channel"]), ("Sends Only", None))
        self.assertEqual((r["input"]["channel"]["name"], r["monitor"]), ("Ch. 1", "in"))
        self.assertEqual(self.song.tracks[0].current_monitoring_state, 0)
        r = self.call("tracks.set_routing", {"track": 0, "input_type": "computer"})  # unique substring
        self.assertEqual(r["input"]["type"]["name"], "Computer Keyboard")
        self.assertInvalid("tracks.set_routing", {"track": 0, "input_type": "in"},
                           "ambiguous input type 'in': All Ins, No Input")
        self.assertInvalid("tracks.set_routing", {"track": 0, "output_type": "Bus"}, "available: Master, Sends Only")
        self.assertInvalid("tracks.set_routing", {"track": 0, "monitor": "maybe"}, "monitor")
        self.assertInvalid("tracks.set_routing", {"track": "live_set return_tracks 0", "monitor": "in"},
                           "no monitoring")
        self.assertEqual(self.song.tracks[0].input_routing_type.display_name, "Computer Keyboard")

    def test_meters(self):
        track = self.song.tracks[0]
        track.output_meter_left, track.output_meter_right, track.output_meter_level = 0.51234, 0.4, 0.51234
        self.song.tracks[1].has_audio_output = False
        self.song.tracks[1].output_meter_level = 0.9
        m = self.call("tracks.meters")
        self.assertEqual(m["tracks"][0], {"i": 0, "name": "1-MIDI", "l": 0.5123, "r": 0.4, "level": 0.5123})
        self.assertEqual(m["tracks"][1]["level"], 0.0)
        self.assertEqual(m["returns"], [{"i": 0, "name": "A-Reverb", "l": 0.0, "r": 0.0, "level": 0.0}])
        self.assertEqual(m["master"], {"l": 0.0, "r": 0.0, "level": 0.0})
        only = self.call("tracks.meters", {"tracks": [1, "live_set tracks 0"], "returns": False, "master": False})
        self.assertEqual([t["i"] for t in only["tracks"]], [1, 0])
        self.assertEqual(set(only), {"tracks"})
        self.assertFalse(self.bridge._dispatcher._meta["tracks.meters"]["undo_step"])

    def test_mixer_snapshot(self):
        self.call("devices.insert", {"track": 0, "name": "Auto Filter"})
        self.call("devices.set", {"device": "live_set tracks 0 devices 0", "on": False})
        self.song.tracks[1].mute = True
        for _ in range(6):
            self.call("tracks.create", {"kind": "midi"})
        snap = self.call("session.mixer")
        self.assertEqual(snap["return_names"], ["A-Reverb"])
        t0, t1 = snap["tracks"][:2]
        self.assertEqual(t0, {"i": 0, "name": "1-MIDI", "kind": "midi", "vol": "0.0 dB", "vol_raw": 0.85, "pan": "C",
                              "sends": ["-59.5 dB"], "out": "Master", "devices": [["Auto Filter", False]]})
        self.assertTrue(t1["mute"])
        self.assertNotIn("solo", t1)
        self.assertEqual(snap["returns"][0]["out"], "Master")
        self.assertEqual(set(snap["master"]), {"vol", "vol_raw", "pan", "devices"})
        self.assertEqual(len(snap["tracks"]), 8)
        self.assertLess(len(json.dumps(snap)), 3072)
        for name in ("session.mixer", "tracks.routing"):
            self.assertFalse(self.bridge._dispatcher._meta[name]["undo_step"])


class UndoModeTest(_BridgeTestBase):
    """docs/design/phase-1-undo.md section 5, tests (a)-(h)."""

    def setUp(self):
        super().setUp()
        self.dispatcher = self.bridge._dispatcher
        self.log = self.song.undo_log
        self.handled = []
        undo_handler = self.dispatcher.handler("session.transport")
        self.dispatcher._methods["session.transport"] = (
            lambda p: (self.log.append("transport:" + p["action"]), undo_handler(p))[1])

    def enqueue(self, *jobs):
        """Queue jobs from worker threads (as socket readers do) without draining."""
        threads = []
        for method, params in jobs:
            before = self.dispatcher._queue.qsize()
            t = threading.Thread(target=self._call, args=(method, params), daemon=True)
            t.start()
            while self.dispatcher._queue.qsize() == before:
                time.sleep(0.001)
            threads.append(t)
        return threads

    def _call(self, method, params):
        try:
            self.handled.append((method, self.dispatcher.call(method, params)))
        except Exception as e:  # noqa: BLE001
            self.handled.append((method, e))

    def finish(self, threads):
        while any(t.is_alive() for t in threads):
            self.dispatcher.drain()
            time.sleep(0.002)

    def test_a_write_job_ends_on_next_tick(self):
        threads = self.enqueue(("tracks.create", {"kind": "midi"}))
        self.dispatcher.drain()
        self.assertEqual(self.log, ["begin"])
        self.dispatcher.drain()
        self.assertEqual(self.log, ["begin", "end"])
        self.finish(threads)

    def test_b_reads_are_not_bracketed(self):
        self.finish(self.enqueue(("session.overview", {}), ("tracks.get", {"track": 0}), ("ping", {})))
        self.dispatcher.drain()
        self.assertEqual(self.log, [])

    def test_c_second_write_waits_for_next_tick(self):
        threads = self.enqueue(("tracks.create", {"kind": "midi"}), ("tracks.create", {"kind": "audio"}))
        self.dispatcher.drain()
        self.assertEqual(self.dispatcher._queue.qsize(), 1)
        self.dispatcher.drain()
        self.assertEqual(self.log, ["begin", "end", "begin"])
        self.finish(threads)

    def test_d_transport_undo_runs_after_end(self):
        threads = self.enqueue(("tracks.create", {"kind": "midi"}), ("session.transport", {"action": "undo"}))
        self.finish(threads)
        self.assertEqual(self.log, ["begin", "end", "transport:undo"])

    def test_e_failed_handler_still_closes_step(self):
        threads = self.enqueue(("tracks.set", {"track": 99, "mute": True}))
        self.finish(threads)
        self.dispatcher.drain()
        self.assertEqual(self.log, ["begin", "end"])
        self.assertIsInstance(self.handled[0][1], Exception)

    def test_f_close_flushes_pending_end(self):
        threads = self.enqueue(("tracks.create", {"kind": "midi"}))
        self.dispatcher.drain()
        for t in threads:
            t.join(1)
        self.dispatcher.close()
        self.assertEqual(self.log, ["begin", "end"])

    def test_g_mode_none_does_not_bracket(self):
        self.assertEqual(self.call("bridge.undo_mode"), {"mode": "deferred_end"})
        self.call("bridge.undo_mode", {"mode": "none"})
        self.finish(self.enqueue(("tracks.create", {"kind": "midi"})))
        self.dispatcher.drain()
        self.assertEqual(self.log, [])
        self.assertInvalid("bridge.undo_mode", {"mode": "sometimes"}, "mode")

    def test_h_lom_call_cannot_undo(self):
        self.assertInvalid("lom.call", {"path": "live_set", "method": "undo"}, "not allowed")
        self.assertInvalid("lom.call", {"path": "live_set", "method": "redo"}, "not allowed")


class BatchOverSocketTest(_BridgeTestBase):
    """One end-to-end call through the socket and main-thread queue."""

    def test_batch_over_socket(self):
        stop = threading.Event()

        def tick():
            while not stop.is_set():
                self.bridge.update_display()
                time.sleep(0.01)

        ticker = threading.Thread(target=tick, daemon=True)
        ticker.start()
        try:
            sock = socket.create_connection(("127.0.0.1", config.PORT), timeout=5)
            reader = sock.makefile("rb")
            for msg in ({"jsonrpc": "2.0", "id": 1, "method": "auth", "params": {"token": "tok"}},
                        {"jsonrpc": "2.0", "id": 2, "method": "batch", "params": {"ops": [
                            {"method": "tracks.create", "params": {"kind": "audio"}},
                            {"method": "tracks.get", "params": {"track": "$0.path"}}]}}):
                sock.sendall((json.dumps(msg) + "\n").encode())
                resp = json.loads(reader.readline())
            self.assertEqual(resp["result"]["results"][1]["result"]["kind"], "audio")
            sock.close()
        finally:
            stop.set()
            ticker.join(1)


if __name__ == "__main__":
    unittest.main()
