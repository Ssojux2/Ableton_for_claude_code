"""The instrument guides in .claude/skills/ableton-instruments match their fixed format and the catalogs
(phase-7.md 2.2, 2.6): a guide that names a parameter the device does not have fails here."""

import json
import re
from pathlib import Path

import pytest

from ableton_cc import guides

ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / ".claude" / "skills" / "ableton-instruments"
DOCS_DIR = SKILL_DIR / "instruments"
DEVICES = ROOT / "catalog" / "devices.json"
PLUGINS_DIR = ROOT / "catalog" / "plugins"

SECTIONS = ["식별", "신호 흐름", "기능 → 파라미터", "헷갈리는 이름", "레시피", "한계"]
CONFIGURE = "Configure에 올릴 파라미터"
IDENTITY_KEYS = ("키", "종류", "버전", "출처", "확인한 날")
PARAM_CELL = re.compile(r"^(없음|`[^`|]+`(, `[^`|]+`)*)$")
NAME = re.compile(r"`([^`|]+)`")
JSON_BLOCK = re.compile(r"```json\n(.*?)\n```", re.S)

INDEX = guides.parse_index((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
ROWS = {row.slug: row for row in INDEX}


@pytest.fixture(autouse=True)
def repo_skills(monkeypatch):
    """These tests read the repo's own guides (conftest points every other test at an empty folder)."""
    monkeypatch.delenv("ABLETON_CC_SKILLS_DIR")


def sections(text):
    """[(title, body)] of the `## ` sections, in order."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def table_rows(body):
    rows = [line.strip() for line in body.splitlines() if line.strip().startswith("|")]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows[2:]]  # skip header, separator


def catalog_params(row):
    """[{name: parameter}] per catalog entry the guide must agree with (one per dumped plugin format)."""
    if row.kind == "live":
        devices = json.loads(DEVICES.read_text(encoding="utf-8"))["devices"]
        entries = [entry for entry in devices.values() if entry.get("class_name") == row.key]
        assert entries, f"{row.slug}: no device with class_name {row.key} in catalog/devices.json"
    else:
        path = PLUGINS_DIR / f"{row.slug}.json"
        assert path.is_file(), f"{row.slug}: {path} is missing (scripts/dump_plugin_catalog.py)"
        entries = list(json.loads(path.read_text(encoding="utf-8"))["formats"].values())
        assert entries, f"{row.slug}: no dumped format in {path}"
    return [{p["name"]: p for p in entry["parameters"]} for entry in entries]


def test_index_matches_the_files():
    assert INDEX, "the index table in SKILL.md is empty or does not match the row format"
    assert len({row.slug for row in INDEX}) == len(INDEX)
    assert len({row.key for row in INDEX}) == len(INDEX)
    assert {row.slug for row in INDEX} == {path.stem for path in DOCS_DIR.glob("*.md")}


def test_no_pdf_in_the_repo_folders():
    for folder in (ROOT / ".claude" / "skills", ROOT / "catalog"):
        assert not [p for p in folder.rglob("*") if p.suffix.lower() == ".pdf"]


@pytest.mark.parametrize("slug", sorted(ROWS))
def test_guide(slug):
    row = ROWS[slug]
    text = guides.guide_path(slug).read_text(encoding="utf-8")
    assert len(text) <= guides.MAX_GUIDE_CHARS
    assert text.splitlines()[0] == f"# {row.name}"

    parts = sections(text)
    expected = SECTIONS[:1] + ([CONFIGURE] if row.kind == "plugin" else []) + SECTIONS[1:]
    assert [title for title, _ in parts] == expected
    body = dict(parts)

    identity = dict(re.findall(r"^- ([^:\n]+): (.+)$", body["식별"], flags=re.M))
    assert all(key in identity for key in IDENTITY_KEYS), identity
    assert identity["키"] == f"`{row.key}`"
    assert identity["종류"] == row.kind

    catalogs = catalog_params(row)
    configure = set(NAME.findall(body.get(CONFIGURE, "")))
    rows = table_rows(body["기능 → 파라미터"])
    assert rows
    for cells in rows:
        assert len(cells) == 4, cells
        assert PARAM_CELL.match(cells[1]), cells[1]
        for name in NAME.findall(cells[1]):
            for params in catalogs:
                assert name in params, f"{slug}: no parameter {name!r}"
            if row.kind == "plugin":
                assert name in configure, f"{slug}: {name!r} is not in the Configure list"
    for name in configure:
        for params in catalogs:
            assert name in params, f"{slug}: Configure lists {name!r}, which the dump does not have"

    recipes = JSON_BLOCK.findall(body["레시피"])
    assert recipes
    for block in recipes:
        recipe = json.loads(block)
        assert isinstance(recipe, dict)
        for name, value in recipe.items():
            for params in catalogs:
                assert name in params, f"{slug}: recipe sets {name!r}, which the device does not have"
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    assert params[name]["min"] <= value <= params[name]["max"], f"{slug}: {name}={value}"


def test_lookup():
    assert guides.guide_for("Operator") == "operator"
    assert guides.guide_for("NoSuchDevice") is None
    assert guides.read_guide("OPERATOR")["text"].startswith("# Operator")
    with pytest.raises(ValueError, match="available: "):
        guides.read_guide("nope")
