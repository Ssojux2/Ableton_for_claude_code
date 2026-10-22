import unittest

import fake_live  # noqa: F401  (installs stubs)
from fake_live import Application, Song

from ClaudeBridge import lom_path, serialize


class ParseTest(unittest.TestCase):
    def test_round_trip(self):
        for path in ("live_set", "live_set tracks 0 devices 1 parameters 3", "live_set view selected_track",
                     "live_set tracks 0 clip_slots 1 clip", "live_app view", "live_set tracks -1"):
            self.assertEqual(lom_path.format(lom_path.parse(path)), path)

    def test_rejects_bad_tokens(self):
        for path in ("", "song tracks 0", "live_set _private", "live_set tracks a b c Tracks",
                     "live_set add_tempo_listener", "live_set tempo_has_listener", "live_set 0",
                     "live_set tracks 0 1", " ".join(["live_set"] + ["view"] * 16)):
            with self.assertRaises(lom_path.PathError, msg=path):
                lom_path.parse(path)


class ResolveTest(unittest.TestCase):
    def setUp(self):
        self.song = Song()
        self.app = Application()

    def resolve(self, path):
        return lom_path.resolve(self.song, self.app, path)

    def test_resolves_objects(self):
        self.assertIs(self.resolve("live_set tracks 1"), self.song.tracks[1])
        self.assertIs(self.resolve("live_set tracks -1"), self.song.tracks[-1])
        self.assertIs(self.resolve("live_set master_track mixer_device volume"),
                      self.song.master_track.mixer_device.volume)
        self.assertEqual(self.resolve("live_set tempo"), 120.0)
        self.assertIsNone(self.resolve("live_set tracks 0 clip_slots 1 clip"))

    def test_error_messages(self):
        cases = {
            "live_set tracks 0 foo": "no attribute 'foo' on Track",
            "live_set tracks 9": "index 9 out of range (tracks has 2)",
            "live_set tempo 0": "'tempo' is not indexable",
            "live_set tracks 0 clip_slots 1 clip name": "'clip' is empty at live_set tracks 0 clip_slots 1",
            "live_set create_midi_track": "is a method",
        }
        for path, message in cases.items():
            with self.assertRaises(lom_path.PathError) as ctx:
                self.resolve(path)
            self.assertIn(message, str(ctx.exception), path)


class PathOfTest(unittest.TestCase):
    def setUp(self):
        self.song = Song()
        track = self.song.tracks[1]
        track.clip_slots[2].create_clip(8.0)
        track.create_midi_clip(4.0, 4.0)
        track.insert_device("Utility", 0)

    def test_round_trip(self):
        app = Application()
        for path in ("live_set", "live_set tracks 1", "live_set return_tracks 0", "live_set master_track",
                     "live_set scenes 3", "live_set tracks 1 clip_slots 2", "live_set tracks 1 clip_slots 2 clip",
                     "live_set tracks 1 arrangement_clips 0", "live_set tracks 1 devices 0",
                     "live_set tracks 1 devices 0 parameters 0", "live_set tracks 0 mixer_device volume",
                     "live_set view"):
            obj = lom_path.resolve(self.song, app, path)
            self.assertEqual(lom_path.path_of(obj, self.song), path)

    def test_clip_with_track_parent(self):
        clip = self.song.tracks[1].clip_slots[2].clip
        clip.canonical_parent = self.song.tracks[1]
        self.assertEqual(lom_path.path_of(clip, self.song), "live_set tracks 1 clip_slots 2 clip")

    def test_ref(self):
        ref = lom_path.ref(self.song.tracks[0], self.song)
        self.assertEqual(ref, {"path": "live_set tracks 0", "type": "Track", "name": "1-MIDI"})


class SerializeTest(unittest.TestCase):
    def test_values(self):
        song = Song()
        self.assertEqual(serialize.to_json(1.23456789, song), 1.234568)
        self.assertEqual(serialize.to_json(song.tracks[0], song)["path"], "live_set tracks 0")
        big = serialize.to_json(list(range(600)), song)
        self.assertTrue(big["truncated"])
        self.assertEqual(len(big["items"]), 512)

    def test_enum(self):
        class Enum(int):
            name = "loop"
        self.assertEqual(serialize.to_json(Enum(2), Song()), "loop")

    def test_note_omits_defaults(self):
        clip = Song().tracks[0].clip_slots[0].create_clip(4.0)
        clip.add_new_notes([fake_live.MidiNoteSpecification(60, 0.0, 1.0, 100, probability=0.5)])
        note = serialize.to_json(clip.get_all_notes_extended()[0], Song())
        self.assertEqual(note, {"id": 1, "pitch": 60, "start": 0.0, "duration": 1.0, "velocity": 100.0,
                                "probability": 0.5})


if __name__ == "__main__":
    unittest.main()
