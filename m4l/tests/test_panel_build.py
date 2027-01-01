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
ROUTE = "route url status cost update restart state label"
WIDTH, HEIGHT = 300, 169  # the device view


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
    for needed in (ROUTE, "pcontrol", "p claude_chat"):
        assert needed in texts
    buttons = [b for b in boxes(patcher) if b["maxclass"] == "textbutton"]
    assert sorted(b["text"] for b in buttons) == ["Browser", "New chat", "Open chat", "Stop", "Update"]
    assert all(b.get("presentation") for b in buttons)
    # Update is below the separator, the buttons pressed all the time are above it
    (separator,) = [b for b in boxes(patcher) if b["maxclass"] == "live.line"]
    line = separator["presentation_rect"][1]
    for b in buttons:
        _, y, _, height = b["presentation_rect"]
        assert y > line if b["text"] == "Update" else y + height < line, b["text"]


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
    (prepend,) = targets(patcher, one(patcher, ROUTE), 3)
    assert prepend["text"] == "prepend set"
    (line,) = targets(patcher, prepend)
    assert line["maxclass"] == "comment" and line["text"].startswith("version")
    assert line["presentation"] == 1


def shown(patcher):
    return [b for b in boxes(patcher) if b.get("presentation")]


def test_device_view_layout():
    """Everything fits in the device view and nothing in the foreground overlaps."""
    _, patcher = panel()
    assert patcher["devicewidth"] == WIDTH and patcher["openinpresentation"] == 1
    assert len(shown(patcher)) == 17
    for b in shown(patcher):
        x, y, width, height = b["presentation_rect"]
        assert x >= 0 and y >= 0 and x + width <= WIDTH and y + height <= HEIGHT, b
    front = [b for b in shown(patcher) if not b.get("background")]
    for i, a in enumerate(front):
        ax, ay, aw, ah = a["presentation_rect"]
        for b in front[i + 1:]:
            bx, by, bw, bh = b["presentation_rect"]
            assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, (a, b)


def test_background_layer():
    """The display and the button fills are behind everything; the dot is not, it sits on the display."""
    _, patcher = panel()
    panels = [b for b in boxes(patcher) if b["maxclass"] == "panel"]
    assert all(b["ignoreclick"] == 1 and b["border"] == 0 and b["mode"] == 0 for b in panels)
    back = [b for b in boxes(patcher) if b.get("background")]
    assert all(b["maxclass"] == "panel" for b in back)
    fills = [b["presentation_rect"] for b in boxes(patcher) if b["maxclass"] == "textbutton"]
    assert sorted(b["presentation_rect"] for b in back) == sorted([[8, 8, 284, 56], *fills])
    (dot,) = [b for b in panels if b not in back]
    assert dot["presentation_rect"] == [16, 17, 8, 8] and dot["shape"] == 1


def test_buttons_are_flat():
    """textbutton shades an opaque bgcolor, so its own fill is transparent and the panel behind it has the colour."""
    _, patcher = panel()
    fills = {tuple(b["presentation_rect"]): b["saved_attribute_attributes"]["bgfillcolor"]["expression"]
             for b in boxes(patcher) if b["maxclass"] == "panel" and b.get("background")}
    for b in boxes(patcher):
        if b["maxclass"] == "textbutton":
            assert b["bgcolor"] == [0, 0, 0, 0] and "bgcolor" not in b["saved_attribute_attributes"]
            # amber is for the primary button only, in every state
            amber = json.dumps(b).count("live_control_selection")
            primary = b["text"] == "Open chat"
            assert (amber > 0) == primary
            assert fills[tuple(b["presentation_rect"])] == (
                "themecolor.live_control_selection" if primary else "themecolor.live_control_bg")


def test_separator():
    _, patcher = panel()
    (line,) = [b for b in boxes(patcher) if b["maxclass"] == "live.line"]
    assert line["presentation_rect"] == [8, 130, 284, 5] and line["border"] == 1
    assert (line["justification"], line["orientation"]) == (1, 1)


def test_theme_colors():
    """Each themed colour has an expression and a static fallback; only the dot has a static colour alone."""
    _, patcher = panel()
    for b in shown(patcher):
        themed = b.get("saved_attribute_attributes", {})
        if b["presentation_rect"] == [16, 17, 8, 8]:
            assert not themed
            continue
        for attr, value in themed.items():
            assert list(value) == ["expression"] and value["expression"].startswith("themecolor.live_"), (attr, value)
            # Max's own patchers keep the static fill of a panel in bgcolor
            static = b["bgcolor" if b["maxclass"] == "panel" else attr]
            assert len(static) == 4 and all(0 <= v <= 1 for v in static), (attr, static)
        assert set(themed) == {
            "panel": {"bgfillcolor"},
            "comment": {"textcolor"},
            "live.line": {"linecolor"},
            "textbutton": {"bgoncolor", "textcolor", "textoncolor", "textovercolor"},
        }[b["maxclass"]]
        if b["maxclass"] == "textbutton":
            assert b["usebgoncolor"] == 1 and b["usetextovercolor"] == 1
            assert b["legacytextcolor"] == 1  # textcolor is the colour of the text when not pressed


def test_state_dot_and_label():
    _, patcher = panel()
    route = one(patcher, ROUTE)
    (select,) = targets(patcher, route, 5)
    ids = select["text"].split()[1:]
    assert select["text"].split()[0] == "sel" and ids == ["ready", "busy", "wait", "error"]
    colors = []
    for outlet in range(len(ids)):
        (message,) = targets(patcher, select, outlet)
        name, *rgba = message["text"].split()
        assert message["maxclass"] == "message" and name == "bgfillcolor" and len(rgba) == 4
        colors.append([float(v) for v in rgba])
        (dot,) = targets(patcher, message)
        assert dot["maxclass"] == "panel" and dot["presentation_rect"] == [16, 17, 8, 8]
    assert len({tuple(c) for c in colors}) == 4
    assert dot["bgcolor"] == colors[ids.index("wait")]
    for outlet, y, x in ((6, 12, 30), (1, 36, 16)):  # label, detail line
        (prepend,) = targets(patcher, route, outlet)
        assert prepend["text"] == "prepend set"
        (comment,) = targets(patcher, prepend)
        assert comment["maxclass"] == "comment" and comment["presentation_rect"][:2] == [x, y]


def test_cost_line():
    _, patcher = panel()
    (fmt,) = targets(patcher, one(patcher, ROUTE), 2)
    assert fmt["text"] == "sprintf symout turn %.2f · session %.2f USD" and fmt["numinlets"] == 2
    (prepend,) = targets(patcher, fmt)
    (cost,) = targets(patcher, prepend)
    assert cost["text"] == "turn 0.00 · session 0.00 USD" and cost["textjustification"] == 2
    assert cost["saved_attribute_attributes"]["textcolor"]["expression"] == "themecolor.live_lcd_title"
    assert not any("$" in b.get("text", "") for b in boxes(patcher))


def test_restart_path():
    """restart -> script stop at once, script start 3 s later, through the one `script start` message."""
    _, patcher = panel()
    node = one(patcher, "node.script agent.js @watch 0")
    (trigger,) = targets(patcher, one(patcher, ROUTE), 4)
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
        # live.line only draws a line; every other live.* UI object is or can be a Live parameter
        assert not box["maxclass"].startswith("live.") or box["maxclass"] == "live.line", box
        # a textbutton can be turned into a Live parameter too
        assert not box.get("parameter_enable") and "valueof" not in box.get("saved_attribute_attributes", {}), box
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
