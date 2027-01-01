"""Claude MIDI device structure (docs/design/phase-7.md 3.2, 6.1).

    uv run --python 3.11 --with pytest pytest m4l/tests
"""

import json
import re
import sys
from pathlib import Path

import pytest

M4L = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(M4L / "gen"))

import build  # noqa: E402
from maxpat import read_amxd  # noqa: E402

PARAMS = json.loads((M4L / "ClaudeMIDI" / "params.json").read_text())["params"]


class Patch:
    def __init__(self, patcher):
        self.raw = patcher
        self.boxes = {b["box"]["id"]: b["box"] for b in patcher["boxes"]}
        self.lines = [(*line["patchline"]["source"], *line["patchline"]["destination"]) for line in patcher["lines"]]

    def named(self, text):
        return [b["id"] for b in self.boxes.values() if b.get("text") == text]

    def one(self, text):
        found = self.named(text)
        assert len(found) == 1, (text, found)
        return found[0]

    def after(self, box_id, outlet=0):
        return [dst for src, out, dst, _ in self.lines if (src, out) == (box_id, outlet)]

    def texts(self, box_ids):
        return sorted(self.boxes[i].get("text", self.boxes[i]["maxclass"]) for i in box_ids)


@pytest.fixture(scope="module")
def amxd():
    _, outputs = build.build_device(M4L / "spec" / "claude_midi.py")
    return next(data for out, data in outputs.items() if out.suffix == ".amxd")


@pytest.fixture(scope="module")
def patch(amxd):
    return Patch(read_amxd(amxd)[1]["patcher"])


@pytest.fixture(scope="module")
def js(patch):
    found = [b["id"] for b in patch.boxes.values() if b["maxclass"] == "v8.codebox"]
    assert len(found) == 1
    return found[0]


def test_header_is_a_midi_effect(amxd):
    assert amxd[:4] == b"ampf" and amxd[8:12] == b"mmmm"


def test_parameters_match_params_json(patch):
    assert len(PARAMS) == 41
    assert sorted(p[0] for p in patch.raw["parameters"].values()) == sorted(p["name"] for p in PARAMS)
    live = {b["saved_attribute_attributes"]["valueof"]["parameter_longname"]:
            (b["maxclass"], b["saved_attribute_attributes"]["valueof"])
            for b in patch.boxes.values() if b.get("parameter_enable")}
    for p in PARAMS:
        cls, valueof = live[p["name"]]
        assert valueof["parameter_initial"] == [p["default"]]
        if p["type"] == "toggle":
            assert cls == "live.toggle"
        else:
            assert cls == "live.numbox"
            assert (valueof["parameter_mmin"], valueof["parameter_mmax"]) == (p["min"], p["max"])


def test_params_follow_the_design():
    """docs/design/phase-7.md 3.2: only Pitch Bend goes below 0; a new device sends no program and no CC."""
    by_name = {p["name"]: p for p in PARAMS}
    slots = {f"CC {n}{suffix}" for n in range(1, 17) for suffix in ("", " Num")}
    ints = {"Program", "Bank MSB", "Bank LSB", "Pressure"} | slots
    toggles = {"Program On": 0, "Bank On": 0, "Resend": 0, "Send On Load": 1}
    assert set(by_name) == ints | set(toggles) | {"Pitch Bend"}
    for name in ints:
        assert [by_name[name][k] for k in ("type", "min", "max", "default")] == ["int", 0, 127, 0], name
    for name, default in toggles.items():
        assert [by_name[name][k] for k in ("type", "default")] == ["toggle", default], name
    assert [by_name["Pitch Bend"][k] for k in ("type", "min", "max", "default")] == ["float", -1.0, 1.0, 0.0]


def test_notes_pass_through_their_own_midiout(patch, js):
    through = patch.after(patch.one("midiin"))
    from_js = patch.after(js, 0)
    assert patch.texts(through) == ["midiout"] and patch.texts(from_js) == ["midiout"]
    assert through != from_js
    assert len(patch.named("midiout")) == 2


def test_program_changes_are_collected_for_20_ms(patch, js):
    delay = patch.one("delay 20")
    assert patch.after(js, 1) == [delay]
    flush = patch.one("flush")
    assert patch.after(delay) == [flush]
    assert patch.after(flush) == [js]


def test_no_formatting_midi_objects(patch):
    names = {b.get("text", "").split(" ")[0] for b in patch.boxes.values() if b["maxclass"] == "newobj"}
    assert not names & {"pgmout", "ctlout", "bendout", "touchout", "noteout", "midiformat"}


def test_every_parameter_and_store_reach_js_behind_the_selector(patch, js):
    expected = {"Program": "program", "Program On": "program_on", "Bank MSB": "bank_msb", "Bank LSB": "bank_lsb",
                "Bank On": "bank_on", "Pitch Bend": "bend", "Pressure": "pressure", "Resend": "resend",
                "Send On Load": "send_on_load"}
    for n in range(1, 17):
        expected.update({f"CC {n} Num": f"cc_num {n}", f"CC {n}": f"cc {n}"})
    for box_id, (name, _, _) in patch.raw["parameters"].items():
        prepend = patch.one(f"prepend {expected[name]}")
        store = next(i for i in patch.after(box_id) if i != prepend)
        assert re.match(r"^f " if name == "Pitch Bend" else r"^i ", patch.boxes[store]["text"]), name
        assert sorted(patch.after(box_id)) == sorted([prepend, store])
        assert patch.after(store) == [prepend]
        assert patch.after(prepend) == [js]


def test_selectors_are_functions_of_midi_js(patch, js):
    code = patch.boxes[js]["code"]
    functions = set(re.findall(r"^function (\w+)\(", code, re.M)) - set(re.findall(r"^(\w+)\.local = 1;", code, re.M))
    sent = {t.split()[1] for t in (b.get("text", "") for b in patch.boxes.values()) if t.startswith("prepend ")}
    assert functions == sent | {"init", "flush"}


def test_init_follows_the_stores(patch, js):
    """Max's trigger fires right to left: outlet 1 re-sends the stored values, then outlet 0 sends init."""
    assert patch.after(patch.one("live.thisdevice")) == [patch.one("delay 1000")]
    trigger = patch.one("t b b")
    assert patch.after(patch.one("delay 1000")) == [trigger]
    stores = patch.after(trigger, 1)
    assert len(stores) == 41
    assert all(re.match(r"^[if] ", patch.boxes[i]["text"]) for i in stores)
    assert patch.after(trigger, 0) == [patch.one("init")]
    assert patch.after(patch.one("init")) == [js]
