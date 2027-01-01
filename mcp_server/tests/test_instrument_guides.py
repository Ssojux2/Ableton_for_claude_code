"""The device guides in .claude/skills/ableton-instruments match their fixed format and the catalogs
(phase-7.md 2.2, phase-7-device-guides.md 3, 6.1): a guide that names a parameter the device does not have
fails here."""

import json
import math
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from ableton_cc import guides, server  # noqa: F401 - server registers the tools, which fills PARAM_NAMES
from ableton_cc.tools import TOOLS
from ableton_cc.tools._common import PARAM_NAMES

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from smoke_guides import indexes_in, renamed_indexes  # noqa: E402 - one reading of the indexes in the table

# Every row of INDEX.md has its document. Set it to False while the guides of new rows are being written: a missing
# document is then an expected failure.
COMPLETE = True

ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / ".claude" / "skills" / "ableton-instruments"
DEVICES = ROOT / "catalog" / "devices.json"
PLUGINS_DIR = ROOT / "catalog" / "plugins"
RENAMES = ROOT / "docs" / "api-findings.md"

CONFIGURE = "Configure에 올릴 파라미터"
PARAMETERS = "기능 → 파라미터"
INSTRUMENT = ["식별", "신호 흐름", PARAMETERS, "헷갈리는 이름", "레시피", "한계"]
EFFECT = ["식별", "쓰임새", *INSTRUMENT[1:]]
STRUCTURE = ["식별", "쓰임새", "구조", "도구로 하는 일", PARAMETERS, "헷갈리는 이름", "절차", "한계"]
STRUCTURE_KEYS = {"InstrumentGroupDevice", "DrumGroupDevice", "AudioEffectGroupDevice", "MidiEffectGroupDevice",
                  "ProxyInstrumentDevice", "ProxyAudioEffectDevice"}
IDENTITY_KEYS = ("키", "종류", "버전", "출처", "확인한 날")
USAGE_KEYS = ["쓰는 곳", "놓는 자리", "레벨", "Dry/Wet"]
GROUP_LABELS = {"악기": "instrument", "오디오 이펙트": "audio_effect", "MIDI 이펙트": "midi_effect"}
OLD_NAMES = "Live 12.4.6까지의 이름"

# {slug: {parameter name: reason}}: names that cannot be written in a table cell (empty, with ` or |).
UNWRITABLE: dict[str, dict[str, str]] = {}

PARAM_CELL = re.compile(r"^(없음|`[^`|]+`(, `[^`|]+`)*)$")
NAME = re.compile(r"`([^`|]+)`")
JSON_BLOCK = re.compile(r"```json\n(.*?)\n```", re.S)
LIST_LINE = re.compile(r"^- ([^:\n]+): (.+)$", re.M)
OLD_NAME_LINE = re.compile(r"^- `([^`]+)` → `([^`]+)`$", re.M)
RENAME_ROW = re.compile(r"^\| ([^|`]+) \| `([^`]+)` \| `([^`]+)` \|$", re.M)
FOLLOWS_ROW = re.compile(r"^\| ([^|`]+) \| `[^`]+` \(\d+\) \| [^|]+ \| (\d+ `.+`) \|$", re.M)
EXCLUDED_ROW = re.compile(r"^\| `([^`]+)` \| ([^|]+) \|$", re.M)

INDEX_TEXT = (SKILL_DIR / guides.INDEX_FILE).read_text(encoding="utf-8")
INDEX = guides.parse_index(INDEX_TEXT)
EXCLUDED = dict(EXCLUDED_ROW.findall(INDEX_TEXT.partition("## 제외")[2]))
ROWS = {row.slug: row for row in INDEX}
CATALOG = json.loads(DEVICES.read_text(encoding="utf-8"))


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


def expected_sections(row):
    if row.key in STRUCTURE_KEYS:
        return STRUCTURE
    shape = INSTRUMENT if row.group == "instrument" else EFFECT
    return shape[:1] + [CONFIGURE] + shape[1:] if row.kind == "plugin" else shape


def catalog_entry(row):
    """The device's entry in catalog/devices.json, or None for a plugin or hardware row."""
    if row.kind not in ("live", "m4l"):
        return None
    assert row.name in CATALOG["devices"], f"{row.slug}: {row.name!r} is not in catalog/devices.json"
    return CATALOG["devices"][row.name]


def parameter_lists(row):
    """The parameter list of each catalog entry the guide must agree with (one per dumped plugin format)."""
    entry = catalog_entry(row)
    if entry:
        return [entry["parameters"]]
    path = PLUGINS_DIR / f"{row.slug}.json"
    assert path.is_file(), f"{row.slug}: {path} is missing (scripts/dump_plugin_catalog.py)"
    entries = list(json.loads(path.read_text(encoding="utf-8"))["formats"].values())
    assert entries, f"{row.slug}: no dumped format in {path}"
    return [entry["parameters"] for entry in entries]


def by_name(parameters):
    """{name: parameter}; of several with one name the first, as the bridge resolves it."""
    out = {}
    for p in parameters:
        out.setdefault(p["name"], p)
    return out


NOTE_NAME = re.compile(r"^[A-G][#♯b♭]?-?\d+$", re.I)
UNIT = re.compile(r"\d\s*([a-z%°]+)", re.I)
UNITS = {"khz": "hz", "ms": "s", "sec": "s"}


def units(text):
    return {UNITS.get(unit.lower(), unit.lower()) for unit in UNIT.findall(text)}


def check_display(bridge, label, parameter, text):
    """`text` is something the bridge can find on this parameter's display, inside its range."""
    shown = [sample for _, sample in parameter["samples"]]
    if parameter["quantized"]:
        steps = SimpleNamespace(name=parameter["name"], is_quantized=True, value_items=parameter["items"],
                                min=parameter["min"], max=parameter["max"],
                                str_for_value=lambda raw: shown[int(raw - parameter["min"])])
        got = shown[int(bridge.value_from_spec(steps, {"text": text}) - parameter["min"])]
        number = bridge.display_number(text)
        assert bridge.norm_name(got).startswith(bridge.norm_name(text)) or (
            number is not None and number == bridge.display_number(got)), f"{label}: {text!r} gives {got!r}"
        return
    assert not any(NOTE_NAME.match(t.strip()) for t in [text, *shown]), (
        f"{label}: the bridge reads only the octave of a note name; write the raw number")
    number = bridge.display_number(text)
    numbers = [n for n in map(bridge.display_number, shown) if n is not None]
    assert number is not None and numbers, f"{label}: no number in {text!r} or on the display {shown}"
    assert numbers[0] != numbers[-1] and numbers in (sorted(numbers), sorted(numbers, reverse=True)), (
        f"{label}: the display {shown} does not read as a scale; write the raw number or norm")
    assert min(numbers) <= number <= max(numbers), f"{label}: {text!r} is outside {shown[0]} .. {shown[-1]}"
    assert units(text) <= set().union(*map(units, shown)), f"{label}: the unit of {text!r}; the display is {shown}"


def check_value(bridge, label, parameter, value):
    """A recipe value is one set_device would accept and read as meant, as far as the catalog can tell."""
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        assert parameter["min"] <= value <= parameter["max"], f"{label}={value}"
        return
    assert isinstance(value, dict) and len(value) == 1, f"{label}: {value}"
    (form, arg), = value.items()
    assert form in ("text", "db", "norm", "item", "default"), f"{label}: {value}"
    if form == "item":
        assert parameter["quantized"], f"{label}: not a stepped parameter, `item` is refused"
        assert arg in parameter["items"], f"{label}: no item {arg!r}"
    elif form == "norm":
        assert 0 <= arg <= 1, f"{label}: {value}"
    elif form == "text":
        assert isinstance(arg, str), f"{label}: {value}"
        check_display(bridge, label, parameter, arg)
    elif form == "db":
        assert isinstance(arg, (int, float)) and math.isfinite(arg), f"{label}: {value}"
        check_display(bridge, label, parameter, f"{arg} dB")


def check_params(bridge, label, params, lists):
    """The `params` of a set_device call, against every catalog entry of the device."""
    assert isinstance(params, dict) and params, label
    for key, value in params.items():
        for parameters in lists:
            if key.isdigit():  # an index, for a name the device has more than once
                parameter = {p["i"]: p for p in parameters}.get(int(key))
            else:
                parameter = by_name(parameters).get(key)
            assert parameter, f"{label} sets {key!r}, which the device does not have"
            check_value(bridge, f"{label}: {key}", parameter, value)


def check_indexes(slug, rows, parameters):
    """A row that gives indexes gives the ones of its own parameters, all of them."""
    for cells in rows:
        written = indexes_in(" | ".join(cells))
        at = {p["i"] for p in parameters if p["name"] in NAME.findall(cells[1])}
        assert not written or written == at, f"{slug}: {cells[1]} is at {sorted(at)}, its row says {sorted(written)}"


def check_recipes(bridge, slug, blocks, lists, renamed=()):
    """renamed: names that change with another parameter. By name the value can land on another parameter."""
    settable = any(p["name"] != "Device On" for parameters in lists for p in parameters)
    assert bool(blocks) == settable, f"{slug}: {len(blocks)} recipes"
    for block in blocks:
        params = json.loads(block)
        assert not set(params) & set(renamed), f"{slug}: use the index for {set(params) & set(renamed)}"
        check_params(bridge, f"{slug}: recipe", params, lists)


def check_coverage(row, rows, parameters, limits):
    """Every parameter of a Live or M4L device is in the table, by name and, for a repeated name, by index."""
    named = {name for cells in rows for name in NAME.findall(cells[1])}
    names = {p["name"] for p in parameters} - {"Device On"}
    unwritable = UNWRITABLE.get(row.slug, {})
    missing = sorted(names - named - set(unwritable))
    assert not missing, f"{row.slug}: the table does not have {missing}"
    for name in sorted(names):
        at = [p["i"] for p in parameters if p["name"] == name]
        if name in unwritable:
            assert set(at) <= indexes_in(limits), f"{row.slug}: no index of {name!r} {at} in the limits"
        elif len(at) > 1 and name in named:
            text = " ".join(" | ".join(cells) for cells in rows if name in NAME.findall(cells[1]))
            assert set(at) <= indexes_in(text), f"{row.slug}: {name!r} is at {at}; write 인덱스 {at[0]}, ... in its row"


def check_old_names(row, text, confusing, parameters):
    """A device whose names changed in 12.4.17 lists every old name, as in docs/api-findings.md."""
    renamed = {(old, new) for device, old, new in RENAME_ROW.findall(RENAMES.read_text(encoding="utf-8"))
               if device == row.name}
    before, heading, listed = confusing.partition(OLD_NAMES)
    assert bool(heading) == bool(renamed), f"{row.slug}: {len(renamed)} renamed parameters in docs/api-findings.md"
    assert set(OLD_NAME_LINE.findall(listed)) == renamed
    names = {p["name"] for p in parameters}
    for old, new in renamed:
        assert new in names and old not in names, f"{row.slug}: {old!r} -> {new!r}"
    rest = text.replace(heading + listed, "") if heading else text
    assert not {old for old, _ in renamed} & set(NAME.findall(rest)), f"{row.slug}: an old name is still in use"


def device_of_op(ops, ref):
    """The catalog entry of the device that "$N.path" names: the one op N of the same batch put in."""
    match = re.match(r"^\$(\d+)\.(?:loaded\.)?path$", ref)
    assert match, f"set_device on {ref!r}: name a device of the same batch"
    params = ops[int(match[1])]["params"]
    return CATALOG["devices"][params["name"] if "name" in params else params["name_path"][-1]]


def check_structure(bridge, slug, body):
    rows = table_rows(body["도구로 하는 일"])
    assert rows
    for cells in rows:
        assert len(cells) == 3, cells
        assert PARAM_CELL.match(cells[1]), cells[1]
        unknown = set(NAME.findall(cells[1])) - set(TOOLS)
        assert not unknown, f"{slug}: no tool {unknown}"
    blocks = JSON_BLOCK.findall(body["절차"])
    assert blocks
    for block in blocks:
        ops = json.loads(block)
        assert isinstance(ops, list) and ops
        for op in ops:
            assert op["tool"] in TOOLS and TOOLS[op["tool"]].batchable, f"{slug}: {op['tool']} in a batch"
            assert isinstance(op["params"], dict)
            assert set(op["params"]) <= PARAM_NAMES[op["tool"]], f"{slug}: {op}"
            if op["tool"] == "set_device" and "params" in op["params"]:
                entry = device_of_op(ops, op["params"]["device"])
                check_params(bridge, f"{slug}: {entry['name']}", op["params"]["params"], [entry["parameters"]])


# ------------------------------------------------------------------ the index


def test_index_rows():
    assert INDEX, "the index table in INDEX.md is empty or does not match the row format"
    rows = [line for line in INDEX_TEXT.partition("## 제외")[0].splitlines() if line.startswith("| `")]
    assert len(rows) == len(INDEX), "a row of INDEX.md does not match the format"
    assert len({row.slug for row in INDEX}) == len(INDEX)
    assert len({row.key for row in INDEX}) == len(INDEX)


def test_every_document_is_in_the_index():
    expected = {guides.guide_path(row) for row in INDEX}
    found = {path for folder in guides.FOLDERS.values() for path in (SKILL_DIR / folder).glob("*.md")}
    assert found <= expected, f"not in INDEX.md, or in the wrong folder: {sorted(p.name for p in found - expected)}"


@pytest.mark.xfail(not COMPLETE, reason="the guides are being written (COMPLETE is False)", strict=True)
def test_every_row_has_a_document():
    missing = [row.slug for row in INDEX if not guides.guide_path(row).is_file()]
    assert not missing


@pytest.mark.parametrize("slug", sorted(ROWS))
def test_index_matches_the_catalog(slug):
    row = ROWS[slug]
    entry = catalog_entry(row)
    if entry is None:
        return
    assert row.group == entry["type"]
    if row.kind == "live":
        assert row.key == entry["class_name"] and entry["class_name"] not in guides.M4L_CLASSES
    else:
        assert row.key == row.name and entry["class_name"] in guides.M4L_CLASSES


def test_excluded_devices():
    assert EXCLUDED, "the excluded table in INDEX.md is empty or does not match the row format"
    assert not set(EXCLUDED) & {row.name for row in INDEX}
    known = set(CATALOG["devices"]) | {f["name"] for f in CATALOG.get("failed", [])}
    assert set(EXCLUDED) <= known


def test_skill_lists_the_guides():
    body = dict(sections((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")))["2. 문서 목록"]
    listed = {GROUP_LABELS[label]: NAME.findall(names) for label, names in LIST_LINE.findall(body)}
    assert listed == {group: [row.slug for row in INDEX if row.group == group] for group in guides.FOLDERS}


def test_no_pdf_in_the_repo_folders():
    for folder in (ROOT / ".claude" / "skills", ROOT / "catalog"):
        assert not [p for p in folder.rglob("*") if p.suffix.lower() == ".pdf"]


# ------------------------------------------------------------------ the documents


@pytest.mark.parametrize("slug", sorted(ROWS))
def test_guide(slug, bridge):
    row = ROWS[slug]
    path = guides.guide_path(row)
    if not path.is_file() and not COMPLETE:
        pytest.xfail("not written yet")
    text = path.read_text(encoding="utf-8")
    assert len(text) <= guides.MAX_GUIDE_CHARS
    assert text.splitlines()[0] == f"# {row.name}"

    parts = sections(text)
    assert [title for title, _ in parts] == expected_sections(row)
    body = dict(parts)
    lists = parameter_lists(row)
    catalogs = [by_name(parameters) for parameters in lists]

    identity = dict(LIST_LINE.findall(body["식별"]))
    assert all(key in identity for key in IDENTITY_KEYS), identity
    assert identity["키"] == f"`{row.key}`"
    assert identity["종류"] == row.kind
    entry = catalog_entry(row)
    if entry:
        loads = entry.get("via") == "load_browser_item"
        assert identity.get("싣기") == ("load_browser_item" if loads else None)
        assert f", {len(entry['parameters'])}개)" in identity["버전"]

    if "쓰임새" in body:
        usage = LIST_LINE.findall(body["쓰임새"])
        assert [key for key, _ in usage] == USAGE_KEYS
        for name in NAME.findall(dict(usage)["Dry/Wet"]):
            assert all(name in params for params in catalogs), f"{slug}: no parameter {name!r}"

    configure = set(NAME.findall(body.get(CONFIGURE, "")))
    rows = table_rows(body[PARAMETERS])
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

    if entry:
        check_coverage(row, rows, entry["parameters"], body["한계"])
        check_indexes(slug, rows, entry["parameters"])
        check_old_names(row, text, body["헷갈리는 이름"], entry["parameters"])
    if "레시피" in body:
        names = {p["i"]: p["name"] for p in entry["parameters"]} if entry else {}
        renamed = {names[i] for i in renamed_indexes(text, entry["parameters"])} if entry else set()
        check_recipes(bridge, slug, JSON_BLOCK.findall(body["레시피"]), lists, renamed)
    else:
        check_structure(bridge, slug, body)


@pytest.mark.parametrize(("device", "params"), [
    ("Compressor", {"Threshold": {"db": -18}, "Ratio": {"text": "4.00 : 1"}, "Attack": {"text": "10 ms"}}),
    ("Compressor", {"Model": {"text": "peak"}, "LookAhead": {"text": "10 ms"}, "S/C EQ Freq": {"text": "1 kHz"}}),
    ("Glue Compressor", {"Attack": {"text": ".3"}}),
    ("Auto Filter", {"LFO Synced": {"text": "1/4"}}),
    ("Corpus", {"36": {"norm": 0.5}}),
])
def test_recipe_values_that_are_accepted(bridge, device, params):
    check_params(bridge, device, params, [CATALOG["devices"][device]["parameters"]])


@pytest.mark.parametrize(("device", "params"), [
    ("Compressor", {"Threshold": {"db": 12}}),  # above 6 dB
    ("Compressor", {"Attack": {"text": "2 s"}}),  # above 1 s
    ("Compressor", {"Attack": {"text": "100 Hz"}}),  # the display is in ms
    ("Compressor", {"Attack": {"item": "Fast"}}),  # not a stepped parameter
    ("Compressor", {"Expansion Ratio": {"text": "1 : 1.50"}}),  # every display reads as 1
    ("Compressor", {"Model": {"item": "Peek"}}),
    ("Compressor", {"Model": {"text": "Peek"}}),
    ("Compressor", {"Knee": {"text": "C2"}}),
    ("Compressor", {"Knee": {"norm": 1.5}}),
    ("Compressor", {"Knee": 19}),
    ("Compressor", {"Nope": 1}),
    ("Compressor", {"99": 1}),
])
def test_recipe_values_that_are_refused(bridge, device, params):
    refused = type(bridge.invalid(""))  # the bridge's RpcError
    with pytest.raises((AssertionError, refused)):
        check_params(bridge, device, params, [CATALOG["devices"][device]["parameters"]])


def test_indexes_in():
    assert indexes_in("인덱스 2, 11 | 인덱스 30~32, 40. 12개") == {2, 11, 30, 31, 32, 40}


def test_names_that_follow_another_value():
    """Every parameter that docs/api-findings.md shows with a changing name has its index in the guide's table."""
    changing = {}
    for device, names in FOLLOWS_ROW.findall(RENAMES.read_text(encoding="utf-8")):
        changing.setdefault(device, set()).update(int(i) for i in re.findall(r"(\d+) `", names))
    assert {"Meld", "Tension"} <= set(changing)
    rows = {row.name: row for row in INDEX}
    for device, at in changing.items():
        text = guides.guide_path(rows[device]).read_text(encoding="utf-8")
        assert at <= renamed_indexes(text, CATALOG["devices"][device]["parameters"]), device


def test_a_changing_name_is_written_by_index(bridge):
    parameters = CATALOG["devices"]["Meld"]["parameters"]
    check_recipes(bridge, "invented", ['{"8": {"norm": 0.4}}'], [parameters], {"A Osc Shape"})
    with pytest.raises(AssertionError, match="use the index"):
        check_recipes(bridge, "invented", ['{"A Osc Shape": {"norm": 0.4}}'], [parameters], {"A Osc Shape"})


@pytest.mark.parametrize("text", ["인덱스 8", "인덱스 8, 16"])  # one too few, another parameter's
def test_indexes_of_another_parameter_are_refused(text):
    parameters = CATALOG["devices"]["Meld"]["parameters"]
    check_indexes("invented", [["a", "`A Osc Shape`, `A Osc Tone`", "0~1", "인덱스 8, 9"]], parameters)
    with pytest.raises(AssertionError, match="its row says"):
        check_indexes("invented", [["a", "`A Osc Shape`, `A Osc Tone`", "0~1", text]], parameters)


def test_lookup():
    assert guides.guide_for("Operator") == "operator"
    assert guides.guide_for("Compressor2") == "compressor"
    assert guides.guide_for("NoSuchDevice") is None
    assert guides.read_guide("OPERATOR")["text"].startswith("# Operator")
    with pytest.raises(ValueError, match="available: "):
        guides.read_guide("nope")
