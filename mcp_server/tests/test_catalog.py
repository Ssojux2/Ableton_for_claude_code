"""catalog.py loaders/search and the device_catalog tool (phase-3.md 7.1, 7.2, 9.2)."""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from ableton_cc import catalog

pytestmark = pytest.mark.anyio


def item(name, root, path, kind="device", uri=None):
    return {"name": name, "uri": uri or f"query:{root}#{name}", "root": root, "path": path, "kind": kind,
            "loadable": True, "folder": False, "device": kind == "device"}


INDEX = {
    "live_version": "12.4.6",
    "generated_at": "2026-10-20T10:00:00+00:00",
    "roots": {"instruments": {"items": 4}},
    "items": [
        item("Electric", "instruments", ["Electric"]),
        item("Electric Piano Mk1.adv", "sounds", ["Piano & Keys", "Electric Piano Mk1.adv"], "preset"),
        item("Electric", "sounds", ["Keys", "Electric"], "preset"),
        item("Mellow Electric Keys.adv", "instruments", ["Electric", "Mellow Electric Keys.adv"], "preset"),
        item("Soft Pad.adv", "instruments", ["Electric", "Soft Pad.adv"], "preset"),
        item("Utility", "audio_effects", ["Utility"]),
        item("Kit-Core 808.adg", "drums", ["Drum Rack", "Kit-Core 808.adg"], "rack"),
        item("Kit-Lofi Boom.adg", "drums", ["Drum Rack", "Kit-Lofi Boom.adg"], "rack"),
    ],
}

DEVICES = {
    "live_version": "12.4.6",
    "generated_at": "2026-10-21T09:00:00+00:00",
    "devices": {
        "Auto Filter": {"class_name": "AutoFilter", "class_display_name": "Auto Filter", "type": "audio_effect",
                        "parameters": [
                            {"i": 0, "name": "Device On", "min": 0.0, "max": 1.0, "default": 1.0, "quantized": True,
                             "items": ["Off", "On"], "value": 1.0, "samples": [[0.0, "Off"], [1.0, "On"]]},
                            {"i": 1, "name": "Filter Type", "min": 0.0, "max": 2.0, "default": 0.0, "quantized": True,
                             "items": ["Lowpass", "Highpass", "Bandpass"], "samples": [[0.0, "Lowpass"]]},
                            {"i": 2, "name": "Frequency", "min": 0.0, "max": 1.0, "default": 0.5, "quantized": False,
                             "items": None, "samples": [[0.0, "20.0 Hz"], [1.0, "20.0 kHz"]]},
                        ]},
        "Auto Pan": {"class_name": "AutoPan", "type": "audio_effect", "parameters": [{"name": "Device On"}]},
        "Operator": {"class_name": "Operator", "type": "instrument", "parameters": [{"name": "Device On"}] * 5},
    },
    "failed": ["Bogus"],
}


def write_json(path: Path, data) -> Path:
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def names(items):
    return [(i["name"], i["root"]) for i in items]


# ------------------------------------------------------------------ search_index


def test_search_scores_and_tie_breaks():
    got = catalog.search_index(INDEX, "electric")
    # 100 exact: instruments/Electric (path 1) before sounds/Electric (path 2);
    # 80 starts-with: Electric Piano Mk1; 60 tokens in name: Mellow Electric Keys; 30 path only: Soft Pad.
    assert names(got) == [("Electric", "instruments"), ("Electric", "sounds"), ("Electric Piano Mk1.adv", "sounds"),
                          ("Mellow Electric Keys.adv", "instruments"), ("Soft Pad.adv", "instruments")]
    assert [catalog.score_item(i, "electric") for i in got] == [100, 100, 80, 60, 30]


def test_search_exact_ignores_extension_and_case():
    got = catalog.search_index(INDEX, "KIT-CORE 808")
    assert got[0]["name"] == "Kit-Core 808.adg"
    assert catalog.score_item(got[0], "kit-core 808") == 100


def test_search_tokens_any_order():
    got = catalog.search_index(INDEX, "808 kit")
    assert names(got) == [("Kit-Core 808.adg", "drums")]


def test_search_root_order_breaks_equal_paths():
    index = {"items": [item("Echo", "max_for_live", ["Echo"]), item("Echo", "audio_effects", ["Echo"]),
                       item("Echo", "instruments", ["Echo"])]}
    assert [i["root"] for i in catalog.search_index(index, "echo")] == ["instruments", "audio_effects",
                                                                          "max_for_live"]


def test_search_filters_and_limit():
    assert names(catalog.search_index(INDEX, "electric", roots=["sounds"])) == [
        ("Electric", "sounds"), ("Electric Piano Mk1.adv", "sounds")]
    assert all(i["kind"] == "preset" for i in catalog.search_index(INDEX, "electric", kinds=["preset"]))
    assert len(catalog.search_index(INDEX, "electric", limit=2)) == 2
    assert catalog.search_index(INDEX, "nothing here") == []
    assert catalog.search_index(INDEX, "   ") == []


def test_index_info_age():
    now = datetime(2026, 10, 22, 10, 0, tzinfo=timezone.utc)
    assert catalog.age_days("2026-10-20T10:00:00Z", now) == 2.0
    assert catalog.age_days((now - timedelta(days=1)).timestamp(), now) == 1.0
    assert catalog.age_days("not a date", now) is None
    info = catalog.index_info(INDEX)
    assert info["generated_at"] == INDEX["generated_at"] and info["items"] == len(INDEX["items"])
    assert catalog.index_info(None) is None


# ------------------------------------------------------------------ loaders


def test_loaders_return_none_without_files(catalog_dir):
    assert catalog.catalog_dir() == catalog_dir
    assert catalog.load_devices() is None
    assert catalog.load_browser_index() is None


def test_default_catalog_dir_is_repo_catalog(monkeypatch):
    repo = Path(catalog.__file__).resolve().parents[3]
    assert (repo / "mcp_server" / "pyproject.toml").is_file()
    monkeypatch.delenv("ABLETON_CC_CATALOG_DIR")
    assert catalog.catalog_dir() == catalog.CATALOG_DIR


def test_loader_rereads_when_file_changes(catalog_dir):
    path = write_json(catalog_dir / "browser_index.json", INDEX)
    first = catalog.load_browser_index()
    assert first is catalog.load_browser_index()  # cached while unchanged
    changed = dict(INDEX, items=INDEX["items"][:1])
    write_json(path, changed)
    st = path.stat()
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
    again = catalog.load_browser_index()
    assert len(again["items"]) == 1
    path.unlink()
    assert catalog.load_browser_index() is None


def test_local_index_comes_first(catalog_dir, local_index):
    write_json(catalog_dir / "browser_index.json", INDEX)
    assert catalog.index_info(catalog.load_browser_index())["file"] == "public"

    local_index.parent.mkdir()
    write_json(local_index, dict(INDEX, items=INDEX["items"][:2]))
    index = catalog.load_browser_index()
    assert index["items"] == INDEX["items"][:2]  # the local one alone, not merged
    assert index is catalog.load_browser_index()
    info = catalog.index_info(index)
    assert info["file"] == "local" and info["items"] == 2
    assert "older_than_public" not in info  # same date


def test_empty_env_turns_the_local_index_off(catalog_dir, monkeypatch):
    write_json(catalog_dir / "browser_index.json", INDEX)
    monkeypatch.setenv("ABLETON_CC_LOCAL_INDEX", "")
    assert catalog.local_index_path() is None
    assert catalog.load_browser_index()["file"] == "public"


def test_local_index_default_path(monkeypatch):
    monkeypatch.delenv("ABLETON_CC_LOCAL_INDEX")
    monkeypatch.setenv("HOME", "/nowhere")
    assert catalog.local_index_path() == Path("/nowhere/.config/ableton-cc/browser_index.json")


@pytest.mark.parametrize("content", ["{broken", "[]"])
def test_unreadable_local_index_falls_back_to_public(catalog_dir, local_index, content):
    write_json(catalog_dir / "browser_index.json", INDEX)
    local_index.parent.mkdir()
    local_index.write_text(content, encoding="utf-8")
    assert catalog.load_browser_index()["file"] == "public"


@pytest.mark.parametrize("local, public, older", [
    ("2026-10-20T09:59:59+00:00", "2026-10-20T10:00:00Z", True),
    ("2026-10-20T10:00:01+00:00", "2026-10-20T10:00:00Z", False),
    ("2026-10-20T18:00:00+09:00", "2026-10-20T10:00:00Z", True),  # compared as times, not as text
    ("not a date", "2026-10-20T10:00:00Z", False),
])
def test_older_than_public(catalog_dir, local_index, local, public, older):
    write_json(catalog_dir / "browser_index.json", dict(INDEX, generated_at=public))
    local_index.parent.mkdir()
    write_json(local_index, dict(INDEX, generated_at=local))
    info = catalog.index_info(catalog.load_browser_index())
    assert info.get("older_than_public", False) is older


def test_local_index_without_a_public_one(local_index):
    local_index.parent.mkdir()
    write_json(local_index, INDEX)
    info = catalog.index_info(catalog.load_browser_index())
    assert info["file"] == "local" and "older_than_public" not in info


# ------------------------------------------------------------------ device_catalog tool


async def test_device_catalog_missing_file_names_the_script(client, fake_bridge):
    result = await client.call_tool("device_catalog", {})
    assert result.is_error
    text = " ".join(c.text for c in result.content)
    assert "dump_device_catalog.py" in text
    assert fake_bridge.requests == []


async def test_device_catalog_device_partial_match(client, fake_bridge, catalog_dir):
    write_json(catalog_dir / "devices.json", DEVICES)
    result = await client.call_tool("device_catalog", {"device": "auto filter"})
    assert not result.is_error, result.content
    out = result.structured_content
    assert out["name"] == "Auto Filter" and out["class_name"] == "AutoFilter" and out["type"] == "audio_effect"
    assert [p["name"] for p in out["parameters"]] == ["Device On", "Filter Type", "Frequency"]
    assert set(out["parameters"][1]) == {"name", "min", "max", "default", "quantized", "items", "samples"}
    assert out["parameters"][1]["items"] == ["Lowpass", "Highpass", "Bandpass"]
    # unique substring and class_name both resolve
    assert (await client.call_tool("device_catalog", {"device": "filt"})).structured_content["name"] == "Auto Filter"
    assert (await client.call_tool("device_catalog", {"device": "autopan"})).structured_content["name"] == "Auto Pan"
    assert fake_bridge.requests == []


async def test_device_catalog_ambiguous_and_unknown(client, catalog_dir):
    write_json(catalog_dir / "devices.json", DEVICES)
    amb = await client.call_tool("device_catalog", {"device": "auto"})
    assert amb.is_error and "ambiguous" in amb.content[0].text and "Auto Pan" in amb.content[0].text
    none = await client.call_tool("device_catalog", {"device": "wobbler"})
    assert none.is_error and "Operator" in none.content[0].text


async def test_device_catalog_listing_and_query(client, catalog_dir):
    write_json(catalog_dir / "devices.json", DEVICES)
    out = (await client.call_tool("device_catalog", {})).structured_content
    assert out["generated_at"] == DEVICES["generated_at"] and out["live_version"] == "12.4.6"
    assert {d["name"]: d["params"] for d in out["devices"]} == {"Auto Filter": 3, "Auto Pan": 1, "Operator": 5}
    instruments = (await client.call_tool("device_catalog", {"query": "instrument"})).structured_content
    assert [d["name"] for d in instruments["devices"]] == ["Operator"]
