"""Where catalog/*.json come from, and that nothing personal is in them (phase-7-device-guides.md 5.1, 6.3).

The repo is public. The public checks below always run, on the repo's own files. Their messages give counts
only: an item that should not be there must not be spelled out in a test log either."""

import json
import re
import stat
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import build_browser_index as script  # noqa: E402
from test_instrument_guides import COMPLETE, EXCLUDED, INDEX as GUIDE_ROWS  # noqa: E402

INDEX = json.loads((ROOT / "catalog" / "browser_index.json").read_text(encoding="utf-8"))
DEVICES = json.loads((ROOT / "catalog" / "devices.json").read_text(encoding="utf-8"))

PUBLIC_ROOTS = {"instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "sounds"}
M4L_TEMPLATES = [["Max Audio Effect"] * 2, ["Max Instrument"] * 2, ["Max MIDI Effect"] * 2]


def install_paths():
    """User Library paths of the devices install.sh installs, read without the script under test."""
    paths = []
    for line in (ROOT / "scripts" / "install.sh").read_text(encoding="utf-8").splitlines():
        entry = line.strip().strip('"')
        if line.startswith('  "') and ".amxd|" in entry:
            source, target = entry.split("|")
            paths.append(["Presets", *target.split("/"), Path(source).stem])
    return paths


ALLOWED = install_paths()
ALLOWED_NAMES = {path[-1] for path in ALLOWED}


def strings(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, dict)):
        return [s for v in (value.values() if isinstance(value, dict) else value) for s in strings(v)]
    return []


def none_of(bad):
    bad = list(bad)
    if bad:
        pytest.fail(f"{len(bad)} items must not be in the repo; rebuild with build_browser_index.py --public",
                    pytrace=False)


# ------------------------------------------------------------------ public checks on the repo's files


def test_install_sh_gives_the_allowed_paths():
    assert ["Presets", "MIDI Effects", "Max MIDI Effect", "Claude MIDI"] in ALLOWED
    assert ["Presets", "Audio Effects", "Max Audio Effect", "Claude Panel", "Claude Panel"] in ALLOWED
    assert script.allowed_paths((ROOT / "scripts" / "install.sh").read_text(encoding="utf-8")) == ALLOWED


def test_index_is_marked_public():
    assert INDEX.get("public") is True
    assert INDEX["filter"]["version"] == script.FILTER_VERSION


def test_index_has_only_public_roots():
    roots = PUBLIC_ROOTS | {"user_library"}
    assert set(script.PUBLIC_ROOTS) == PUBLIC_ROOTS
    assert set(INDEX["roots"]) <= roots
    none_of(i for i in INDEX["items"] if i["root"] not in roots)


def test_index_user_library_has_only_this_projects_devices():
    none_of(i for i in INDEX["items"] if i["root"] == "user_library" and i["path"] not in ALLOWED)


def test_index_max_for_live_has_only_templates_and_this_projects_devices():
    none_of(i for i in INDEX["items"] if i["root"] == "max_for_live"
            and i["path"] not in M4L_TEMPLATES and i["name"] not in ALLOWED_NAMES)


def test_index_other_roots_have_no_user_library_uri():
    none_of(i for i in INDEX["items"] if i["root"] not in ("user_library", "max_for_live")
            and i["uri"].startswith("query:UserLibrary#") and i["name"] not in ALLOWED_NAMES)


def test_index_has_no_file_paths():
    marks = ("/Users/", "/home/", "\\Users\\", "file:")
    none_of(i for i in INDEX["items"] if any(mark in s for s in strings(i) for mark in marks))


def test_devices_browser_entries_are_lives_own():
    def own(name, browser):
        return (re.search(r"^query:(Synths|AudioFx|MidiFx)#[^:#/]+$", browser["uri"])
                and browser["root"] in ("instruments", "audio_effects", "midi_effects")
                and browser["name_path"] == [name])

    entries = [(name, entry["browser"]) for name, entry in DEVICES["devices"].items() if "browser" in entry]
    bad = sum(not own(name, browser) for name, browser in entries)
    if bad:
        pytest.fail(f"{bad} `browser` entries in catalog/devices.json are not Live's own devices", pytrace=False)


# ------------------------------------------------------------------ after X0b (devices.json has `sources`)


@pytest.fixture
def sources():
    if "sources" not in DEVICES:
        assert not COMPLETE, "catalog/devices.json has no `sources`; run scripts/dump_device_catalog.py"
        pytest.xfail("catalog/devices.json predates the browser-based dump (X0b)")


def test_both_catalogs_are_from_the_same_live(sources):
    assert DEVICES["live_version"] == INDEX["live_version"]


def test_every_device_says_how_to_load_it(sources):
    for name, entry in DEVICES["devices"].items():
        assert entry["via"] in ("insert_device", "load_browser_item"), name
        if entry["via"] == "load_browser_item":
            assert set(entry["browser"]) == {"uri", "root", "name_path"}, name


def test_every_device_in_the_browser_is_dumped(sources):
    roots = ("instruments", "audio_effects", "midi_effects")
    listed = {i["name"] for i in INDEX["items"] if i["root"] in roots and len(i["path"]) == 1 and i["device"]}
    assert listed
    missing = len(listed - set(DEVICES["devices"]) - set(EXCLUDED))  # a count: see the module docstring
    if missing:
        pytest.fail(f"{missing} devices in the browser index are not in catalog/devices.json", pytrace=False)


def test_failed_devices_are_excluded_on_purpose(sources):
    assert {f["name"] for f in DEVICES["failed"]} <= set(EXCLUDED)


def test_every_device_has_a_guide_row_or_a_reason(sources):
    assert set(DEVICES["devices"]) == {row.name for row in GUIDE_ROWS if row.kind in ("live", "m4l")} | set(EXCLUDED)


# ------------------------------------------------------------------ the filter (invented items)


def item(root, *path, uri=None, device=False):
    return {"name": path[-1], "uri": uri or f"query:X#{':'.join(path)}", "root": root, "path": list(path),
            "kind": "device" if device else "preset", "loadable": True, "folder": False, "device": device}


OWN = ["Presets", "MIDI Effects", "Max MIDI Effect", "Claude MIDI"]
MINE = item("user_library", "Presets", "Operator", "Invented Bass.adv", uri="query:UserLibrary#a")

# rule -> (an item it drops, a similar item that stays)
RULES = {
    1: (item("plugins", "Invented Synth"), item("sounds", "Bass", "Factory Bass.adv")),
    2: (item("user_library", "Presets", "Elsewhere", "Claude MIDI"), item("user_library", *OWN)),
    3: (item("max_for_live", "Max Audio Effect", "Invented Meter", device=True),
        item("max_for_live", "Max Audio Effect", "Max Audio Effect", device=True)),
    4: (item("audio_effects", "Invented Meter", uri="query:UserLibrary#b"),
        item("midi_effects", "Claude MIDI", uri="query:UserLibrary#c")),
    5: (item("instruments", "Operator", "Invented Bass.adv"), item("instruments", "Operator", "Factory Bass.adv")),
    6: (item("drums", "Kit.adg", uri="file:///x/Kit.adg"), item("drums", "Kit.adg")),
}


@pytest.mark.parametrize("rule", sorted(RULES))
def test_filter_rule(rule):
    bad, good = RULES[rule]
    kept, dropped = script.public_items([MINE, bad, good], ALLOWED)
    assert kept == [good]
    assert dropped == [(2, MINE), (rule, bad)]


def test_filter_keeps_this_projects_devices_in_max_for_live():
    kept, _ = script.public_items([item("max_for_live", "Max MIDI Effect", "Claude MIDI")], ALLOWED)
    assert len(kept) == 1


@pytest.mark.parametrize("text", ["/Users/someone/x", "/home/someone/x", "C:\\Users\\someone\\x", "file:x",
                                  "query:X#%2FUsers%2Fsomeone"])
def test_filter_drops_paths_in_any_field(text):
    assert script.public_items([item("drums", "Kit", uri=text), item("drums", text, "Kit")], ALLOWED)[0] == []


def test_filter_keeps_lives_own_device_when_a_user_item_has_its_name():
    builtin = item("audio_effects", "Auto Pan-Tremolo", uri="query:AudioFx#Auto%20Pan-Tremolo", device=True)
    nested = item("audio_effects", "Auto Pan-Tremolo", "Auto Pan-Tremolo")
    user = item("user_library", "Presets", "Auto Pan-Tremolo")
    assert script.public_items([user, builtin, nested], ALLOWED)[0] == [builtin]


def test_this_projects_devices_do_not_count_as_user_names():
    preset = item("midi_effects", "Claude MIDI")
    assert preset in script.public_items([item("user_library", *OWN), preset], ALLOWED)[0]


def test_allowed_paths_skips_comments_and_other_files():
    text = ('M4L_DEVICES=(\n  "A/One.amxd|Audio Effects/X"\n  # "A/Old.amxd|Audio Effects/X"\n'
            '  "A/agent.js|Audio Effects/X"\n)\n"B/Two.amxd|Audio Effects/X"\n')
    assert script.allowed_paths(text) == [["Presets", "Audio Effects", "X", "One"]]


# ------------------------------------------------------------------ the command


@pytest.fixture
def public_file(tmp_path, monkeypatch):
    path = tmp_path / "public" / "browser_index.json"
    monkeypatch.setattr(script, "PUBLIC_FILE", path)
    return path


@pytest.fixture
def no_live(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("connected to the bridge")

    monkeypatch.setattr(script, "BridgeClient", refuse)


class FakeClient:
    """browser.list over ITEMS; roots in `failing` raise."""

    failing = ()

    def connect(self):
        pass

    def close(self):
        pass

    def auth(self):
        return {"live_version": "12.9.9"}

    def call(self, method, params, timeout):
        assert method == "browser.list"
        if params["root"] in self.failing:
            raise script.BridgeError(-32602, "no browser item 'Invented Folder'")
        return {"items": [i for i in ITEMS if i["root"] == params["root"]], "pending": []}


ITEMS = [MINE] + [i for pair in RULES.values() for i in pair]
GOOD = [good for _, good in RULES.values()]


def source_file(tmp_path, **changes):
    data = {"live_version": "12.0.1", "generated_at": "2026-01-02T03:04:05",
            "roots": {root: {"items": n, "truncated": False, "ms": 1}
                      for root, n in Counter(i["root"] for i in ITEMS).items()}, "items": ITEMS}
    path = tmp_path / "full.json"
    path.write_text(json.dumps({**data, **changes}), encoding="utf-8")
    return path


def personal_names():
    return [MINE["name"], "Invented Synth", "Invented Meter"]


def test_from_file_filters_without_live(tmp_path, public_file, no_live, capsys):
    assert script.main(["--public", "--from-file", str(source_file(tmp_path))]) == 0
    data = json.loads(public_file.read_text(encoding="utf-8"))
    assert sorted(map(json.dumps, data["items"])) == sorted(map(json.dumps, GOOD))
    assert data["public"] is True
    assert (data["live_version"], data["generated_at"]) == ("12.0.1", "2026-01-02T03:04:05")
    assert "plugins" not in data["roots"] and data["roots"]["user_library"]["items"] == 1
    assert data["filter"]["user_library_allowed"] == ALLOWED
    assert data["filter"]["dropped"]["plugins"] == 1 and data["filter"]["dropped"]["user_library"] == 2
    printed = capsys.readouterr()
    assert "[info] AV Render" in printed.out and "[info] Claude MIDI" not in printed.out
    for name in personal_names():
        assert name not in printed.out + printed.err + public_file.read_text(encoding="utf-8")


def test_filtering_twice_changes_nothing(tmp_path, public_file, no_live):
    assert script.main(["--public", "--from-file", str(source_file(tmp_path))]) == 0
    first = public_file.read_text(encoding="utf-8")
    assert script.main(["--public", "--from-file", str(public_file)]) == 0
    assert public_file.read_text(encoding="utf-8") == first


def test_show_dropped_names_them_on_stderr_only(tmp_path, public_file, no_live, capsys):
    assert script.main(["--public", "--show-dropped", "--from-file", str(source_file(tmp_path))]) == 0
    printed = capsys.readouterr()
    assert all(name in printed.err and name not in printed.out for name in personal_names())


@pytest.mark.parametrize("roots", [{}, {"user_library": {"items": 1, "truncated": True}},
                                   {"user_library": {"items": 0, "error": "x"}}])
def test_incomplete_user_library_writes_nothing(tmp_path, public_file, no_live, roots):
    assert script.main(["--public", "--from-file", str(source_file(tmp_path, roots=roots))]) == 1
    assert not public_file.exists()


@pytest.mark.parametrize("root", ["plugins", "samples", "packs", "user_folders"])
def test_public_refuses_personal_roots(public_file, no_live, root):
    public_file.parent.mkdir()
    public_file.write_text("before", encoding="utf-8")
    assert script.main(["--public", "--roots", "instruments", root]) == 2
    assert public_file.read_text(encoding="utf-8") == "before"


def test_public_walks_the_user_library_too(public_file, monkeypatch):
    monkeypatch.setattr(script, "BridgeClient", FakeClient)
    assert script.main(["--public", "--roots", "instruments"]) == 0
    data = json.loads(public_file.read_text(encoding="utf-8"))
    assert set(data["roots"]) == {"instruments", "user_library"}
    assert [i["name"] for i in data["items"]] == ["Factory Bass.adv", "Claude MIDI"]  # rule 5 had the names it needs


def test_public_with_a_failed_root_writes_nothing(public_file, monkeypatch, capsys):
    monkeypatch.setattr(script, "BridgeClient", type("Failing", (FakeClient,), {"failing": ("drums",)}))
    assert script.main(["--public"]) == 1
    assert not public_file.exists()
    printed = capsys.readouterr()
    assert "Invented Folder" not in printed.out + printed.err


def test_default_writes_the_full_index_outside_the_repo(public_file, local_index, monkeypatch):
    monkeypatch.setattr(script, "BridgeClient", FakeClient)
    assert script.main([]) == 0
    data = json.loads(local_index.read_text(encoding="utf-8"))
    assert len(data["items"]) == len(ITEMS) and "public" not in data
    assert stat.S_IMODE(local_index.stat().st_mode) == 0o600
    assert not public_file.exists()


@pytest.mark.parametrize("target", ["", str(ROOT / "catalog" / "browser_index.json"), str(ROOT / "new" / "x.json")])
def test_the_full_index_never_goes_into_the_repo(no_live, monkeypatch, target):
    before = (ROOT / "catalog" / "browser_index.json").stat().st_mtime_ns
    monkeypatch.setenv("ABLETON_CC_LOCAL_INDEX", target)
    assert script.main([]) == 2
    assert (ROOT / "catalog" / "browser_index.json").stat().st_mtime_ns == before
    assert not (ROOT / "new").exists()


@pytest.mark.parametrize("args", [["--from-file", "x.json"], ["--show-dropped"],
                                  ["--public", "--from-file", "x.json", "--roots", "drums"]])
def test_arguments_that_do_not_go_together(no_live, args):
    with pytest.raises(SystemExit) as e:
        script.main(args)
    assert e.value.code == 2
