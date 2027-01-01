"""devices.* handlers and the common.py parameter helpers (docs/design/phase-3.md 2, 3, 9.1)."""

import os
import tempfile
import unittest

import fake_live  # noqa: F401  (installs stubs)
from test_handlers_offline import _BridgeTestBase

from ClaudeBridge import dispatcher as dispatcher_module
from ClaudeBridge.handlers import common, lom

TRACK0 = "live_set tracks 0"


class _DeviceTestBase(_BridgeTestBase):
    def setUp(self):
        super().setUp()
        self.filter = self.call("devices.insert", {"track": 0, "name": "Auto Filter"})
        self.path = self.filter["path"]
        self.device = self.song.tracks[0].devices[0]

    def assertRpc(self, code, method, params, fragment=""):
        with self.assertRaises(dispatcher_module.RpcError) as ctx:
            self.call(method, params)
        self.assertEqual(ctx.exception.code, code)
        self.assertIn(fragment, ctx.exception.message)
        return ctx.exception


class ParamHelperTest(_DeviceTestBase):
    def assertInvalidCall(self, fn, *args, fragment=""):
        with self.assertRaises(dispatcher_module.RpcError) as ctx:
            fn(*args)
        self.assertEqual(ctx.exception.code, -32602)
        self.assertIn(fragment, ctx.exception.message)
        return ctx.exception

    def test_resolve_param_stages(self):
        def name_of(key):
            index, param = common.resolve_param(self.device, key)
            return index, param.name

        self.assertEqual(name_of("Frequency"), (1, "Frequency"))         # (1) exact
        self.assertEqual(name_of("FILTER type"), (2, "Filter Type"))     # (1) ignoring case
        self.assertEqual(name_of("gain"), (3, "Volume"))                 # (2) original_name
        self.assertEqual(name_of("filtertype"), (2, "Filter Type"))      # (3) normalized
        self.assertEqual(name_of("dry wet"), (4, "Dry/Wet"))             # (3) normalized
        self.assertEqual(name_of("Freq"), (1, "Frequency"))              # (4) unique prefix
        self.assertEqual(name_of("wet"), (4, "Dry/Wet"))                 # (5) unique substring
        self.assertEqual(name_of("Frequncy"), (1, "Frequency"))          # (6) difflib
        self.assertEqual(name_of(2), (2, "Filter Type"))
        self.assertEqual(name_of("2"), (2, "Filter Type"))
        err = self.assertInvalidCall(common.resolve_param, self.device, "F", fragment="ambiguous parameter 'F'")
        self.assertIn("Frequency, Filter Type", err.message)
        err = self.assertInvalidCall(common.resolve_param, self.device, "zzz", fragment="no parameter 'zzz'")
        self.assertIn("Auto Filter; names: Device On, Frequency", err.message)
        self.assertInvalidCall(common.resolve_param, self.device, 99, fragment="out of range")

    def test_value_from_spec_forms(self):
        on, freq, ftype, volume, wet = self.device.parameters[:5]
        spec = common.value_from_spec
        self.assertEqual(spec(freq, 0.3), 0.3)
        self.assertInvalidCall(spec, freq, 5.0, fragment="out of range [0.0, 1.0] (use {\"text\"")
        self.assertEqual((spec(on, True), spec(on, False)), (1.0, 0.0))
        self.assertEqual(spec(ftype, {"text": "Highpass"}), 1.0)
        self.assertEqual(spec(ftype, {"text": "band"}), 2.0)
        self.assertAlmostEqual(spec(freq, {"text": "510 Hz"}), 0.5, places=3)
        self.assertEqual(spec(freq, {"text": "1.5 kHz"}), 1.0)  # clamps at the top of the range
        self.assertEqual(volume.str_for_value(spec(volume, {"db": -6})), "-6.0 dB")
        self.assertEqual(volume.str_for_value(spec(volume, {"text": "-12 dB"})), "-12.0 dB")
        self.assertEqual(spec(freq, {"norm": 0.25}), 0.25)
        self.assertInvalidCall(spec, freq, {"norm": 1.5}, fragment="out of range")
        self.assertEqual(spec(ftype, {"item": "Bandpass"}), 2.0)
        self.assertEqual(spec(ftype, {"item": 1}), 1.0)
        self.assertInvalidCall(spec, ftype, {"item": 3}, fragment="out of range")
        self.assertInvalidCall(spec, ftype, {"item": "Notch"}, fragment="items: Lowpass, Highpass, Bandpass")
        self.assertInvalidCall(spec, freq, {"item": "Saw"}, fragment="not quantized")
        freq.value = 0.9
        self.assertEqual(spec(freq, {"default": True}), 0.5)
        self.assertInvalidCall(spec, freq, {"text": "loud"}, fragment="could not read a number")
        self.assertInvalidCall(spec, freq, {"foo": 1}, fragment="expected a number")
        self.assertInvalidCall(spec, freq, {"text": "1", "norm": 0.1}, fragment="expected a number")

    def test_text_on_sync_rate_without_items(self):
        # Live's Auto Filter LFO Rate is quantized but has no value_items; "1/4" used to land on 1/64.
        rate = fake_live.DeviceParameter(self.device, "LFO Rate", 21.0, 0.0, 21.0, kind="rate", items=[])
        spec = common.value_from_spec
        self.assertEqual(rate.str_for_value(spec(rate, {"text": "1/4"})), "1/4")
        self.assertEqual(rate.str_for_value(spec(rate, {"text": "1 / 6"})), "1/6")
        self.assertEqual(rate.str_for_value(spec(rate, {"text": "1/64"})), "1/64")
        self.assertEqual(rate.str_for_value(spec(rate, {"text": "8"})), "8")
        self.assertEqual(common.display_number("1/4"), 0.25)
        self.assertEqual(common.display_number("16 / 16"), 1.0)

    def test_display_helpers(self):
        self.assertEqual(common.display_number("1.02 kHz"), 1020.0)
        self.assertEqual(common.display_number("1.20 s"), 1200.0)
        self.assertEqual(common.display_number("25L"), -25.0)
        self.assertEqual(common.display_number("C"), 0.0)
        self.assertEqual(common.display_number("-inf dB"), float("-inf"))
        self.assertIsNone(common.display_number("Lowpass"))
        self.assertEqual(common.display_number(".1"), 0.1)  # Glue Compressor shows Attack and Release like this
        self.assertEqual(common.display_number(".01"), 0.01)
        self.assertEqual(common.display_number("-.5"), -0.5)
        self.assertEqual(common.display_number(".3 s"), 300.0)
        self.assertEqual(common.display_number("0.5"), 0.5)
        self.assertEqual(common.display_number("-12.5 dB"), -12.5)
        pan = self.song.tracks[0].mixer_device.panning
        self.assertEqual(pan.str_for_value(common.display_to_raw(pan, -25)), "25L")
        self.assertEqual(pan.str_for_value(common.display_to_raw(pan, 10)), "10R")
        on = self.device.parameters[0]
        on.kind = "label"
        self.assertInvalidCall(common.display_to_raw, on, 3.0, fragment="no numeric display")


class DevicesTest(_DeviceTestBase):
    def test_insert_and_get_shape(self):
        d = self.filter
        self.assertEqual(d["path"], "live_set tracks 0 devices 0")
        self.assertEqual((d["name"], d["class_name"], d["type"], d["on"], d["index"]),
                         ("Auto Filter", "AutoFilter", "audio_effect", True, 0))
        self.assertEqual(d["parent"], {"kind": "track", "path": TRACK0})
        self.assertEqual(d["params"][0], [0, "Device On", 1.0, "1.00"])
        self.assertTrue(all(len(p) == 4 for p in d["params"]))
        self.assertNotIn("detail", d)
        got = self.call("devices.get", {"device": self.path, "names": ["Filter Type", 1]})
        self.assertEqual([x["name"] for x in got["detail"]], ["Filter Type", "Frequency"])
        self.assertEqual(got["detail"][0]["items"], ["Lowpass", "Highpass", "Bandpass"])
        self.assertEqual(got["detail"][0]["state"], "enabled")
        self.assertNotIn("items", got["detail"][1])
        self.assertEqual(self.call("devices.insert", {"track": 0, "name": "Operator", "index": 0})["type"],
                         "instrument")
        self.assertEqual(self.call("devices.get", {"device": "live_set tracks 0 devices 1"})["name"], "Auto Filter")
        self.assertInvalid("devices.get", {"device": "live_set tracks 0"}, "expected a Device")
        self.assertInvalid("devices.insert", {"name": "Utility"}, "exactly one")
        self.assertInvalid("devices.insert", {"track": 0, "name": "Utility", "index": 9}, "out of range")
        err = self.assertRpc(-32003, "devices.insert", {"track": 0, "name": "No Such Device"}, "Unknown device")
        self.assertTrue(err.message.endswith("(device names: see catalog/devices.json)"))

    def test_set_is_all_or_nothing(self):
        freq = self.device.parameters[1]
        self.assertInvalid("devices.set", {"device": self.path, "params": {"Frequency": {"norm": 0.2}, "Nope": 1}},
                           "no parameter 'Nope'")
        self.assertInvalid("devices.set", {"device": self.path, "params": {"Frequency": {"norm": 0.2},
                                                                           "Filter Type": 7}}, "out of range")
        self.assertEqual(freq.value, 0.5)
        result = self.call("devices.set", {"device": self.path, "params": {
            "Frequency": {"text": "216 Hz"}, "Filter Type": {"item": "Highpass"}, "4": {"norm": 0.3}}})
        self.assertEqual([(s["name"], s["text"]) for s in result["set"]],
                         [("Frequency", "216 Hz"), ("Filter Type", "Highpass"), ("Dry/Wet", "30 %")])
        self.assertAlmostEqual(freq.value, 0.2, places=3)
        self.assertEqual(result["warnings"], [])
        result = self.call("devices.set", {"device": self.path, "on": False, "name": "LPF"})
        self.assertEqual((result["on"], self.device.parameters[0].value, self.device.name), (False, 0.0, "LPF"))
        self.assertTrue(self.call("devices.set", {"device": self.path, "params": {"Device On": True}})["on"])
        self.assertInvalid("devices.set", {"device": self.path}, "give params")

    def test_move_within_track_and_into_chain(self):
        self.call("devices.insert", {"track": 0, "name": "Utility"})
        moved = self.call("devices.move", {"device": "live_set tracks 0 devices 1", "index": 0})
        self.assertEqual(moved["target"], TRACK0)
        self.assertEqual([d["name"] for d in moved["devices"]], ["Utility", "Auto Filter"])
        rack = self.call("devices.insert", {"track": 0, "name": "Audio Effect Rack"})
        self.assertEqual((rack["class_name"], rack["chains"]), ("AudioEffectGroupDevice", []))
        chain = self.call("devices.insert_chain", {"device": rack["path"], "name": "CC_CHAIN"})
        self.assertEqual((chain["path"], chain["i"], chain["name"]), ("live_set tracks 0 devices 2 chains 0", 0,
                                                                     "CC_CHAIN"))
        self.assertEqual(chain["vol"]["text"], "0.0 dB")
        moved = self.call("devices.move", {"device": "live_set tracks 0 devices 1", "chain": chain["path"],
                                           "index": 0})
        self.assertEqual(moved["target"], "live_set tracks 0 devices 1 chains 0")  # the rack moved up
        self.assertEqual([d["name"] for d in moved["devices"]], ["Auto Filter"])
        self.assertEqual([d.name for d in self.song.tracks[0].devices], ["Utility", "Audio Effect Rack"])
        got = self.call("devices.get", {"device": "live_set tracks 0 devices 1"})
        self.assertEqual(got["chains"][0]["devices"], ["Auto Filter"])
        inner = self.call("devices.get", {"device": "live_set tracks 0 devices 1 chains 0 devices 0"})
        self.assertEqual(inner["parent"], {"kind": "chain", "path": "live_set tracks 0 devices 1 chains 0"})
        self.assertInvalid("devices.move", {"device": inner["path"], "index": 5}, "out of range")
        self.assertInvalid("devices.insert_chain", {"device": inner["path"]}, "cannot hold chains")

    def test_set_chain_insert_and_delete_in_chain(self):
        rack = self.call("devices.insert", {"track": 0, "name": "Audio Effect Rack"})
        chain = self.call("devices.insert_chain", {"device": rack["path"]})["path"]
        result = self.call("devices.set_chain", {"chain": chain, "volume_db": -3.0, "mute": True, "pan": -0.5,
                                                 "name": "Wet"})
        self.assertEqual((result["vol"]["text"], result["mute"], result["pan"]["text"], result["name"]),
                         ("-3.0 dB", True, "25L", "Wet"))
        self.assertInvalid("devices.set_chain", {"chain": chain, "volume": 0.5, "volume_db": -3}, "not both")
        self.assertInvalid("devices.set_chain", {"chain": chain, "send_index": 0, "send_value": 0.5}, "out of range")
        self.assertInvalid("devices.set_chain", {"chain": rack["path"]}, "expected Chain")
        self.call("devices.insert", {"chain": chain, "name": "Reverb"})
        utility = self.call("devices.insert", {"chain": chain, "name": "Utility"})
        self.assertEqual(utility["path"], chain + " devices 1")
        self.assertEqual(self.call("devices.delete", {"device": utility["path"]}), {"deleted": "Utility", "devices": 1})
        self.assertEqual(self.call("devices.delete", {"device": rack["path"]}), {"deleted": "Audio Effect Rack",
                                                                                "devices": 1})

    def test_drum_rack_pads(self):
        rack = self.call("devices.insert", {"track": 1, "name": "Drum Rack"})
        self.assertEqual(rack["type"], "instrument")
        got = self.call("devices.get", {"device": rack["path"], "pads": True})
        self.assertEqual(got["pads"], [])
        self.assertNotIn("pads", self.call("devices.get", {"device": rack["path"]}))
        self.song.tracks[1].devices[0].add_pad_chain(36, "Kick 808")
        pads = self.call("devices.get", {"device": rack["path"], "pads": True})["pads"]
        self.assertEqual(pads, [{"note": 36, "name": "Kick 808", "path": rack["path"] + " drum_pads 36",
                                 "chains": 1, "mute": False, "solo": False}])

    def test_simpler_sample_and_plugin_note(self):
        simpler = self.call("devices.insert", {"track": 1, "name": "Simpler"})
        self.assertNotIn("sample", simpler)
        self.assertInvalid("devices.simpler_sample", {"device": simpler["path"], "path": "/no/such.wav"},
                           "no such file")
        self.assertInvalid("devices.simpler_sample", {"device": self.path, "path": __file__}, "not a Simpler")
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "tone.wav")
            with open(wav, "wb") as f:
                f.write(b"RIFF")
            result = self.call("devices.simpler_sample", {"device": simpler["path"], "path": wav, "playback_mode": 1})
            self.assertEqual((result["sample"]["file_path"], result["playback_mode"]), (wav, 1))
            self.assertEqual(self.call("devices.get", {"device": simpler["path"]})["sample"]["file_path"], wav)
            self.assertInvalid("devices.simpler_sample", {"device": simpler["path"], "path": wav,
                                                          "playback_mode": 3}, "out of range")
        plugin = self.call("devices.insert", {"track": 1, "name": "Plugin Serum"})
        self.assertIn("Configure", plugin["note"])

    def test_dump(self):
        dump = self.call("devices.dump", {"device": self.path, "samples": 3})
        self.assertEqual((dump["name"], dump["class_name"], dump["type"]), ("Auto Filter", "AutoFilter", "audio_effect"))
        params = {p["name"]: p for p in dump["parameters"]}
        self.assertEqual(params["Frequency"]["samples"], [[0.0, "20 Hz"], [0.5, "510 Hz"], [1.0, "1000 Hz"]])
        self.assertEqual(params["Filter Type"]["samples"], [[0.0, "Lowpass"], [1.0, "Highpass"], [2.0, "Bandpass"]])
        self.assertEqual(len(self.call("devices.dump", {"device": self.path})["parameters"][1]["samples"]), 5)
        self.assertInvalid("devices.dump", {"device": self.path, "samples": 0}, "out of range")

    def test_batch_insert_then_set(self):
        result = self.call("batch", {"ops": [
            {"method": "devices.insert", "params": {"track": 1, "name": "Operator"}},
            {"method": "devices.set", "params": {"device": "$0.path", "params": {"Volume": {"db": -8}}}},
        ]})
        self.assertEqual(result["completed"], 2)
        self.assertEqual(result["results"][1]["result"]["set"][0]["text"], "-8.0 dB")
        self.assertInvalid("batch", {"ops": [{"method": "devices.delete", "params": {"device": self.path}}]},
                           "cannot run")

    def test_registration_flags(self):
        d = self.bridge._dispatcher
        self.assertFalse(d.is_batchable("devices.delete"))
        self.assertFalse(d.is_batchable("devices.dump"))
        self.assertTrue(d.is_batchable("devices.set"))
        for name in ("devices.get", "devices.dump"):
            self.assertFalse(d._meta[name]["undo_step"])
        for name in ("devices.set", "devices.insert", "devices.delete", "devices.move", "devices.insert_chain",
                     "devices.set_chain", "devices.simpler_sample"):
            self.assertTrue(d._meta[name]["undo_step"], name)
        self.assertEqual(d.timeout_for("devices.dump"), 20.0)


class LomAdditionsTest(_DeviceTestBase):
    def test_chain_summary_and_allowlist(self):
        rack = self.call("devices.insert", {"track": 0, "name": "Audio Effect Rack"})
        chain = self.call("devices.insert_chain", {"device": rack["path"], "name": "C1"})["path"]
        got = self.call("lom.get", {"path": chain})
        self.assertEqual(got["props"]["name"], "C1")
        self.assertIn("is_auto_colored", got["props"])
        desc = self.call("lom.describe", {"path": chain})
        self.assertIn("insert_device", desc["methods"])
        self.assertIn("delete_device", desc["methods"])
        self.call("lom.call", {"path": chain, "method": "insert_device", "args": ["Utility", 0]})
        self.assertEqual(len(self.song.tracks[0].devices[1].chains[0].devices), 1)
        self.assertEqual(lom.CALL_ALLOWLIST["Song"]["find_device_position"], ("obj", "obj", "int"))
        self.assertEqual(lom.CALL_ALLOWLIST["RackDevice"]["copy_pad"], ("int", "int"))
        self.assertEqual(lom.SUMMARY_PROPS["DrumChain"].split()[-1], "choke_group")


if __name__ == "__main__":
    unittest.main()
