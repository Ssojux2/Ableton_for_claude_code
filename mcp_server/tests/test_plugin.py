"""The repo root as the Claude Code plugin `ableton-cc` (docs/design/plugin.md). Reads files only: no CLI, no Live."""

import json
import re
import subprocess
import tomllib
from pathlib import Path

from ableton_cc.tools import TOOLS

REPO = Path(__file__).resolve().parents[2]


def read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


MANIFEST = json.loads(read(".claude-plugin/plugin.json"))
SETTINGS = json.loads(read(".claude/settings.json"))
PYPROJECT = tomllib.loads(read("mcp_server/pyproject.toml"))
(SERVER,) = MANIFEST["mcpServers"]
PLUGIN_PREFIX = f"mcp__plugin_{MANIFEST['name']}_{SERVER}__"
PROJECT_PREFIX = "mcp__ableton__"
READ_ONLY = {PLUGIN_PREFIX + name for name, spec in TOOLS.items() if spec.read_only}
PROJECT_SKILLS = {"ableton-compose", "ableton-instruments", "ableton-mix", "ableton-sound-design", "arrange-song",
                  "beat-sketch", "mix-check"}

REPO_SLUG = "Ssojux2/Ableton_for_claude_code"
REPO_URL = f"https://github.com/{REPO_SLUG}"  # the only address the READMEs may name
DONATE_URL = "https://www.buymeacoffee.com/ssojux2"  # the Support section of each README
# The Demo section of each README: a GitHub attachment, which GitHub turns into a video player.
DEMO_URL = "https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c"
READMES = {"README.md": "**English**", "README.ko.md": "**한국어**", "README.ja.md": "**日本語**"}

AUDITOR = "agents/session-auditor.md"
SED = (
    "run from the repo root: sed 's/mcp__ableton__/mcp__plugin_ableton-cc_ableton__/g' "
    ".claude/agents/session-auditor.md > agents/session-auditor.md"
)
RESERVED_MARKETPLACES = {
    "claude-plugins-official", "claude-code-plugins", "claude-code-marketplace", "anthropic-plugins",
    "anthropic-marketplace", "agent-skills", "inline", "builtin", "skills-dir", "synced",
}


def frontmatter(text: str) -> tuple[list[str], str]:
    """(frontmatter lines, body) of a markdown file that starts with a `---` block."""
    start, head, body = text.split("---\n", 2)
    assert start == ""
    return head.splitlines(), body


def skill_names(folder: str) -> set[str]:
    return {path.parent.name for path in (REPO / folder).glob("*/SKILL.md")}


def hook_group() -> dict:
    """The single PreToolUse matcher group."""
    (group,) = json.loads(read("hooks/hooks.json"))["hooks"]["PreToolUse"]
    return group


def test_manifest_shape():
    assert MANIFEST["name"] == "ableton-cc"
    assert set(MANIFEST) == {"name", "version", "description", "author", "license", "skills", "agents", "mcpServers"}
    assert set(MANIFEST["author"]) == {"name"}
    assert MANIFEST["license"] == "MIT"
    assert read("LICENSE").startswith("MIT License\n")
    assert SERVER == "ableton"
    assert MANIFEST["mcpServers"]["ableton"] == {
        "command": "uv",
        "args": ["run", "--directory", "${CLAUDE_PLUGIN_ROOT}/mcp_server", "ableton-cc-mcp"],
    }
    assert "ableton-cc-mcp" in PYPROJECT["project"]["scripts"]


def test_manifest_paths_exist():
    for rel in [MANIFEST["skills"], *MANIFEST["agents"]]:
        assert rel.startswith("./"), rel
        assert ".." not in rel, rel
        assert (REPO / rel).resolve().is_relative_to(REPO), rel
    assert (REPO / MANIFEST["skills"]).is_dir()
    for rel in MANIFEST["agents"]:
        assert rel.endswith(".md") and (REPO / rel).is_file(), rel


def test_version_matches_server():
    assert MANIFEST["version"] == PYPROJECT["project"]["version"]


def test_skills():
    project, plugin = skill_names(".claude/skills"), skill_names("skills")
    assert project == PROJECT_SKILLS
    assert plugin == {"setup"}
    assert not project & plugin
    assert MANIFEST["skills"] == "./.claude/skills/"


def test_setup_skill():
    head, body = frontmatter(read("skills/setup/SKILL.md"))
    assert "name: setup" in head
    assert "disable-model-invocation: true" in head
    assert not any(line.startswith("allowed-tools") for line in head)
    for text in ('bash "${CLAUDE_PLUGIN_ROOT}/scripts/install.sh"', "--copy", "bridge_status"):
        assert text in body, text
    for script in ("scripts/install.sh", "scripts/live_log.sh"):
        assert (REPO / script).is_file(), script


def test_only_auditor_ships():
    assert MANIFEST["agents"] == ["./agents/session-auditor.md"]
    assert [path.relative_to(REPO).as_posix() for path in (REPO / "agents").rglob("*.md")] == [AUDITOR]


def test_auditor_is_a_copy():
    copy = read(AUDITOR)
    assert copy == read(".claude/agents/session-auditor.md").replace(PROJECT_PREFIX, PLUGIN_PREFIX), SED
    assert PROJECT_PREFIX not in copy, SED
    (tools,) = [line.removeprefix("tools:") for line in frontmatter(copy)[0] if line.startswith("tools:")]
    assert {name.strip() for name in tools.split(",")} == READ_ONLY, SED


def test_hook_tools_match_settings_ask():
    config = json.loads(read("hooks/hooks.json"))
    assert set(config) == {"description", "hooks"}
    assert set(config["hooks"]) == {"PreToolUse"}
    matcher = hook_group()["matcher"]
    # Only these characters: the matcher is then a list of exact names, not a regex.
    assert re.fullmatch(r"[A-Za-z0-9_|-]+", matcher)
    names = matcher.split("|")
    assert len(names) == len(set(names))
    assert set(names) == {rule.replace(PROJECT_PREFIX, PLUGIN_PREFIX) for rule in SETTINGS["permissions"]["ask"]}


def test_hook_command_prints_ask():
    (handler,) = hook_group()["hooks"]
    assert handler["type"] == "command"
    assert "args" not in handler
    assert handler["onFailure"] == "block"
    assert handler["timeout"] <= 10
    command = handler["command"]
    for text in ("${", "jq", "python"):
        assert text not in command, text

    result = subprocess.run(["sh", "-c", command], input="", capture_output=True, text=True, timeout=5)
    assert (result.returncode, result.stderr) == (0, "")
    output = json.loads(result.stdout)
    assert set(output) == {"hookSpecificOutput"}
    decision = output["hookSpecificOutput"]
    assert set(decision) == {"hookEventName", "permissionDecision", "permissionDecisionReason"}
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "ask"
    reason = decision["permissionDecisionReason"]
    assert isinstance(reason, str) and reason.strip()


def test_tool_names_fit():
    longest = max((PLUGIN_PREFIX + name for name in TOOLS), key=len)
    assert len(longest) <= 64, longest


def test_marketplace():
    market = json.loads(read(".claude-plugin/marketplace.json"))
    assert market["name"] == "ableton-cc"
    assert market["name"] not in RESERVED_MARKETPLACES
    assert not market["name"].startswith(("claude", "anthropic"))
    assert set(market["owner"]) == {"name"}
    assert market["description"]
    (entry,) = market["plugins"]
    assert entry == {"name": MANIFEST["name"], "source": "./", "description": MANIFEST["description"]}


def fenced(text: str) -> list[tuple[str, str]]:
    """(info string, body) of every fenced code block."""
    return re.findall(r"^```(\w*)\n(.*?)^```$", text, re.S | re.M)


def test_readme():
    readme = read("README.md")
    blocks = fenced(readme)
    settings = json.loads(next(body for lang, body in blocks if lang == "json" and '"permissions"' in body))
    assert set(settings["permissions"]["allow"]) == READ_ONLY
    folder = REPO_SLUG.split("/")[1]
    for text in (
        f"git clone {REPO_URL}.git",
        f"claude plugin marketplace add ./{folder}",
        f"claude plugin marketplace add {REPO_SLUG}",
        "claude plugin install ableton-cc@ableton-cc",
        "/ableton-cc:setup",
        f"bash ./{folder}/scripts/install.sh --uninstall",
        "claude plugin validate .",
    ):
        assert any(text in body for _, body in blocks), text
    for rel in (*READMES, ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        text = read(rel).replace("ableton-cc@ableton-cc", "").replace(REPO_URL, "").replace(DONATE_URL, "").replace(DEMO_URL, "")
        assert not re.search(r"[A-Za-z0-9.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.]+", text), rel
        assert "github.com" not in text and "http" not in text, rel


def test_readme_translations():
    """The three READMEs carry the same commands and settings, and link to each other."""
    assert (REPO / "assets/donate-qr.png").read_bytes().startswith(b"\x89PNG")
    assert (REPO / "assets/demo.mp4").read_bytes()[4:8] == b"ftyp"
    english = read("README.md")
    for rel, own in READMES.items():
        text = read(rel)
        assert fenced(text) == fenced(english), rel
        assert len(re.findall(r"^#{2,3} ", text, re.M)) == len(re.findall(r"^#{2,3} ", english, re.M)), rel
        assert f"]({DONATE_URL})" in text and "](assets/donate-qr.png)" in text, rel
        # the address must stand alone on its line, or GitHub shows a link and no player
        assert f"\n\n{DEMO_URL}\n\n" in text and "](assets/demo.mp4)" in text, rel
        switcher = text.splitlines()[2]
        assert own in switcher, rel
        for other in READMES:
            assert (f"]({other})" in switcher) == (other != rel), (rel, other)
