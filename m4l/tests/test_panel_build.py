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
    for needed in ("route url status cost", "pcontrol", "p claude_chat"):
        assert needed in texts
    buttons = [b for b in boxes(patcher) if b["maxclass"] == "textbutton"]
    assert sorted(b["text"] for b in buttons) == ["Browser", "New chat", "Open chat", "Stop"]
    assert all(b.get("presentation") and b["presentation_rect"][1] + b["presentation_rect"][3] <= 169
               for b in buttons)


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
