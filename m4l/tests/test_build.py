"""Generated M4L devices are well formed (docs/design/av-1.md 7, AV-1 offline tests).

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
from maxpat import OBJECTS, Patcher, SpecError, _layout, read_amxd  # noqa: E402

SPECS = build.specs()


def built(path):
    device, outputs = build.build_device(path)
    amxd = next(data for out, data in outputs.items() if out.suffix == ".amxd")
    kind, patch = read_amxd(amxd)
    return device, kind, patch["patcher"]


@pytest.fixture(params=SPECS, ids=[p.stem for p in SPECS])
def device(request):
    return built(request.param)


def test_files_on_disk_are_current():
    for path in SPECS:
        _, outputs = build.build_device(path)
        for out, data in outputs.items():
            assert out.exists() and out.read_bytes() == data, f"{out.name} is stale; run m4l/gen/build.py"


def test_amxd_header_matches_type(device):
    info, kind, patcher = device
    assert kind == info["type"]
    assert patcher["project"]["amxdtype"] == int.from_bytes({"audio_effect": b"aaaa", "midi_effect": b"mmmm",
                                                              "instrument": b"iiii"}[kind], "big")


def test_ids_unique_and_lines_valid(device):
    _, _, patcher = device
    boxes = {b["box"]["id"]: b["box"] for b in patcher["boxes"]}
    assert len(boxes) == len(patcher["boxes"])
    for line in patcher["lines"]:
        (src, outlet), (dst, inlet) = line["patchline"]["source"], line["patchline"]["destination"]
        assert src in boxes and dst in boxes
        assert 0 <= outlet < boxes[src]["numoutlets"], (boxes[src].get("text"), outlet)
        assert 0 <= inlet < boxes[dst]["numinlets"], (boxes[dst].get("text"), inlet)
    pairs = [(tuple(l["patchline"]["source"]), tuple(l["patchline"]["destination"])) for l in patcher["lines"]]
    assert len(pairs) == len(set(pairs)), "duplicate patchline"


def test_gl_objects_share_the_device_context(device):
    """M4L needs '---' context names; every GL object must draw into the device's one world."""
    _, _, patcher = device
    texts = [b["box"].get("text", "") for b in patcher["boxes"] if b["box"]["maxclass"] == "newobj"]
    gl = [t for t in texts if t.startswith(("jit.world", "jit.gl."))]
    # a jit.gl.node on ---av may name a sub-context (---name) that its children draw into
    contexts = {"---av"} | {m.group(1) for t in gl if t.startswith("jit.gl.node ---av")
                             for m in [re.search(r"@name (---\w+)", t)] if m}
    for t in gl:
        assert t.split()[1] in contexts if len(t.split()) > 1 else False, f"GL object without a device context: {t}"
    assert sum(t.startswith("jit.world") for t in gl) <= 1


def test_codebox_io_matches_code(device):
    _, _, patcher = device
    for b in (b["box"] for b in patcher["boxes"] if b["box"]["maxclass"] == "v8.codebox"):
        code = b["code"]
        assert f"inlets = {b['numinlets']};" in code and f"outlets = {b['numoutlets']};" in code
        assert "require(" not in code, "codebox code must not depend on files"


def test_every_object_is_known(device):
    _, _, patcher = device
    for b in (b["box"] for b in patcher["boxes"] if b["box"]["maxclass"] == "newobj" and "patcher" not in b["box"]):
        ins, outs, _ = _layout(b["text"])
        assert (b["numinlets"], b["numoutlets"]) == (ins, outs)


def test_parameters_dict_matches_live_boxes(device):
    _, _, patcher = device
    live = {b["box"]["id"]: b["box"] for b in patcher["boxes"] if b["box"].get("parameter_enable")}
    assert set(live) == set(patcher["parameters"])
    for box_id, (longname, shortname, _) in patcher["parameters"].items():
        valueof = live[box_id]["saved_attribute_attributes"]["valueof"]
        assert valueof["parameter_longname"] == longname
        assert shortname == longname, "LOM shows the short name; it must be the params.json name"


def test_parameters_are_not_driven_from_the_patch(device):
    """Messages into a live.* parameter change it (a bang flips a live.toggle) and add Live undo steps."""
    _, _, patcher = device
    params = set(patcher["parameters"])
    for line in patcher["lines"]:
        assert line["patchline"]["destination"][0] not in params, line


def test_device_view_fits_live_height(device):
    _, _, patcher = device
    for b in (b["box"] for b in patcher["boxes"] if b["box"].get("presentation")):
        x, y, w, h = b["presentation_rect"]
        assert y + h <= 169, f"{b.get('text', b['maxclass'])} below the 169 px device height"
        assert x + w <= patcher["devicewidth"]


def test_connect_rejects_missing_outlet():
    p = Patcher()
    a, b = p.obj("t b b"), p.obj("print")
    with pytest.raises(SpecError):
        p.connect(a, 2, b, 0)
    with pytest.raises(SpecError):
        p.connect(a, 0, b, 1)


def test_trigger_rejects_pd_anything():
    """Max's trigger sends 'a' as a literal symbol (Pd's anything); it once blanked the AV Render picture."""
    with pytest.raises(SpecError):
        _layout("t a b")


def test_layout_rules():
    assert _layout("t b b")[:2] == (1, 2)
    assert _layout("route open close")[:2] == (2, 3)
    assert _layout("jit.poke~ av_feat 2 0")[:2] == (3, 1)
    assert _layout("jit.world ---av @enable 1")[:2] == (1, 3)
    assert _layout("pipe 250")[:2] == (2, 1)
    assert OBJECTS["jit.displays"]["outlets"] == 1


def test_objects_json_is_from_bundled_max():
    data = json.loads((M4L / "gen" / "objects.json").read_text())
    assert data["max_version"].startswith("9.")
