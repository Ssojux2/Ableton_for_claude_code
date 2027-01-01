"""scripts/dump_device_catalog.py against an in-process fake bridge (phase-7-device-guides.md 5)."""

import json
import sys
from pathlib import Path
from urllib.parse import quote

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import dump_device_catalog as script  # noqa: E402
from bridge_rpc import BridgeError  # noqa: E402

PREFIX = {"instruments": "query:Synths#", "midi_effects": "query:MidiFx#", "audio_effects": "query:AudioFx#"}
PRIVATE = "Invented Secret Device"


def item(name, root, uri=None, path=None):
    return {"name": name, "uri": uri or PREFIX[root] + quote(name), "root": root, "path": path or [name],
            "kind": "device", "loadable": True, "folder": False, "device": True}


class FakeLive:
    """Just enough of the bridge: tracks with devices, insertable names and a browser."""

    def __init__(self):
        self.tracks = [{"name": "1-MIDI", "devices": ["Operator"]}]
        self.browser = {"instruments": [item("Operator", "instruments"), item("DS Kick", "instruments")],
                        "midi_effects": [item("CC Control", "midi_effects")],
                        "audio_effects": [item("Amp", "audio_effects")]}
        self.insertable = {"Operator", "CC Control", "Amp", "Frequency Shifter"}
        self.m4l = {"DS Kick"}
        self.param_counts = {}  # name -> parameter counts of successive dumps (the last one repeats)
        self.pending = {}  # name -> tracks.get calls until the load lands; None = never
        self.load_error = None
        self.landing = None
        self.calls = []
        self.on_call = lambda method, params: None

    def connect(self):
        pass

    def close(self):
        self.calls.append(("close", {}))

    def auth(self):
        return {"live_version": "12.9.9", "bridge_version": "0.3.0"}

    def count(self, method):
        return sum(m == method for m, _ in self.calls)

    def call(self, method, params, timeout):
        json.dumps(params)
        self.calls.append((method, params))
        self.on_call(method, params)
        return getattr(self, method.replace(".", "_"))(params)

    def at(self, path):
        parts = path.split()
        track = self.tracks[int(parts[2])]
        return (track, int(parts[4])) if len(parts) > 3 else track

    def session_overview(self, p):
        return {"tracks": [{"name": t["name"]} for t in self.tracks]}

    def browser_list(self, p):
        assert p["name_path"] == [] and p["depth"] == 1 and p["loadable_only"] is True
        return {"items": self.browser[p["root"]], "pending": [["Operator"]]}

    def tracks_create(self, p):
        self.tracks.append({"name": p["name"], "devices": []})
        return {"path": f"live_set tracks {len(self.tracks) - 1}"}

    def tracks_get(self, p):
        track = self.at(p["track"])
        if self.landing and self.landing["left"] is not None:
            self.landing["left"] -= 1
            if self.landing["left"] <= 0:
                self.landing["track"]["devices"].append(self.landing["name"])
                self.landing = None
        return {"name": track["name"], "devices": [{"path": f"{p['track']} devices {i}", "name": n}
                                                   for i, n in enumerate(track["devices"])]}

    def tracks_delete(self, p):
        self.tracks.remove(self.at(p["track"]))

    def devices_insert(self, p):
        if p["name"] not in self.insertable:
            raise BridgeError(-32003, f"Device {p['name']} not found.")
        devices = self.at(p["track"])["devices"]
        devices.append(p["name"])
        return {"path": f"{p['track']} devices {len(devices) - 1}"}

    def browser_load(self, p):
        name = p["name_path"][-1]
        track = self.at(p["track"])
        if name in self.pending:
            self.landing = {"name": name, "track": track, "left": self.pending[name]}
            if self.load_error:
                raise self.load_error
            return {"loaded": None, "pending": True}
        if self.load_error:
            raise self.load_error
        track["devices"].append(name)
        return {"loaded": {"path": f"{p['track']} devices {len(track['devices']) - 1}"}, "pending": False}

    def devices_dump(self, p):
        track, index = self.at(p["device"])
        name = track["devices"][index]
        counts = self.param_counts.get(name, [2])
        count = counts.pop(0) if len(counts) > 1 else counts[0]
        m4l = name in self.m4l
        return {"name": name, "class_name": "MxDeviceInstrument" if m4l else name.replace(" ", ""),
                "class_display_name": "Max Instrument" if m4l else name, "type": "instrument",
                "parameters": [{"i": i, "name": f"P{i}"} for i in range(count)]}

    def devices_delete(self, p):
        track, index = self.at(p["device"])
        del track["devices"][index]


@pytest.fixture
def live():
    return FakeLive()


@pytest.fixture
def out(tmp_path, monkeypatch):
    """The script writes here, never to the repo's catalog."""
    path = tmp_path / "devices.json"
    monkeypatch.setattr(script, "OUT", path)
    return path


def run(live, *args):
    return script.main(["--yes", *args], client=live, sleep=lambda s: None)


def test_names_come_from_the_browser_and_the_set_is_left_as_it_was(live, out, capsys):
    assert run(live) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert list(data["devices"]) == ["Operator", "DS Kick", "CC Control", "Amp", "Frequency Shifter"]
    assert data["live_version"] == "12.9.9" and data["failed"] == []
    assert data["sources"] == {"browser": {"instruments": 2, "midi_effects": 1, "audio_effects": 1},
                               "legacy": ["Frequency Shifter"]}
    operator, kick = data["devices"]["Operator"], data["devices"]["DS Kick"]
    assert operator["via"] == "insert_device" and "browser" not in operator and operator["name"] == "Operator"
    assert kick["via"] == "load_browser_item" and kick["class_name"] == "MxDeviceInstrument"
    assert kick["browser"] == {"uri": "query:Synths#DS%20Kick", "root": "instruments", "name_path": ["DS Kick"]}
    assert live.tracks == [{"name": "1-MIDI", "devices": ["Operator"]}]
    assert "tracks before 1, after 1\n" in capsys.readouterr().out
    used = {p["name"]: p["track"] for m, p in live.calls if m == "devices.insert"}
    assert used["CC Control"] == used["Operator"] == "live_set tracks 1" and used["Amp"] == "live_set tracks 2"
    assert live.calls[-1][0] == "close"


def test_other_browser_items_are_counted_but_never_named(live, out, capsys):
    live.browser["instruments"] += [
        item(PRIVATE, "instruments", uri="query:UserLibrary#Presets:x"),
        item(PRIVATE, "instruments", uri=f"query:Synths#Folder:{quote(PRIVATE)}"),
        item(PRIVATE, "instruments", uri="query:Synths#Else"),
        item(PRIVATE, "instruments", path=["Operator", PRIVATE]),
    ]
    assert run(live) == 0
    printed = capsys.readouterr()
    assert "3 other items ignored" in printed.out
    assert PRIVATE not in printed.out + printed.err + out.read_text(encoding="utf-8")


def test_skip_leaves_a_device_out_without_naming_it(live, out, capsys):
    live.browser["instruments"].append(item(PRIVATE, "instruments"))
    assert run(live, "--skip", PRIVATE) == 0
    printed = capsys.readouterr()
    assert "1 left out by --skip" in printed.out
    assert PRIVATE not in printed.out + printed.err + out.read_text(encoding="utf-8")


def test_legacy_name_back_in_the_browser_is_dumped_once(live, out):
    live.browser["audio_effects"].append(item("Frequency Shifter", "audio_effects"))
    assert run(live) == 0
    assert sum(m == "devices.insert" and p["name"] == "Frequency Shifter" for m, p in live.calls) == 1


@pytest.mark.parametrize("error", [None, BridgeError(script.TIMEOUT, "still running")])
def test_a_load_that_lands_later_is_found(live, out, error):
    live.pending["DS Kick"] = 3
    live.load_error = error
    assert run(live) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["devices"]["DS Kick"]["name"] == "DS Kick"


def test_m4l_parameters_are_read_until_their_number_settles(live, out):
    live.param_counts["DS Kick"] = [1, 5, 9, 9, 30]
    assert run(live) == 0
    assert len(json.loads(out.read_text(encoding="utf-8"))["devices"]["DS Kick"]["parameters"]) == 9


def test_m4l_waiting_is_bounded(live, out):
    live.param_counts["DS Kick"] = list(range(1, 40))
    assert run(live) == 0
    assert len(json.loads(out.read_text(encoding="utf-8"))["devices"]["DS Kick"]["parameters"]) == script.M4L_DUMPS


def test_failures_are_listed_and_exit_1_but_the_file_is_written(live, out):
    live.pending["DS Kick"] = None  # never lands
    live.insertable.discard("Frequency Shifter")
    assert run(live) == 1
    data = json.loads(out.read_text(encoding="utf-8"))
    assert [f["name"] for f in data["failed"]] == ["DS Kick", "Frequency Shifter"]
    assert list(data["devices"]) == ["Operator", "CC Control", "Amp"]
    assert live.count("browser.load") == 1  # a LEGACY name has no browser item to load
    assert len(live.tracks) == 1


def test_a_device_landing_after_the_wait_is_not_taken_for_the_next_one(live, out):
    live.pending["DS Kick"] = 21  # 20 polls see nothing; it lands when the next device is being prepared
    live.pending["DS Tom"] = 1
    live.browser["instruments"].append(item("DS Tom", "instruments"))
    live.m4l.add("DS Tom")
    assert run(live) == 1
    data = json.loads(out.read_text(encoding="utf-8"))
    assert [f["name"] for f in data["failed"]] == ["DS Kick"]
    assert data["devices"]["DS Tom"]["name"] == "DS Tom"


def test_a_moved_track_stops_the_run_before_anything_of_the_user_is_touched(live, out, capsys):
    def move(method, params):
        if method == "devices.dump" and len(live.tracks) == 3:
            live.tracks.insert(1, {"name": "My Keys", "devices": ["Electric", "Reverb"]})

    live.on_call = move
    assert run(live) == 2
    assert not out.exists()
    assert {"name": "My Keys", "devices": ["Electric", "Reverb"]} in live.tracks
    assert {"name": "1-MIDI", "devices": ["Operator"]} in live.tracks
    assert "by hand" in capsys.readouterr().err


def test_an_empty_root_creates_no_tracks_and_writes_nothing(live, out):
    live.browser["audio_effects"] = []
    assert run(live) == 2
    assert live.count("tracks.create") == 0 and not out.exists()


def test_help(capsys):
    with pytest.raises(SystemExit) as e:
        script.main(["--help"])
    assert e.value.code == 0 and "--skip" in capsys.readouterr().out
