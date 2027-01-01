"""Claude Panel device structure (docs/design/phase-5.md 6.3).

    uv run --python 3.11 --with pytest pytest m4l/tests
"""

import json
import sys
from pathlib import Path

M4L = Path(__file__).resolve().parent.parent
REPO = M4L.parent
sys.path.insert(0, str(M4L / "gen"))

import build  # noqa: E402
from maxpat import read_amxd  # noqa: E402

SPEC = M4L / "spec" / "claude_panel.py"


def panel():
    _, outputs = build.build_device(SPEC)
    amxd = next(data for out, data in outputs.items() if out.suffix == ".amxd")
    kind, patch = read_amxd(amxd)
    return kind, patch["patcher"]


def boxes(patcher):
    return [b["box"] for b in patcher["boxes"]]


def check_lines(patcher):
    by_id = {b["id"]: b for b in boxes(patcher)}
    for line in patcher["lines"]:
        (src, outlet), (dst, inlet) = line["patchline"]["source"], line["patchline"]["destination"]
        assert 0 <= outlet < by_id[src]["numoutlets"]
        assert 0 <= inlet < by_id[dst]["numinlets"]


def test_panel_device_structure():
    kind, patcher = panel()
    assert kind == "audio_effect"
    assert patcher["parameters"] == {}
    texts = [b.get("text", "") for b in boxes(patcher)]
    assert sum(t.startswith("node.script agent.js") for t in texts) == 1
    for needed in ("route url status cost update restart", "pcontrol", "p claude_chat"):
        assert needed in texts
    buttons = [b for b in boxes(patcher) if b["maxclass"] == "textbutton"]
    assert sorted(b["text"] for b in buttons) == ["Browser", "New chat", "Open chat", "Stop", "Update"]
    assert all(b.get("presentation") and b["presentation_rect"][1] + b["presentation_rect"][3] <= 169
               for b in buttons)
    top = {b["text"]: b["presentation_rect"][1] for b in buttons}
    assert all(top["Update"] > y for text, y in top.items() if text != "Update")


def one(patcher, text, maxclass=None):
    (box,) = [b for b in boxes(patcher) if b.get("text") == text and maxclass in (None, b["maxclass"])]
    return box


def targets(patcher, box, outlet=0):
    """Boxes that `outlet` of `box` is connected to."""
    by_id = {b["id"]: b for b in boxes(patcher)}
    return [by_id[line["patchline"]["destination"][0]] for line in patcher["lines"]
            if line["patchline"]["source"] == [box["id"], outlet]]


def test_update_button_and_line():
    _, patcher = panel()
    node = one(patcher, "node.script agent.js @watch 0")
    (message,) = targets(patcher, one(patcher, "Update", "textbutton"))
    assert (message["maxclass"], message["text"]) == ("message", "update")
    assert targets(patcher, message) == [node]
    (prepend,) = targets(patcher, one(patcher, "route url status cost update restart"), 3)
    assert prepend["text"] == "prepend set"
    (line,) = targets(patcher, prepend)
    assert line["maxclass"] == "comment" and line["text"].startswith("version")
    x, y, width, height = line["presentation_rect"]
    assert x + width <= 300 and y + height <= 169


def test_restart_path():
    """restart -> script stop at once, script start 3 s later, through the one `script start` message."""
    _, patcher = panel()
    node = one(patcher, "node.script agent.js @watch 0")
    (trigger,) = targets(patcher, one(patcher, "route url status cost update restart"), 4)
    assert trigger["text"] == "t b b"
    (stop,) = targets(patcher, trigger, 1)
    assert (stop["maxclass"], stop["text"]) == ("message", "script stop")
    assert targets(patcher, stop) == [node]
    (delay,) = targets(patcher, trigger, 0)
    assert delay["text"] == "delay 3000"
    start = one(patcher, "script start", "message")
    assert targets(patcher, delay) == [start]
    assert targets(patcher, one(patcher, "delay 500")) == [start]
    assert targets(patcher, start) == [node]


def test_nothing_else_can_press_update():
    """The model sets device parameters and sends to [receive claude.*]: the patch has neither."""
    _, patcher = panel()
    assert patcher["parameters"] == {}
    inner = one(patcher, "p claude_chat")["patcher"]
    for box in boxes(patcher) + boxes(inner):
        assert not box["maxclass"].startswith("live."), box
        text = box.get("text", "")
        assert text != "r" and not text.startswith(("r ", "receive", "udpreceive")), text
    sources = {line["patchline"]["source"][0] for line in patcher["lines"]
               if line["patchline"]["destination"][0] == one(patcher, "update", "message")["id"]}
    assert sources == {one(patcher, "Update", "textbutton")["id"]}


def test_chat_subpatcher():
    _, patcher = panel()
    chat = next(b for b in boxes(patcher) if b.get("text") == "p claude_chat")
    inner = chat["patcher"]
    classes = [b["maxclass"] for b in boxes(inner)]
    assert classes.count("inlet") == 1 and classes.count("jweb") == 1
    assert chat["numinlets"] == 1 and chat["numoutlets"] == 0
    # js/fit.js resizes the jweb by its varname to the window, which opens at the jweb size
    web = next(b for b in boxes(inner) if b["maxclass"] == "jweb")
    fit = [b for b in boxes(inner) if b["maxclass"] == "v8.codebox"]
    assert len(fit) == 1 and 'getnamed("chat")' in fit[0]["code"]
    assert web["varname"] == "chat"
    assert inner["rect"][2:] == web["presentation_rect"][2:] and inner["toolbarvisible"] == 0
    check_lines(inner)
    check_lines(patcher)


def test_policy_matches_settings_ask():
    """The panel's confirm list mirrors the Claude Code ask list (mcp_server tests pin it to TOOLS)."""
    policy = json.loads((M4L / "ClaudePanel" / "policy.json").read_text())
    settings = json.loads((REPO / ".claude" / "settings.json").read_text())
    ask = {name.removeprefix("mcp__ableton__") for name in settings["permissions"]["ask"]}
    assert set(policy["confirm"]) == ask
