"""Write handlers validate the whole request before writing; bad numbers, denied names, group copies."""

import unittest

import fake_live
from fake_live import APP, Clip, Track
from test_handlers_offline import _BridgeTestBase

NAN, INF = float("nan"), float("inf")
MASTER = "live_set master_track"
RETURN = "live_set return_tracks 0"


class _SnapshotBase(_BridgeTestBase):
    def snapshot(self):
        """Everything the handlers under test can change, read back through the handlers."""
        tracks = [self.call("tracks.get", {"track": t})
                  for t in list(range(len(self.song.tracks))) + [RETURN, MASTER]]
        slots = [[id(slot.clip) for slot in t.clip_slots] for t in self.song.tracks]
        scenes = [(s.name, s.color_index, s.tempo, s.tempo_enabled) for s in self.song.scenes]
        clips = [self.call("clips.get", {"clip": c["path"]})
                 for t in tracks for c in t.get("clips", []) + t.get("arrangement_clips", [])]
        return tracks, slots, scenes, clips, self.call("session.get"), len(self.song.return_tracks)

    def assertRejectedUnchanged(self, method, params, fragment=""):
        before = self.snapshot()
        self.assertInvalid(method, params, fragment)
        self.assertEqual(self.snapshot(), before, "%s %r changed the set" % (method, params))


class ValidateBeforeWriteTest(_SnapshotBase):
    def test_tracks_set(self):
        for params, fragment in (
            ({"track": RETURN, "name": "X", "mute": True, "arm": True}, "cannot be armed"),
            ({"track": MASTER, "name": "X", "mute": True}, "no mute"),
            ({"track": 0, "name": "Y", "volume": 0.1, "send_index": 9, "send_value": 0.5}, "send_index"),
            ({"track": 0, "name": "Y", "send_index": 0}, "send_value"),
            ({"track": 0, "name": "Y", "color_index": 99}, "color_index"),
            ({"track": 0, "name": "Y", "mute": True, "solo": "yes"}, "solo"),
            ({"track": 0, "arm": True, "volume": 2.0}, "volume"),
            ({"track": 0, "arm": True, "volume_db": "loud"}, "volume_db"),
            ({"track": 0, "volume_db": -6, "pan": 3}, "pan"),
        ):
            with self.subTest(params=params):
                self.assertRejectedUnchanged("tracks.set", params, fragment)

    def test_tracks_set_applies_everything(self):
        t = self.call("tracks.set", {"track": 0, "name": "Y", "color_index": 3, "mute": True, "solo": True,
                                     "arm": True, "volume": 0.5, "pan": 0.5, "send_index": 0, "send_value": 0.25})
        self.assertEqual((t["name"], t["color_index"], t["mute"], t["solo"], t["arm"]), ("Y", 3, True, True, True))
        self.assertEqual((t["volume"]["value"], t["pan"]["value"], t["sends"][0]["value"]), (0.5, 0.5, 0.25))

    def test_tracks_create(self):
        for kind in ("midi", "audio", "return"):
            for extra in ({"color_index": 99}, {"name": 5}):
                with self.subTest(kind=kind, extra=extra):
                    self.assertRejectedUnchanged("tracks.create", dict(extra, kind=kind), next(iter(extra)))

    def test_clips_set(self):
        self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 8, "name": "Old"})
        path = "live_set tracks 0 clip_slots 0 clip"
        for extra, fragment in (
            ({"looping": False, "loop_start": 3, "loop_end": 1}, "loop_end"),
            ({"loop_end": 4, "start_marker": 9}, "end_marker"),
            ({"looping": "no"}, "looping"),
            ({"color_index": 70}, "color_index"),
            ({"loop_start": 2, "muted": 1}, "muted"),
        ):
            with self.subTest(extra=extra):
                self.assertRejectedUnchanged("clips.set", dict(extra, clip=path, name="New"), fragment)

    def test_clips_set_checks_the_bounds_the_new_looping_state_exposes(self):
        # Models an unlooped clip whose loop_start/loop_end are the clip's start/end [unverified in Live].
        class UnloopedAliasClip(Clip):
            def _pair(self):
                return self._loop if self.looping else self._markers

            loop_start = property(lambda self: self._pair()[0], lambda self, v: self._set_pair(self._pair(), 0, v))
            loop_end = property(lambda self: self._pair()[1], lambda self, v: self._set_pair(self._pair(), 1, v))

        UnloopedAliasClip.__name__ = "Clip"
        slot = self.song.tracks[0].clip_slots[0]
        path = "live_set tracks 0 clip_slots 0 clip"

        def fresh(loop, markers):
            slot.clip = UnloopedAliasClip(slot, 16.0)
            slot.clip.looping, slot.clip._loop, slot.clip._markers = False, loop, markers

        fresh([0.0, 4.0], [8.0, 16.0])  # valid only against the loop, not against the clip start
        out = self.call("clips.set", {"clip": path, "looping": True, "loop_end": 6.0})
        self.assertEqual((out["looping"], out["loop"]), (True, [0.0, 6.0]))
        fresh([8.0, 12.0], [0.0, 16.0])  # invalid only against the loop
        self.assertRejectedUnchanged("clips.set", {"clip": path, "name": "N", "looping": True, "loop_end": 6.0},
                                     "loop_end")

    def test_clips_create_session(self):
        self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 8, "name": "Old"})
        for slot in (0, 1):
            self.assertRejectedUnchanged("clips.create_session", {"track": 0, "slot": slot, "length_beats": 4,
                                                                  "name": 5, "replace": True}, "name")

    def test_clips_create_arrangement(self):
        self.assertRejectedUnchanged("clips.create_arrangement", {"track": 0, "start_beats": 0, "length_beats": 4,
                                                                  "name": 5}, "name")

    def test_session_set(self):
        for extra, fragment in (
            ({"signature_denominator": 3}, "signature_denominator"),
            ({"signature_numerator": 0}, "signature_numerator"),
            ({"metronome": True, "loop_length": 0}, "loop_length"),
            ({"loop_start": 4, "record_mode": "on"}, "record_mode"),
            ({"root_note": 3, "scale_name": 4}, "scale_name"),
            ({"position": -1}, "position"),
            ({"selected_track": 1, "selected_scene": 99}, "scene index"),
        ):
            with self.subTest(extra=extra):
                self.assertRejectedUnchanged("session.set", dict(extra, tempo=90), fragment)

    def test_scenes(self):
        self.assertRejectedUnchanged("scenes.set", {"scene": 0, "name": "Z", "tempo": 5}, "tempo")
        self.assertRejectedUnchanged("scenes.set", {"scene": 0, "name": "Z", "color_index": 1, "tempo": 90,
                                                    "tempo_enabled": 1}, "tempo_enabled")
        self.assertRejectedUnchanged("scenes.create", {"name": 5}, "name")


class NonFiniteTest(_SnapshotBase):
    def test_checked_params(self):
        for value in (NAN, INF, -INF):
            with self.subTest(value=value):
                self.assertRejectedUnchanged("session.set", {"tempo": value}, "finite")
                self.assertRejectedUnchanged("session.set", {"position": value}, "finite")
                self.assertRejectedUnchanged("tracks.set", {"track": 0, "volume_db": value}, "finite")

    def test_device_and_lom_values(self):
        self.call("devices.insert", {"track": 0, "name": "Auto Filter"})
        device = "live_set tracks 0 devices 0"
        self.assertInvalid("devices.set", {"device": device, "params": {"Frequency": NAN}}, "out of range")
        self.assertInvalid("devices.set", {"device": device, "params": {"Frequency": {"norm": NAN}}}, "finite")
        self.assertEqual(self.song.tracks[0].devices[0].parameters[1].value, 0.5)
        self.assertRejectedUnchanged("lom.set", {"path": "live_set", "prop": "tempo", "value": NAN}, "finite")


class NotesModifyTest(_BridgeTestBase):
    def setUp(self):
        super().setUp()
        self.clip = self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 4})["path"]
        self.call("notes.add", {"clip": self.clip, "notes": [{"pitch": 60, "start": 1, "duration": 1},
                                                             {"pitch": 64, "start": 2, "duration": 1}]})

    def notes(self):
        return self.call("notes.get", {"clip": self.clip})["notes"]

    def test_repeated_id_merges(self):
        out = self.call("notes.modify", {"clip": self.clip, "notes": [
            {"id": 1, "pitch": 72, "start": 0.5}, {"id": 1, "velocity": 50, "start": 0.75}]})
        self.assertEqual(out["modified"], 1)
        self.assertEqual(self.notes()[0], {"id": 1, "pitch": 72, "start": 0.75, "duration": 1.0, "velocity": 50.0})

    def test_out_of_range_changes_nothing(self):
        before = self.notes()
        for key, value in (("pitch", 128), ("start", -1), ("duration", 0), ("velocity", 0), ("velocity", 128),
                           ("probability", 1.5), ("velocity_deviation", 200), ("release_velocity", -1),
                           ("start", NAN)):
            with self.subTest(key=key, value=value):
                self.assertInvalid("notes.modify", {"clip": self.clip, "notes": [
                    {"id": 1, "pitch": 72}, {"id": 2, key: value}]}, key)
                self.assertEqual(self.notes(), before)


class LomAccessTest(_BridgeTestBase):
    def test_default_props_skip_the_ones_that_raise(self):
        for path, skipped in ((MASTER, fake_live.MASTER_UNSUPPORTED), (RETURN, fake_live.RETURN_UNSUPPORTED)):
            with self.subTest(path=path):
                props = self.call("lom.get", {"path": path})["props"]
                self.assertIn("name", props)
                self.assertFalse(set(skipped) & set(props))
                with self.assertRaises(RuntimeError):  # the dispatcher turns this into LIVE_ERROR
                    self.call("lom.get", {"path": path, "props": ["arm"]})
        self.assertIn("mute", self.call("lom.get", {"path": RETURN})["props"])
        self.assertIn("arm", self.call("lom.get", {"path": "live_set tracks 0"})["props"])

    def test_control_surfaces_are_denied(self):
        surface = APP.control_surfaces[0]
        for method, params in (
            ("lom.get", {"path": "live_app control_surfaces"}),
            ("lom.get", {"path": "live_app control_surfaces 0"}),
            ("lom.get", {"path": "live_app", "props": ["control_surfaces"]}),
            ("lom.set", {"path": "live_app", "prop": "control_surfaces", "value": 1}),
            ("lom.set", {"path": "live_app control_surfaces 0", "prop": "tick_count", "value": 5}),
            ("lom.call", {"path": "live_app control_surfaces 0", "method": "disconnect"}),
            ("lom.children", {"path": "live_app", "prop": "control_surfaces"}),
            ("lom.describe", {"path": "live_app control_surfaces 0"}),
        ):
            with self.subTest(method=method, params=params):
                self.assertInvalid(method, params, "control_surfaces")
        self.assertEqual(surface.tick_count, 0)
        described = self.call("lom.describe", {"path": "live_app"})
        self.assertNotIn("control_surfaces", [p["name"] for p in described["props"]])
        self.assertNotIn("control_surfaces", described["children"])
        self.assertNotIn("control_surfaces", self.call("lom.children", {"path": "live_app"})["children"])
        self.assertNotIn("control_surfaces", self.call("lom.get", {"path": "live_app"})["props"])


class DuplicateGroupTest(_BridgeTestBase):
    def test_group_copy_is_found_after_its_children(self):
        group = Track(self.song, "Drums", False, len(self.song.scenes))
        group.is_foldable = True
        children = [Track(self.song, name, True, len(self.song.scenes)) for name in ("Kick", "Snare")]
        for child in children:
            child.is_grouped, child.group_track = True, group
        self.song.tracks[1:1] = [group] + children  # 1-MIDI, Drums, Kick, Snare, 2-MIDI
        out = self.call("tracks.duplicate", {"track": 1})
        self.assertEqual((out["path"], out["name"], out["kind"]), ("live_set tracks 4", "Drums", "group"))
        self.assertEqual([t.name for t in self.song.tracks],
                         ["1-MIDI", "Drums", "Kick", "Snare", "Drums", "Kick", "Snare", "2-MIDI"])
        self.assertEqual(self.call("tracks.duplicate", {"track": 2})["path"], "live_set tracks 3")

    def test_nothing_added_is_an_error(self):
        self.song.duplicate_track = lambda index: None
        self.assertInvalid("tracks.duplicate", {"track": 0}, "did not add")


if __name__ == "__main__":
    unittest.main()
