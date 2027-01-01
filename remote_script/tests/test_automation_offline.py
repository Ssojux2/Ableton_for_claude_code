"""automation.get / set / clear on clip envelopes (docs/design/phase-3.md 6, 9.1)."""

import unittest

import fake_live  # noqa: F401  (installs stubs)
from test_handlers_offline import _BridgeTestBase

from ClaudeBridge import dispatcher as dispatcher_module


class AutomationTest(_BridgeTestBase):
    def setUp(self):
        super().setUp()
        self.device = self.call("devices.insert", {"track": 0, "name": "Auto Filter"})["path"]
        self.clip = self.call("clips.create_session", {"track": 0, "slot": 0, "length_beats": 8})["path"]
        self.live_clip = self.song.tracks[0].clip_slots[0].clip
        self.freq = self.song.tracks[0].devices[0].parameters[1]

    def env(self):
        return self.live_clip.automation_envelope(self.freq)

    def set_freq(self, points, **extra):
        return self.call("automation.set", dict({"clip": self.clip, "device": self.device, "param": "Frequency",
                                                 "points": points}, **extra))

    def test_steps(self):
        result = self.set_freq([{"time": 2, "norm": 0.8}, {"time": 0, "norm": 0.2}])  # sorted by time
        self.assertEqual((result["mode"], result["steps_written"]), ("steps", 2))
        self.assertEqual(result["param"], "live_set tracks 0 devices 0 parameters 1")
        self.assertEqual(self.env().steps, [(0.0, 2.0, 0.2), (2.0, 6.0, 0.8)])
        self.assertEqual(result["points"], [[0.0, 0.2, "216 Hz"], [2.0, 0.8, "804 Hz"]])
        got = self.call("automation.get", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                           "times": [1.0, 3.0]})
        self.assertEqual((got["exists"], got["range"]), (True, [0.0, 1.0]))
        self.assertEqual([p[1] for p in got["points"]], [0.2, 0.8])

    def test_linear_interpolates(self):
        result = self.set_freq([{"time": 0, "norm": 0.2}, {"time": 2, "norm": 0.8}], mode="linear")
        self.assertEqual(result["steps_written"], 9)  # 2 beats / 0.25 + the last point
        steps = self.env().steps
        self.assertEqual(steps[0], (0.0, 0.25, 0.2))
        self.assertEqual(steps[-1], (2.0, 6.0, 0.8))
        middle = self.call("automation.get", {"clip": self.clip, "param": "live_set tracks 0 devices 0 parameters 1",
                                              "times": [1.0]})
        self.assertAlmostEqual(middle["points"][0][1], 0.5, places=6)
        quantized = self.call("automation.set", {"clip": self.clip, "device": self.device, "param": "Filter Type",
                                                 "points": [{"time": 0, "item": 0}, {"time": 1, "item": "Bandpass"}],
                                                 "mode": "linear"})
        self.assertEqual(quantized["steps_written"], 5)
        filter_type = self.song.tracks[0].devices[0].parameters[2]
        values = [s[2] for s in self.live_clip.automation_envelope(filter_type).steps]
        self.assertTrue(all(v == int(v) for v in values), values)

    def test_validation_writes_nothing(self):
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 1, "norm": 0.1}, {"time": 1, "norm": 0.2}]},
                           "duplicate time")
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 0, "norm": 0.1, "value": 0.3}]}, "exactly one")
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 0, "value": 3.0}]}, "out of range")
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 8, "value": 0.3}]}, "end")
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 0, "value": 0.1}, {"time": 600, "value": 0.2}],
                                              "mode": "linear", "end": 1000}, "within the clip length")
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": []}, "points")
        self.assertInvalid("automation.set", {"clip": self.clip, "param": "live_set tracks 0", "points": [
            {"time": 0, "value": 0.1}]}, "expected a DeviceParameter")
        self.assertIsNone(self.env())

    def test_align_start_sets_param(self):
        start = self.freq.value
        result = self.set_freq([{"time": 0, "norm": 0.2}, {"time": 4, "norm": 0.6}])
        self.assertTrue(result["aligned_start"])
        self.assertAlmostEqual(self.freq.value, 0.2)
        self.assertAlmostEqual(result["points"][0][1], 0.2)  # t=0 reads the first point, not the old value
        self.call("automation.clear", {"clip": self.clip, "all": True})
        self.freq.value = start
        result = self.set_freq([{"time": 0, "norm": 0.2}, {"time": 4, "norm": 0.6}], align_start=False)
        self.assertFalse(result["aligned_start"])
        self.assertAlmostEqual(self.freq.value, start)
        self.assertAlmostEqual(result["points"][0][1], start)
        self.call("automation.clear", {"clip": self.clip, "all": True})
        result = self.set_freq([{"time": 1, "norm": 0.2}, {"time": 4, "norm": 0.6}])
        self.assertFalse(result["aligned_start"])
        self.assertAlmostEqual(self.freq.value, start)

    def test_last_point_at_end_is_moved(self):
        result = self.set_freq([{"time": 0, "norm": 0.2}, {"time": 8, "norm": 0.9}], mode="linear")
        self.assertTrue(any("moved" in w for w in result["warnings"]))
        self.assertEqual(self.env().steps[-1], (7.75, 0.25, 0.9))
        self.assertEqual(result["points"][-1][0], 7.75)
        self.assertInvalid("automation.set", {"clip": self.clip, "device": self.device, "param": "Frequency",
                                              "points": [{"time": 7.9, "norm": 0.1}, {"time": 8, "norm": 0.2}]},
                           "put it before end")

    def test_replace_false_does_not_align(self):
        self.set_freq([{"time": 0, "norm": 0.2}, {"time": 4, "norm": 0.6}])
        result = self.set_freq([{"time": 0, "norm": 0.7}, {"time": 2, "norm": 0.5}], replace=False)
        self.assertFalse(result["aligned_start"])
        self.assertEqual(result["warnings"], [])

    def test_linear_cap_checked_before_expanding(self):
        # A huge span must be refused before any steps are built (it would stall Live's main thread).
        import sys
        import time
        automation = sys.modules["ClaudeBridge.handlers.automation"]
        started = time.monotonic()
        with self.assertRaises(sys.modules["ClaudeBridge.dispatcher"].RpcError) as ctx:
            automation._steps([(0.0, 0.1), (1e12, 0.2)], 1e12 + 1, "linear", False)
        self.assertIn("too many steps", ctx.exception.message)
        self.assertLess(time.monotonic() - started, 0.5)

    def test_replace_clears_first(self):
        self.set_freq([{"time": 0, "value": 0.1}])
        self.assertEqual(self.live_clip.envelope_log, [])
        self.set_freq([{"time": 0, "value": 0.3}])
        self.assertEqual(self.live_clip.envelope_log, ["clear"])
        self.assertEqual(self.env().steps, [(0.0, 8.0, 0.3)])
        self.set_freq([{"time": 4, "value": 0.9}], replace=False)
        self.assertEqual(self.live_clip.envelope_log, ["clear"])
        self.assertEqual(len(self.env().steps), 2)

    def test_get_default_samples_and_missing(self):
        missing = self.call("automation.get", {"clip": self.clip, "device": self.device, "param": "Frequency"})
        self.assertEqual(missing, {"param": "live_set tracks 0 devices 0 parameters 1", "exists": False})
        self.set_freq([{"time": 0, "text": "510 Hz"}])
        got = self.call("automation.get", {"clip": self.clip, "device": self.device, "param": 1})
        self.assertEqual(len(got["points"]), 33)
        self.assertEqual((got["points"][0][0], got["points"][-1][0]), (0.0, 8.0))
        self.assertEqual(got["points"][0][2], "510 Hz")
        self.assertEqual(len(self.call("automation.get", {"clip": self.clip, "device": self.device, "param": 1,
                                                          "step": 1.0})["points"]), 9)
        self.assertInvalid("automation.get", {"clip": self.clip, "device": self.device, "param": 1, "step": 0.01},
                           "max 256")

    def test_mixer_volume_path_and_foreign_param(self):
        result = self.call("automation.set", {"clip": self.clip, "param": "live_set tracks 0 mixer_device volume",
                                              "points": [{"time": 0, "db": -6}, {"time": 4, "db": 0}]})
        self.assertEqual([p[2] for p in result["points"]], ["-6.0 dB", "0.0 dB"])
        with self.assertRaises(dispatcher_module.RpcError) as ctx:
            self.call("automation.set", {"clip": self.clip, "param": "live_set tracks 1 mixer_device volume",
                                         "points": [{"time": 0, "value": 0.5}]})
        self.assertEqual(ctx.exception.code, -32003)
        self.assertIn("(the parameter must belong to the clip's track)", ctx.exception.message)

    def test_clear(self):
        self.set_freq([{"time": 0, "value": 0.1}])
        self.assertInvalid("automation.clear", {"clip": self.clip}, "all=true")
        cleared = self.call("automation.clear", {"clip": self.clip, "device": self.device, "param": "Frequency"})
        self.assertEqual((cleared["cleared"], cleared["exists_after"]), ("param", False))
        self.set_freq([{"time": 0, "value": 0.1}])
        self.assertEqual(self.call("automation.clear", {"clip": self.clip, "all": True}),
                         {"cleared": "all", "exists_after": False})
        self.assertEqual(self.live_clip.envelopes, {})

    def test_arrangement_clip(self):
        arr = self.call("clips.create_arrangement", {"track": 0, "start_beats": 16, "length_beats": 4})["path"]
        op = {"clip": arr, "device": self.device, "param": "Frequency", "points": [{"time": 0, "norm": 1.0}]}
        before = self.freq.value
        self.assertNotEqual(before, 1.0)
        refused = "Arrangement clips cannot take envelopes (Live refuses)."
        self.assertInvalid("automation.set", op, refused)
        result = self.call("batch", {"ops": [{"method": "automation.set", "params": op}]})["results"][0]
        self.assertEqual(result["error"]["code"], -32602)
        self.assertIn(refused, result["error"]["message"])
        self.assertEqual(self.freq.value, before)  # align_start must not have written the first point
        self.assertEqual(self.song.tracks[0].arrangement_clips[0].envelopes, {})

    def test_registration_flags(self):
        d = self.bridge._dispatcher
        self.assertFalse(d._meta["automation.get"]["undo_step"])
        self.assertTrue(d._meta["automation.set"]["undo_step"])
        self.assertTrue(d.is_batchable("automation.clear"))


if __name__ == "__main__":
    unittest.main()
