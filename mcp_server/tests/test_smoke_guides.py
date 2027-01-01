"""scripts/smoke_guides.py against an in-process fake Live (phase-7-device-guides.md 7). Never the real bridge."""

import json
import math
import re
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import anyio
import pytest
from fake_bridge import FakeBridge, FakeBridgeError

from ableton_cc.server import create_server

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import smoke_guides as script  # noqa: E402

CATALOG = json.loads(script.DEVICES.read_text(encoding="utf-8"))["devices"]
GUIDES = {g.slug: g for g in script.load_guides()}
TIMEOUT = -32001
PRIVATE = "Invented Secret Track"
KIT = {"name": "505 Core Kit.adg", "uri": "query:Drums#here", "root": "drums", "path": ["505 Core Kit.adg"],
       "kind": "rack"}
CHAIN_CLASSES = script.RACKS


def displayed(bridge, entry):
    """str_for_value for one catalog parameter: its samples, and values between them in the unit of the first."""
    samples, low = entry["samples"], entry["min"]
    if entry["quantized"]:
        return lambda raw: samples[min(len(samples) - 1, max(0, round(raw - low)))][1]
    shown = [bridge.display_number(text) for _, text in samples]
    unit = next((u for u in ("Hz", "dB", "%", "ms") if any(u in text for _, text in samples)), "")

    def text_at(raw):
        raw = min(max(raw, samples[0][0]), samples[-1][0])  # the catalog rounds the ends
        for (a, text), (b, _), x, y in zip(samples, samples[1:], shown, shown[1:]):
            if raw == a:
                return text
            if a < raw < b and x is not None and y is not None:
                t = (raw - a) / (b - a)
                value = (y + 40 * math.log10(t) if math.isinf(x) else x - 40 * math.log10(1 - t) if math.isinf(y)
                         else x + t * (y - x))
                return f"{value:.3f} {unit}"
        return samples[-1][1] if raw == samples[-1][0] else str(raw)

    return text_at


class Device:
    def __init__(self, bridge, name):
        entry = CATALOG[name]
        self.key, self.name, self.class_name = name, entry["name"], entry["class_name"]
        self.chains = [] if entry["class_name"] in CHAIN_CLASSES else None
        self.hidden = 0  # reads for which an M4L device still shows one parameter
        self.parameters = [SimpleNamespace(
            name=p["name"], original_name=p["original_name"], min=p["min"], max=p["max"], value=p["value"],
            default_value=p["default"], is_quantized=p["quantized"], value_items=p.get("items") or [],
            str_for_value=displayed(bridge, p)) for p in entry["parameters"]]


class Node(SimpleNamespace):
    """A track or a chain."""


class FakeLive:
    def __init__(self, bridge):
        self.bridge = bridge
        self.tracks = [Node(name=PRIVATE, devices=[])]
        self.returns = []
        self.late = set()  # names load_browser_item leaves pending for a few reads
        self.pending = None
        self.writes = lambda name, params: params  # a test changes what set_device does
        self.renames = {}  # {(device, index): {value: {index: name}}}: names that follow a parameter's value
        self.deleted = []
        self.added = []  # every device name that was put in, in order

    def __call__(self, method, params):
        return getattr(self, method.replace(".", "_"))(params)

    def at(self, path):
        parts = str(path).split()
        if len(parts) == 1:
            return self.tracks[int(parts[0])]
        node = {"tracks": self.tracks, "return_tracks": self.returns}[parts[1]][int(parts[2])]
        for kind, index in zip(parts[3::2], parts[4::2]):
            node = getattr(node, kind)[int(index)]
        return node

    def device(self, device, path):
        params = device.parameters[:1] if device.hidden else device.parameters
        device.hidden = max(0, device.hidden - 1)
        out = {"path": path, "name": device.name, "class_name": device.class_name,
               "class_display_name": CATALOG[device.key]["class_display_name"],
               "params": [[i, p.name, p.value, p.str_for_value(p.value)] for i, p in enumerate(params)]}
        if device.chains is not None:
            out["chains"] = [{"path": f"{path} chains {i}", "name": c.name, "devices": [d.name for d in c.devices]}
                             for i, c in enumerate(device.chains)]
        return out

    def add(self, node, path, name, index=-1):
        self.added.append(name)
        device = Device(self.bridge, name)
        index = len(node.devices) if index == -1 else index
        node.devices.insert(index, device)
        return device, f"{path} devices {index}"

    def ping(self, params):
        return {"pong": True, "live_version": "12.9.9"}  # the bridge tells its own version in the answer to `auth`

    def lom_children(self, params):
        nodes = {"tracks": self.tracks, "return_tracks": self.returns}[params["prop"]]
        return {"items": [{"name": n.name, "path": f"live_set {params['prop']} {i}"} for i, n in enumerate(nodes)]}

    def lom_describe(self, params):
        return {"props": [{"name": "name", "settable": True}, {"name": "in_note", "settable": True}]}

    def lom_get(self, params):
        for name in params["props"]:
            if name not in ("name", "in_note"):  # as the bridge: the whole call is refused
                raise FakeBridgeError(-32602, f"no property '{name}' on Device")
        return {"props": {name: 0 for name in params["props"]}}

    def tracks_create(self, params):
        nodes, prop = (self.returns, "return_tracks") if params["kind"] == "return" else (self.tracks, "tracks")
        letter = f"{chr(65 + len(nodes))}-" if nodes is self.returns else ""
        nodes.append(Node(name=letter + params["name"], devices=[]))
        return {"path": f"live_set {prop} {len(nodes) - 1}", "name": nodes[-1].name}

    def tracks_get(self, params):
        node = self.at(params["track"])
        if self.pending and self.pending[0] is node:
            self.pending[2] -= 1
            if self.pending[2] <= 0:
                self.add(node, "", self.pending[1])
                self.pending = None
        return {"path": params["track"], "name": node.name, "devices": [
            {"path": f"{params['track']} devices {i}", "name": d.name, "class_name": d.class_name}
            for i, d in enumerate(node.devices)]}

    def tracks_delete(self, params):
        node = self.at(params["track"])
        self.deleted.append(node.name)
        (self.returns if node in self.returns else self.tracks).remove(node)
        return {"deleted": node.name}

    def tracks_routing(self, params):
        return {"input": {"type": "Invented In", "types": ["Invented In", PRIVATE]}, "monitor": "auto"}

    def devices_insert(self, params):
        if CATALOG[params["name"]]["via"] != "insert_device":
            raise FakeBridgeError(-32003, "Device not found")
        path = params.get("chain") or params["track"]
        return self.device(*self.add(self.at(path), path, params["name"], params.get("index", -1)))

    def browser_find(self, params):
        return {"items": [KIT] if params["name"] == "505 Core Kit" else []}

    def browser_load(self, params):
        name, node = params["name_path"][-1], self.at(params["track"])
        if name == KIT["name"]:
            assert params["uri"] == KIT["uri"]  # the one this Live has, not the one in the guide
            rack, path = self.add(node, params["track"], "Drum Rack")
            rack.chains += [Node(name=n, devices=[], volume=0.0, pan=0.0) for n in ("Kick", "Snare", "Hat")]
            return {"loaded": self.device(rack, path), "pending": False}
        if name in self.late:
            self.pending = [node, name, 2]
            raise FakeBridgeError(TIMEOUT, "browser.load timed out")
        device, path = self.add(node, params["track"], name)
        device.hidden = 2
        return {"loaded": self.device(device, path), "pending": False}

    def devices_get(self, params):
        device = self.at(params["device"])
        out = self.device(device, params["device"])
        if params.get("names"):
            out["detail"] = []
            for key in params["names"]:
                i, p = self.bridge.resolve_param(device, key)
                out["detail"].append({"i": i, "name": p.name, "value": p.value, "text": p.str_for_value(p.value),
                                      "items": p.value_items})
        if params.get("pads"):
            out["pads"] = [{"note": 36 + i, "name": c.name} for i, c in enumerate(device.chains or [])]
        return out

    def devices_set(self, params):
        device, written = self.at(params["device"]), []
        for key, spec in self.writes(device.key, params["params"]).items():
            i, p = self.bridge.resolve_param(device, key)
            written.append((i, p, self.bridge.value_from_spec(p, spec)))
        for i, p, raw in written:
            p.value = raw
            for index, name in self.renames.get((device.key, i), {}).get(raw, {}).items():
                device.parameters[index].name = name
        return {"path": params["device"], "set": [
            {"i": i, "name": p.name, "value": round(p.value, 6), "text": p.str_for_value(p.value)}
            for i, p, _ in written]}

    def devices_delete(self, params):
        parent, _, index = params["device"].rpartition(" devices ")
        return {"deleted": self.at(parent).devices.pop(int(index)).name}

    def devices_move(self, params):
        parent, _, index = params["device"].rpartition(" devices ")
        target = self.at(params["chain"])
        target.devices.insert(params["index"], self.at(parent).devices.pop(int(index)))
        return {"devices": [{"name": d.name} for d in target.devices]}

    def devices_insert_chain(self, params):
        rack = self.at(params["device"])
        rack.chains.append(Node(name=params["name"], devices=[], volume=0.0, pan=0.0))
        return {"path": f"{params['device']} chains {len(rack.chains) - 1}", "name": params["name"], "devices": []}

    def devices_set_chain(self, params):
        return {"vol": {"value": 0.5, "text": f"{params['volume_db']:.1f} dB"},
                "pan": {"value": params.get("pan", 0.0), "text": ""}}

    def devices_simpler_sample(self, params):
        return {"sample": {"file_path": params["path"]}}

    def batch(self, params):
        results = []

        def filled(value):
            match = re.match(r"^\$(\d+)((?:\.\w+)+)$", value) if isinstance(value, str) else None
            if not match:
                return value
            value = results[int(match[1])]["result"]
            for name in match[2][1:].split("."):
                value = value[name]
            return value

        for op in params["ops"]:
            if results and not results[-1]["ok"]:
                results.append({"ok": False, "skipped": True})
                continue
            try:
                results.append({"ok": True, "result": self(op["method"], {k: filled(v) for k, v in op["params"].items()})})
            except (FakeBridgeError, self.bridge.RpcError) as e:
                results.append({"ok": False, "error": {"code": e.code, "message": e.message}})
        return {"results": results}


@pytest.fixture
def live(bridge, token_file, tmp_path, monkeypatch):
    """The script's own folders instead of the empty ones of conftest, a fake Live, and no waiting."""
    async def no_wait(seconds):
        pass

    monkeypatch.setattr(script, "anyio", SimpleNamespace(sleep=no_wait, CancelScope=anyio.CancelScope))
    monkeypatch.setattr(script, "OUT", tmp_path / "results.json")
    monkeypatch.setenv("ABLETON_CC_SKILLS_DIR", str(ROOT / ".claude/skills"))
    fake = FakeLive(bridge)
    server = FakeBridge(token_file.read_text().strip(), fake).start()
    assert server.port != 9890
    fake.run = lambda only=None, skip=False: anyio.run(script.smoke, Namespace(
        yes=True, only=only, skip_structure=skip), create_server(port=server.port, token_path=token_file))
    yield fake
    server.stop()


def lines(capsys, status):
    return [x for x in capsys.readouterr().out.splitlines() if x.startswith(f"[{status}]")]


def test_full_run(live, capsys):
    """All guides: nothing in the user's track changes, every temporary track goes, the results are written."""
    assert live.run() == 0, "\n".join(lines(capsys, "fail"))
    out = capsys.readouterr().out
    assert [t.name for t in live.tracks] == [PRIVATE] and not live.returns and not live.tracks[0].devices
    assert all(script.PREFIX in name for name in live.deleted)
    saved = json.loads(script.OUT.read_text(encoding="utf-8"))
    names = [r["name"] for r in saved["results"]]
    assert saved["counts"]["fail"] == 0
    assert sum(n.startswith("D1 ") for n in names) == sum(n.startswith("D2 ") for n in names) == len(GUIDES) == 85
    assert sum(n.startswith("D3 ") for n in names) == sum(len(g.recipes) for g in GUIDES.values())
    procedures = {f"R {g.slug} {n} ({label})" for g in GUIDES.values() for n, (label, _) in enumerate(g.procedures, 1)}
    assert procedures <= {r["name"] for r in saved["results"] if r["status"] == "pass"}
    assert sum(n.startswith("P properties of ") for n in names) == len(script.DESCRIBE)
    for private in (PRIVATE, str(Path.home())):
        assert private not in out and private not in script.OUT.read_text(encoding="utf-8")


def test_a_failing_recipe_does_not_stop_the_run(live, capsys):
    """Refused, written to another parameter, and read back as another value: three failures, then the rest."""
    def writes(name, params):
        if "Ratio" in params and len(seen) < 3:
            seen.append(name)
            return [{"Nothing like it": 1}, {**dict(list(params.items())[:-1]), "Knee": 1},
                    {**params, "Ratio": {"norm": 0}}][len(seen) - 1]
        return params

    seen = []
    live.writes = writes
    assert len(GUIDES["compressor"].recipes) > 1
    assert live.run("compressor,utility", skip=True) == 1
    failed = lines(capsys, "fail")
    assert len(failed) == len(seen) == min(3, sum("Ratio" in p for _, p in GUIDES["compressor"].recipes))
    assert "no parameter" in failed[0]
    assert live.added[-1] in ("Utility", "Compressor") and "Utility" in live.added
    assert [t.name for t in live.tracks] == [PRIVATE]
    assert not script.OUT.exists()  # a partial run leaves the results of the last full one


def test_a_load_that_times_out_and_settles_late(live, capsys):
    live.late = {"LFO"}
    assert live.run("lfo") == 0
    passed = lines(capsys, "pass")
    assert any(x.startswith("[pass] D2 lfo — 15 parameters") for x in passed)


def test_a_track_that_moved_stops_the_run(live, capsys):
    """The user adds a track in front: the paths point elsewhere, so nothing is deleted by path any more."""
    def writes(name, params):
        live.tracks.insert(0, Node(name="Invented", devices=[Device(live.bridge, "Utility")]))
        live.writes = lambda name, params: params
        return params

    live.writes = writes
    assert live.run("utility,compressor", skip=True) == 1
    assert [t.name for t in live.tracks] == ["Invented", PRIVATE] and len(live.tracks[0].devices) == 1
    assert "stopped" in "".join(lines(capsys, "fail"))


def test_the_bridge_version_is_printed(live, capsys):
    """It is in the answer to `auth`, not in `ping`."""
    assert live.run("utility") == 0
    assert "bridge fake on Live 12.9.9; " in capsys.readouterr().out


@pytest.mark.parametrize("in_the_guide", [True, False])
def test_a_name_that_follows_another_value(live, capsys, monkeypatch, in_the_guide):
    """Written by index. Another name is fine only where the guide gives that index."""
    guide = script.Guide("utility", "audio_effect", "Utility", CATALOG["Utility"],
                         [("Invented", {"1": {"norm": 0}, "2": {"norm": 0}})], [], {2} if in_the_guide else set())
    monkeypatch.setattr(script, "load_guides", lambda: [guide])
    live.renames = {("Utility", 1): {CATALOG["Utility"]["parameters"][1]["min"]: {2: "Invented Name"}}}
    assert live.run("utility", skip=True) == (0 if in_the_guide else 1)
    shown = [x for x in lines(capsys, "pass" if in_the_guide else "fail") if "D3 utility 1" in x]
    assert len(shown) == 1 and "Invented Name" in shown[0]


def test_a_renamed_parameter_still_needs_its_index(live, capsys, monkeypatch):
    guide = script.Guide("utility", "audio_effect", "Utility", CATALOG["Utility"], [("Invented", {"2": {"norm": 0}})],
                         [], {2, 3})
    monkeypatch.setattr(script, "load_guides", lambda: [guide])
    live.writes = lambda name, params: {"3": {"norm": 0}}
    assert live.run("utility", skip=True) == 1
    assert "'2' went to 3" in "".join(lines(capsys, "fail"))


def test_renamed_indexes():
    text = ("# Invented\n\n## 기능 → 파라미터\n| 기능 | 파라미터 | 범위 | 뜻 |\n|---|---|---|---|\n| a | `Once` | 0~1 | 인덱스 1 |\n"
            "| b | `Twice` | 0~1 | 인덱스 0, 2 |\n\n## 한계\n인덱스 3\n")
    assert script.renamed_indexes(text, [{"name": n} for n in ("Twice", "Once", "Twice", "Other")]) == {1}


def test_private_names_are_not_printed(live, capsys):
    def refused(params):
        raise FakeBridgeError(-32602, f"no input type 'Invented'; available: {PRIVATE}, {Path.home()}")

    live.tracks_routing = refused
    assert live.run("external-instrument") == 1
    out = capsys.readouterr().out
    assert "no input type 'Invented'" in out and PRIVATE not in out and str(Path.home()) not in out


def test_a_set_with_leftovers_is_refused(live):
    live.tracks.append(Node(name=script.MIDI, devices=[]))
    assert live.run("utility") == 2
    assert not live.deleted


def test_procedures_stay_on_the_temporary_tracks():
    for guide in GUIDES.values():
        for _, ops in guide.procedures:
            moved = script.on_track(ops, "live_set tracks 9")
            assert all(script.PREFIX in op["params"]["name"] for op in moved if op["tool"] == "create_track")
            places = [v for op in moved for k, v in op["params"].items() if k in ("track", "device", "chain")]
            assert all(re.match(r"^(live_set tracks 9|\$\d+\.)", v) for v in places), (guide.slug, places)


@pytest.mark.parametrize("params", [{"track": 1}, {"track": "live_set tracks 01"}, {"device": "live_set tracks 3 devices 0"},
                                    {"track": "live_set master_track"}, {"track": True}])
def test_a_procedure_on_another_track_is_refused(params):
    with pytest.raises(ValueError):
        script.on_track([{"tool": "insert_device", "params": params}], "live_set tracks 9")


def test_a_procedure_that_chooses_a_routing_is_refused():
    with pytest.raises(ValueError, match="computer"):
        script.on_track([{"tool": "set_track_routing", "params": {"track": 0, "monitor": "in"}}], "live_set tracks 9")


def test_every_json_block_is_read():
    for guide in GUIDES.values():
        text = (script.SKILL / script.guides.FOLDERS[guide.group] / f"{guide.slug}.md").read_text(encoding="utf-8")
        assert text.count("```json") == len(guide.recipes) + len(guide.procedures), guide.slug
        assert all(label and len(label) < 60 for label, _ in guide.recipes + guide.procedures), guide.slug


def test_displays_are_read_as_the_bridge_reads_them(bridge):
    for name, entry in CATALOG.items():
        for p in entry["parameters"]:
            for _, text in p["samples"]:
                assert script.number(text) == bridge.display_number(text), (name, p["name"], text)


RATIO = {"min": 0.0, "max": 1.0, "quantized": False, "default": 0.5}
MODE = {"min": 0.0, "max": 2.0, "quantized": True, "items": ["Off", "Low", "High"], "default": 0.0}
STEPS = {"min": 0.0, "max": 21.0, "quantized": False, "default": 0.0}


@pytest.mark.parametrize(("parameter", "spec", "value", "text", "ok"), [
    (RATIO, {"text": "1 kHz"}, 0.5, "1.00 kHz", True),
    (RATIO, {"text": "1 kHz"}, 0.5, "1003 Hz", True),
    (RATIO, {"text": "1 kHz"}, 0.5, "1.20 kHz", False),
    (RATIO, {"text": "1 kHz"}, 0.5, "1.00 Hz", False),
    (RATIO, {"db": -18}, 0.5, "-18.0 dB", True),
    (RATIO, {"db": -18}, 0.5, "18.0 dB", False),
    (RATIO, {"norm": 0.3}, 0.3, "", True),
    (RATIO, {"norm": 0.3}, 0.4, "", False),
    (RATIO, {"default": True}, 0.5, "", True),
    (RATIO, 0.2, 0.2000001, "", True),
    (STEPS, {"norm": 0.3}, 6.0, "", True),  # 6.3, in whole steps
    (STEPS, {"norm": 0.3}, 7.0, "", False),
    (MODE, {"item": "Low"}, 1.0, "Low", True),
    (MODE, {"item": "Low"}, 2.0, "High", False),
    (MODE, {"text": "low"}, 1.0, "Low", True),
    (MODE, True, 2.0, "High", True),
])
def test_problem(parameter, spec, value, text, ok):
    assert (script.problem(spec, {"value": value, "text": text}, parameter) == "") is ok
