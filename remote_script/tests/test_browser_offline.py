"""browser.list / find / load against the fake browser tree (docs/design/phase-3.md 4, 9.1)."""

import unittest

import fake_live
from test_handlers_offline import _BridgeTestBase

UTILITY = {"uri": "query:AudioFx#Utility", "root": "audio_effects", "name_path": ["Utility"]}


class BrowserTest(_BridgeTestBase):
    def setUp(self):
        super().setUp()
        self.browser = fake_live.install_browser(self.song)

    def load(self, item, track=1, **extra):
        return self.call("browser.load", dict(item, track=track, **extra))

    # ---- list -----------------------------------------------------------------------------

    def test_list_depth_and_pending(self):
        one = self.call("browser.list", {"root": "audio_effects"})
        self.assertEqual([i["name"] for i in one["items"]], ["Utility", "Reverb"])
        self.assertEqual(one["items"][0], {"name": "Utility", "uri": "query:AudioFx#Utility", "root": "audio_effects",
                                           "path": ["Utility"], "kind": "device", "loadable": True,
                                           "folder": False, "device": True})
        self.assertEqual(one["pending"], [["Utility"], ["Reverb"]])
        self.assertEqual((one["visited"], one["truncated"], one["name_path"]), (2, False, []))
        two = self.call("browser.list", {"root": "audio_effects", "depth": 2})
        hall = [i for i in two["items"] if i["name"] == "Hall.adv"][0]
        self.assertEqual((hall["path"], hall["kind"]), (["Reverb", "Hall.adv"], "preset"))
        self.assertEqual(two["pending"], [])
        self.assertIsInstance(two["ms"], float)

    def test_list_max_items_and_name_path(self):
        capped = self.call("browser.list", {"root": "audio_effects", "depth": 3, "max_items": 1})
        self.assertTrue(capped["truncated"])
        self.assertEqual(len(capped["items"]), 2)  # the requested node is always expanded in full
        self.assertEqual(capped["pending"], [["Utility"], ["Reverb"]])
        kits = self.call("browser.list", {"root": "drums", "name_path": ["drum rack"]})
        self.assertEqual([(i["name"], i["kind"], i["path"]) for i in kits["items"]],
                         [("Kit-Core 808.adg", "rack", ["Drum Rack", "Kit-Core 808.adg"])])
        self.assertEqual(self.call("browser.list", {"root": "sounds"})["items"], [])
        self.assertInvalid("browser.list", {"root": "drums", "name_path": ["Nope"]}, "no browser item 'Nope'")
        self.assertInvalid("browser.list", {"root": "everything"}, "root must be one of")
        self.assertInvalid("browser.list", {"root": "drums", "depth": 7}, "out of range")

    def test_list_loadable_only(self):
        self.browser.audio_effects._children.append(fake_live._folder("Presets"))
        all_items = self.call("browser.list", {"root": "audio_effects", "loadable_only": False})
        self.assertIn("Presets", [i["name"] for i in all_items["items"]])
        self.assertEqual(all_items["items"][-1]["kind"], "folder")
        self.assertNotIn("Presets", [i["name"] for i in self.call("browser.list", {"root": "audio_effects"})["items"]])

    # ---- find -----------------------------------------------------------------------------

    def test_find_tokens_and_limit(self):
        found = self.call("browser.find", {"name": "util"})
        self.assertEqual([(i["name"], i["uri"]) for i in found["items"]], [("Utility", "query:AudioFx#Utility")])
        self.assertTrue(found["exhausted"])
        kit = self.call("browser.find", {"name": "808 kit", "roots": ["drums"]})
        self.assertEqual([i["path"] for i in kit["items"]], [["Drum Rack", "Kit-Core 808.adg"]])
        many = self.call("browser.find", {"name": "r", "limit": 1})
        self.assertEqual(len(many["items"]), 1)
        self.assertFalse(many["exhausted"])
        none = self.call("browser.find", {"name": "zzz"})
        self.assertEqual((none["items"], none["exhausted"]), ([], True))
        self.assertGreater(none["visited"], 5)
        capped = self.call("browser.find", {"name": "zzz", "max_visits": 2})
        self.assertEqual((capped["visited"], capped["exhausted"]), (2, False))
        exact = self.call("browser.find", {"name": "Reverb", "roots": ["audio_effects"]})
        self.assertEqual(exact["items"][0]["name"], "Reverb")
        self.assertInvalid("browser.find", {"name": "--"}, "letters or digits")
        self.assertInvalid("browser.find", {"name": "x", "roots": ["nowhere"]}, "roots")

    # ---- load -----------------------------------------------------------------------------

    def test_load_by_name_path_restores_selection(self):
        result = self.load(UTILITY)
        self.assertEqual(result["loaded"]["class_name"], "Utility")
        self.assertEqual(result["loaded"]["path"], "live_set tracks 1 devices 0")
        self.assertEqual((result["replaced"], result["pending"], result["devices_before"], result["devices_after"],
                          result["selected_restored"], result["found_by"]), (False, False, 0, 1, True, "path"))
        self.assertEqual(self.browser.loads, [("Utility", "2-MIDI")])
        self.assertIs(self.song.view.selected_track, self.song.tracks[0])

    def test_load_falls_back_to_uri_search(self):
        result = self.load(dict(UTILITY, name_path=["Moved", "Utility"]))
        self.assertEqual((result["found_by"], result["loaded"]["name"]), ("search", "Utility"))
        hall = {"uri": "query:AudioFx#Reverb:FileId_1", "root": "audio_effects", "name_path": ["Reverb", "Hall.adv"]}
        self.assertEqual(self.load(hall)["loaded"]["name"], "Hall")
        self.assertInvalid("browser.load", dict(UTILITY, uri="query:AudioFx#Gone", track=1), "browser item not found")
        self.assertInvalid("browser.load", dict(UTILITY, root="bogus", track=1), "root must be one of")

    def test_load_failure_still_restores_selection(self):
        self.browser.fail_next = True
        with self.assertRaises(RuntimeError):
            self.load(UTILITY)
        self.assertIs(self.song.view.selected_track, self.song.tracks[0])
        self.assertEqual(self.browser.loads, [("Utility", "2-MIDI")])

    def test_loaded_replaced_pending(self):
        electric = {"uri": "query:Synths#Electric", "root": "instruments", "name_path": ["Electric"]}
        operator = {"uri": "query:Synths#Operator", "root": "instruments", "name_path": ["Operator"]}
        # Append behaviour: a second instrument is added.
        self.load(operator)
        appended = self.load(electric)
        self.assertEqual((appended["replaced"], appended["devices_after"]), (False, 2))
        # Replace behaviour: the track's instrument is swapped in place.
        fake_live.install_browser(self.song, replace_instrument=True)
        self.load(operator, track=0)
        swapped = self.load(electric, track=0)
        self.assertEqual((swapped["replaced"], swapped["devices_before"], swapped["devices_after"]), (True, 1, 1))
        self.assertEqual((swapped["loaded"]["class_name"], swapped["loaded"]["index"]), ("Electric", 0))
        # Live did not add anything (yet).
        fake_live.APP.browser.ignore_loads = True
        pending = self.load(UTILITY, track=0)
        self.assertEqual((pending["loaded"], pending["pending"], pending["replaced"]), (None, True, False))

    def test_device_index_moves_loaded_device(self):
        self.load(UTILITY)
        reverb = {"uri": "query:AudioFx#Reverb", "root": "audio_effects", "name_path": ["Reverb"]}
        result = self.load(reverb, device_index=0)
        self.assertEqual(self.song.move_log, [("Reverb", 0)])
        self.assertEqual([d.name for d in self.song.tracks[1].devices], ["Reverb", "Utility"])
        self.assertEqual((result["loaded"]["index"], result["loaded"]["path"]), (0, "live_set tracks 1 devices 0"))
        self.load(UTILITY, device_index=5)  # past the end: stays where Live put it
        self.assertEqual(len(self.song.move_log), 1)
        self.assertInvalid("browser.load", dict(UTILITY, track=1, device_index=-1), "device_index")

    def test_load_drum_kit_and_batch(self):
        kit = {"uri": "query:Drums#FileId_808", "root": "drums", "name_path": ["Drum Rack", "Kit-Core 808.adg"]}
        result = self.call("batch", {"ops": [
            {"method": "tracks.create", "params": {"kind": "midi", "name": "Drums"}},
            {"method": "browser.load", "params": dict(kit, track="$0.path")},
            {"method": "devices.get", "params": {"device": "$1.loaded.path", "pads": True}},
        ]})
        self.assertEqual(result["completed"], 3)
        self.assertEqual(result["results"][1]["result"]["loaded"]["class_name"], "DrumGroupDevice")
        self.assertEqual(result["results"][2]["result"]["pads"][0]["name"], "Kick 808")
        self.assertIs(self.song.view.selected_track, self.song.tracks[0])

    def test_registration_flags(self):
        d = self.bridge._dispatcher
        for name in ("browser.list", "browser.find"):
            self.assertFalse(d.is_batchable(name))
            self.assertFalse(d._meta[name]["undo_step"])
            self.assertEqual(d.timeout_for(name), 20.0)
        self.assertTrue(d.is_batchable("browser.load"))
        self.assertTrue(d._meta["browser.load"]["undo_step"])
        self.assertEqual(d.timeout_for("browser.load"), 20.0)


if __name__ == "__main__":
    unittest.main()
