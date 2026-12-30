"""AV Render / AV Send wiring (docs/design/av-1.md 3, 7: AV-1).

    uv run --python 3.11 --with pytest pytest m4l/tests
"""

import re
import sys
from pathlib import Path

import pytest

M4L = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(M4L / "gen"))

import av_common as av  # noqa: E402
import build  # noqa: E402
from maxpat import read_amxd  # noqa: E402

AV_SPECS = {"render": M4L / "spec" / "av_render.py", "send": M4L / "spec" / "av_send.py"}


def patcher(key):
    _, outputs = build.build_device(AV_SPECS[key])
    amxd = next(data for out, data in outputs.items() if out.suffix == ".amxd")
    return read_amxd(amxd)[1]["patcher"]


def boxes(p):
    return [b["box"] for b in p["boxes"]]


def texts(p):
    return [b.get("text", "") for b in boxes(p) if b["maxclass"] == "newobj"]


def feeders(p, box_id, inlet):
    by_id = {b["id"]: b for b in boxes(p)}
    return [by_id[l["patchline"]["source"][0]] for l in p["lines"]
            if l["patchline"]["destination"] == [box_id, inlet]]


@pytest.fixture(scope="module", params=sorted(AV_SPECS))
def device(request):
    return patcher(request.param)


def test_shared_matrices_declared_identically(device):
    declared = [t for t in texts(device) if re.match(r"^jit\.matrix av_\w+ \d", t)]
    assert sorted(declared) == sorted(av.MATRICES.values())


def test_every_poke_has_value_x_and_row(device):
    pokes = [b for b in boxes(device) if b.get("text", "").startswith("jit.poke~")]
    assert pokes
    for b in pokes:
        name = b["text"].split()[1]
        assert name in av.MATRICES
        for inlet in range(3):
            assert feeders(device, b["id"], inlet), (b["text"], inlet)


def test_feature_columns_unique(device):
    xs = []
    for b in boxes(device):
        if b.get("text") == "jit.poke~ av_feat 2 0":
            xs += [int(f["text"].split()[1]) for f in feeders(device, b["id"], 1)]
    assert sorted(xs) == list(range(9))


def test_fill_targets_exist(device):
    matrices = {t.split()[1] for t in texts(device) if t.startswith("jit.matrix ")}
    for t in texts(device):
        if t.startswith("jit.fill "):
            assert t.split()[1] in matrices, t


def test_render_routes_cover_scene_messages():
    p = patcher("render")
    route = next(t for t in texts(p) if t.startswith("route geox"))
    selectors = set(route.split()[1:])
    code = (M4L / "AVRender" / "js" / "scene.js").read_text()
    sent = set(re.findall(r'send\(\["(\w+)"', code))
    assert sent == selectors


def test_render_reads_master_from_last_row():
    p = patcher("render")
    assert av.MASTER_ROW == av.ROWS - 1
    assert f"sig~ {av.MASTER_ROW}" in texts(p)
    assert f"jit.spill @offset 0 {av.MASTER_ROW} @listlength {av.SPEC_BINS}" in texts(p)
    send_js = (M4L / "AVSend" / "js" / "send.js").read_text()
    assert f"var OFF_ROW = {av.OFF_ROW};" in send_js
    assert f"sig~ {av.OFF_ROW}" in texts(patcher("send"))


def test_spectrogram_gen_is_embedded():
    p = patcher("render")
    pix = next(b for b in boxes(p) if b.get("text", "").startswith("jit.gl.pix"))
    inner = pix["patcher"]
    assert inner["classnamespace"] == "jit.gen"
    kinds = [b["box"].get("text", b["box"]["maxclass"]) for b in inner["boxes"]]
    assert kinds.count("codebox") == 1 and {"in 1", "in 2", "out 1"} <= set(kinds)
    assert (pix["numinlets"], pix["numoutlets"]) == (2, 2)
    assert feeders(p, pix["id"], 0) and feeders(p, pix["id"], 1)


def test_test_pulse_reaches_audio_and_screen():
    p = patcher("render")
    by_text = {b.get("text"): b for b in boxes(p)}
    beep = next(b for b in boxes(p) if b.get("text") == "*~" and feeders(p, b["id"], 1)
                and feeders(p, b["id"], 1)[0].get("text") == "cycle~ 1000")
    sums = [l["patchline"]["destination"][0] for l in p["lines"] if l["patchline"]["source"] == [beep["id"], 0]]
    assert len(sums) == 2
    assert by_text["metro 1000"]
    assert any(b.get("text") == "flash" for b in boxes(p) if b["maxclass"] == "message")


def test_post_pass_wiring():
    """scene node -> [t l b] -> post pix (trails texture first) -> fullscreen plane + trails texture."""
    p = patcher("render")
    by_id = {b["id"]: b for b in boxes(p)}
    node = next(b for b in boxes(p) if b.get("text", "").startswith("jit.gl.node ---av @name ---scene @capture 1"))
    order = next(by_id[l["patchline"]["destination"][0]] for l in p["lines"]
                 if l["patchline"]["source"] == [node["id"], 0])
    assert order["text"] == "t l b"
    post = next(b for b in boxes(p) if b.get("text") == "jit.gl.pix ---av")
    assert any("hue_rot" in x["box"].get("code", "") for x in post["patcher"]["boxes"])
    # left inlet: the scene texture (via t l b) and the per-frame parameters from scene.js (route post)
    assert sorted(f["text"].split()[0] for f in feeders(p, post["id"], 0)) == ["route", "t"]
    assert feeders(p, post["id"], 1)[0]["text"] == "jit.gl.texture ---av"
    outs = {by_id[l["patchline"]["destination"][0]]["text"].split(" @")[0] for l in p["lines"]
            if l["patchline"]["source"] == [post["id"], 0]}
    assert outs == {"jit.gl.videoplane ---av", "jit.gl.texture ---av"}
    drawn = [t for t in texts(p) if t.startswith("jit.gl.") and t.split()[1] == "---scene"]
    assert len(drawn) == 4  # scope mesh, bars mesh, torus, spectrogram plane
