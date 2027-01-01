"""guides.py lookups and the "guide" / "chain_guides" the device tools add to their results
(phase-7.md 2.3, 2.4; phase-7-device-guides.md 4, 6.2)."""

import json
from pathlib import Path

import pytest

from ableton_cc import guides

from fake_bridge import FakeBridgeError

pytestmark = pytest.mark.anyio

INDEX = """\
# Test guides

| 키 | 종류 | 분류 | 삽입 이름 | 문서 |
|---|---|---|---|---|
| `Operator` | live | instrument | `Operator` | `operator` |
| `InstrumentVector` | live | instrument | `Wavetable` | `wavetable` |
| `Serum 2` | plugin | instrument | `Serum 2` | `serum-2` |
| `Ghost` | live | instrument | `Ghost` | `ghost` |
| `Compressor2` | live | audio_effect | `Compressor` | `compressor` |
| `LFO` | m4l | audio_effect | `LFO` | `lfo` |
| `MidiArpeggiator` | live | midi_effect | `Arpeggiator` | `arpeggiator` |
"""

RACK = "live_set tracks 0 devices 0"


DOCUMENTS = {
    "instruments": {"operator": "Operator", "wavetable": "Wavetable", "serum-2": "Serum 2"},
    "audio-effects": {"compressor": "Compressor", "lfo": "LFO"},
    "midi-effects": {"arpeggiator": "Arpeggiator"},
}
SLUGS = ["arpeggiator", "compressor", "lfo", "operator", "serum-2", "wavetable"]


@pytest.fixture
def guide_files(skills_dir: Path) -> Path:
    """An index with a document for every row but `ghost`."""
    root = skills_dir / guides.SKILL_NAME
    for folder, documents in DOCUMENTS.items():
        (root / folder).mkdir(parents=True)
        for slug, title in documents.items():
            (root / folder / f"{slug}.md").write_text(f"# {title}\n\nbody of {slug}\n", encoding="utf-8")
    (root / guides.INDEX_FILE).write_text(INDEX, encoding="utf-8")
    return root


def device(class_name, name=None, **extra):
    return {"path": RACK, "name": name or class_name, "class_name": class_name, "class_display_name": name or class_name,
            "params": [], **extra}


def rack(chains, class_name="InstrumentGroupDevice"):
    return device(class_name, "Rack", chains=[
        {"i": i, "path": f"{RACK} chains {i}", "name": f"Chain {i}", "devices": names} for i, names in enumerate(chains)])


def structured(result):
    assert not result.is_error, result.content
    return result.structured_content


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


# ------------------------------------------------------------------ lookups


def test_no_skill_means_no_guides(skills_dir):
    assert guides.skills_dir() == skills_dir
    assert guides.load_index() == []
    assert guides.available() == []
    assert guides.guide_for("Operator") is None
    with pytest.raises(ValueError, match="available: none"):
        guides.read_guide("operator")


def test_default_skills_dir_is_the_repo(monkeypatch):
    monkeypatch.delenv("ABLETON_CC_SKILLS_DIR")
    repo = Path(guides.__file__).resolve().parents[3]
    assert guides.skills_dir() == repo / ".claude" / "skills"


def test_guide_for(guide_files):
    assert guides.available() == SLUGS
    assert guides.guide_for("Operator") == "operator"
    assert guides.guide_for("InstrumentVector", "Wavetable") == "wavetable"
    assert guides.guide_for("operator") is None  # class_name is matched exactly
    assert guides.guide_for("Ghost") is None  # in the index, no document
    assert guides.guide_for("Reverb") is None
    assert guides.guide_for(None) is None
    # Plugins share a class_name: they match by either name, ignoring case and outer spaces.
    assert guides.guide_for("AuPluginDevice", "my lead", "Serum 2") == "serum-2"
    assert guides.guide_for("PluginDevice", " serum 2 ", None) == "serum-2"
    assert guides.guide_for("PluginDevice", "Operator", "Operator") is None  # a plugin named like a Live device
    assert guides.guide_for("Serum 2", "Serum 2") is None  # a Live device named like a plugin
    # So do Max for Live devices, among rows of kind m4l only.
    assert guides.guide_for("MxDeviceAudioEffect", "LFO", "Max Audio Effect") == "lfo"
    assert guides.guide_for("MxDeviceAudioEffect", "x", "LFO") == "lfo"
    assert guides.guide_for("MxDeviceAudioEffect", "Claude Hub", "Max Audio Effect") is None
    assert guides.guide_for("MxDeviceAudioEffect", "Compressor", "Max Audio Effect") is None
    assert guides.guide_for("LFO", "LFO") is None


def test_row_by_name(guide_files):
    assert guides.row_by_name(" arpeggiator ").slug == "arpeggiator"
    assert guides.row_by_name("LFO").kind == "m4l"
    for name in ("Serum 2", "Ghost", "InstrumentVector", "Nope", None, 7):  # a plugin, no document, a class_name
        assert guides.row_by_name(name) is None


def test_read_guide(guide_files):
    for ref in ("operator", "OPERATOR", "Operator "):
        assert guides.read_guide(ref) == {"guide": "operator", "key": "Operator", "kind": "live",
                                          "group": "instrument", "name": "Operator",
                                          "chars": len("# Operator\n\nbody of operator\n"),
                                          "text": "# Operator\n\nbody of operator\n"}
    assert guides.read_guide("InstrumentVector")["guide"] == "wavetable"
    assert guides.read_guide("Serum 2")["kind"] == "plugin"
    assert guides.read_guide("compressor")["group"] == "audio_effect"
    with pytest.raises(ValueError, match=r"no guide 'ghost'; available: "):
        guides.read_guide("ghost")


def test_index_is_reread_when_it_changes(guide_files):
    assert guides.guide_for("Drift") is None
    (guide_files / "instruments" / "drift.md").write_text("# Drift\n", encoding="utf-8")
    with (guide_files / guides.INDEX_FILE).open("a", encoding="utf-8") as f:
        f.write("| `Drift` | live | instrument | `Drift` | `drift` |\n")
    assert guides.guide_for("Drift") == "drift"


# ------------------------------------------------------------------ device_catalog


LFO_ITEM = {"uri": "query:AudioFx#LFO", "root": "audio_effects", "name_path": ["LFO"]}


def write_catalog(catalog_dir):
    data = {"generated_at": "2026-10-22T00:00:00Z", "live_version": "12.4.6", "devices": {
        "Operator": {"class_name": "Operator", "class_display_name": "Operator", "type": "instrument",
                     "parameters": [{"name": "Volume", "min": 0, "max": 1}]},
        "Reverb": {"class_name": "Reverb", "class_display_name": "Reverb", "type": "audio_effect", "via": "insert_device",
                   "parameters": []},
        "LFO": {"class_name": "MxDeviceAudioEffect", "class_display_name": "Max Audio Effect", "type": "audio_effect",
                "via": "load_browser_item", "browser": LFO_ITEM, "parameters": []}}}
    (catalog_dir / "devices.json").write_text(json.dumps(data), encoding="utf-8")


async def test_device_catalog_guide(client, fake_bridge, guide_files, catalog_dir):
    got = structured(await client.call_tool("device_catalog", {"guide": "Operator"}))
    assert got["guide"] == "operator" and got["text"].startswith("# Operator") and got["chars"] == len(got["text"])
    assert "available: " in error_text(await client.call_tool("device_catalog", {"guide": "nope"}))
    for other in ({"query": "op"}, {"device": "Operator"}):
        text = error_text(await client.call_tool("device_catalog", {"guide": "operator", **other}))
        assert "give one of query, device, guide" in text
    assert fake_bridge.requests == []  # the guide needs neither Live nor the device catalog


async def test_device_catalog_lists_guides(client, guide_files, catalog_dir):
    write_catalog(catalog_dir)
    listed = structured(await client.call_tool("device_catalog", {}))
    assert listed["guides"] == SLUGS
    assert {d["name"]: d.get("guide") for d in listed["devices"]} == {
        "Operator": "operator", "Reverb": None, "LFO": "lfo"}
    assert structured(await client.call_tool("device_catalog", {"device": "operator"}))["guide"] == "operator"
    assert "guide" not in structured(await client.call_tool("device_catalog", {"device": "Reverb"}))


async def test_device_catalog_says_how_to_load(client, catalog_dir):
    write_catalog(catalog_dir)
    listed = structured(await client.call_tool("device_catalog", {}))
    assert {d["name"]: d.get("via") for d in listed["devices"]} == {
        "Operator": None, "Reverb": None, "LFO": "load_browser_item"}
    got = structured(await client.call_tool("device_catalog", {"device": "LFO"}))
    assert got["via"] == "load_browser_item" and got["browser"] == LFO_ITEM
    for name in ("Operator", "Reverb"):
        got = structured(await client.call_tool("device_catalog", {"device": name}))
        assert "via" not in got and "browser" not in got


async def test_device_catalog_without_guides(client, catalog_dir):
    write_catalog(catalog_dir)
    listed = structured(await client.call_tool("device_catalog", {}))
    assert "guides" not in listed and all("guide" not in d for d in listed["devices"])


# ------------------------------------------------------------------ attach


async def test_guide_on_device_results(client, fake_bridge, guide_files):
    answers = {
        "devices.get": device("Operator"),
        "devices.insert": device("InstrumentVector", "Wavetable"),
        "browser.load": {"loaded": device("AuPluginDevice", "Serum 2"), "replaced": False, "pending": False},
        "tracks.get": {"path": "live_set tracks 0", "devices": [
            {"path": RACK, "name": "Operator", "class_name": "Operator"},
            {"path": "live_set tracks 0 devices 1", "name": "Reverb", "class_name": "Reverb"},
            {"path": "live_set tracks 0 devices 2", "name": "My Comp", "class_name": "Compressor2"}]},
    }
    fake_bridge.handler = lambda method, params: answers[method]

    assert structured(await client.call_tool("get_device", {"device": RACK}))["guide"] == "operator"
    assert structured(await client.call_tool("insert_device", {"name": "Wavetable", "track": 0}))["guide"] == "wavetable"
    loaded = structured(await client.call_tool("load_browser_item", {
        "uri": "query:Plugins#AUv2:Xfer:Serum%202", "root": "plugins", "name_path": ["Serum 2"], "track": 0}))
    assert loaded["loaded"]["guide"] == "serum-2" and "guide" not in loaded
    track = structured(await client.call_tool("get_track", {"track": 0}))
    assert [d.get("guide") for d in track["devices"]] == ["operator", None, "compressor"]
    assert fake_bridge.methods == ["devices.get", "devices.insert", "browser.load", "tracks.get"]  # no extra reads


async def test_no_guide_for_other_devices_and_pending_loads(client, fake_bridge, guide_files):
    answers = {"devices.get": device("Reverb"), "browser.load": {"loaded": None, "replaced": False, "pending": True}}
    fake_bridge.handler = lambda method, params: answers[method]
    assert "guide" not in structured(await client.call_tool("get_device", {"device": RACK}))
    loaded = structured(await client.call_tool("load_browser_item", {
        "uri": "u", "root": "sounds", "name_path": ["x"], "track": 0}))
    assert loaded == answers["browser.load"]


def rack_handler(top, chain_devices):
    """devices.get answers `top`; lom.get answers (class_name, name) of the chain device at the asked path."""
    def handler(method, params):
        if method in ("devices.get", "browser.load"):
            return top
        assert method == "lom.get" and params["props"] == ["class_name", "name", "class_display_name"]
        class_name, name = chain_devices[params["path"]]
        return {"path": params["path"], "type": "Device",
                "props": {"class_name": class_name, "name": name, "class_display_name": class_name}}
    return handler


def chain_guide(chain, index, name, guide):
    return {"device": f"{RACK} chains {chain} devices {index}", "name": name, "guide": guide}


async def test_rack_guides_by_name_need_no_read(client, fake_bridge, guide_files):
    top = rack([["Arpeggiator", "Operator", "Reverb"], ["Wavetable"], []])
    fake_bridge.handler = rack_handler(top, {})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert "guide" not in got
    assert got["chain_guides"] == [chain_guide(0, 0, "Arpeggiator", "arpeggiator"),
                                   chain_guide(0, 1, "Operator", "operator"),
                                   chain_guide(1, 0, "Wavetable", "wavetable")]
    # The same through load_browser_item: the rack is under "loaded".
    fake_bridge.handler = rack_handler({"loaded": rack([["Operator"]]), "replaced": False, "pending": False}, {})
    loaded = structured(await client.call_tool("load_browser_item", {
        "uri": "u", "root": "sounds", "name_path": ["Pad.adg"], "track": 0}))
    assert loaded["loaded"]["chain_guides"] == [chain_guide(0, 0, "Operator", "operator")]
    assert fake_bridge.methods == ["devices.get", "browser.load"]


async def test_a_renamed_instrument_is_read(client, fake_bridge, guide_files):
    top = rack([["My Synth", "Compressor"]])
    fake_bridge.handler = rack_handler(top, {f"{RACK} chains 0 devices 0": ("Operator", "My Synth")})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert got["chain_guides"] == [chain_guide(0, 0, "My Synth", "operator"),
                                   chain_guide(0, 1, "Compressor", "compressor")]
    assert fake_bridge.methods == ["devices.get", "lom.get"]


async def test_reading_a_chain_stops_at_its_instrument(client, fake_bridge, guide_files):
    top = rack([["My Arp", "My Synth", "My Comp"]])
    fake_bridge.handler = rack_handler(top, {f"{RACK} chains 0 devices 0": ("MidiArpeggiator", "My Arp"),
                                             f"{RACK} chains 0 devices 1": ("Operator", "My Synth")})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert [g["guide"] for g in got["chain_guides"]] == ["arpeggiator", "operator"]
    assert fake_bridge.methods == ["devices.get", "lom.get", "lom.get"]


async def test_rack_reads_are_bounded(client, fake_bridge, guide_files):
    top = rack([["A", "B", "C"]] * 6)  # 6 chains of 3 devices, none with a guide
    fake_bridge.handler = rack_handler(top, {f"{RACK} chains {i} devices {j}": ("Reverb", "x")
                                             for i in range(6) for j in range(3)})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert "chain_guides" not in got
    reads = [r["params"]["path"] for r in fake_bridge.requests if r["method"] == "lom.get"]
    assert reads == [f"{RACK} chains {i} devices {j}" for i in range(4) for j in range(2)]
    assert len(reads) == guides.MAX_RACK_READS == 8


@pytest.mark.parametrize("class_name", ["AudioEffectGroupDevice", "MidiEffectGroupDevice"])
async def test_effect_racks_go_by_name_only(class_name, client, fake_bridge, guide_files):
    fake_bridge.handler = rack_handler(rack([["Compressor", "Nope"]], class_name=class_name), {})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert got["chain_guides"] == [chain_guide(0, 0, "Compressor", "compressor")]
    assert fake_bridge.methods == ["devices.get"]


async def test_drum_racks_are_left_alone(client, fake_bridge, guide_files):
    top = rack([["Operator"]], class_name="DrumGroupDevice")
    fake_bridge.handler = rack_handler(top, {})
    assert structured(await client.call_tool("get_device", {"device": RACK})) == top
    assert fake_bridge.methods == ["devices.get"]


async def test_too_many_guides_keep_the_instrument(client, fake_bridge, guide_files):
    chains = [["Compressor"] * 4, ["Compressor"] * 4, ["Compressor", "Compressor", "Operator"]]
    # Chains 0 and 1 have no instrument, but no unknown name to read either.
    fake_bridge.handler = rack_handler(rack(chains), {})
    got = structured(await client.call_tool("get_device", {"device": RACK}))
    assert got["chain_guides"] == [chain_guide(0, j, "Compressor", "compressor") for j in range(4)] + [
        chain_guide(1, j, "Compressor", "compressor") for j in range(3)] + [chain_guide(2, 2, "Operator", "operator")]
    assert len(got["chain_guides"]) == guides.MAX_CHAIN_GUIDES
    assert fake_bridge.methods == ["devices.get"]


async def test_get_track_does_not_read_into_racks(client, fake_bridge, guide_files):
    fake_bridge.handler = lambda method, params: {"devices": [rack([["Operator"]])]}
    track = structured(await client.call_tool("get_track", {"track": 0}))
    assert "chain_guides" not in track["devices"][0]
    assert fake_bridge.methods == ["tracks.get"]


async def test_failed_rack_read_keeps_the_result(client, fake_bridge, guide_files):
    top = rack([["My Synth", "Compressor"], ["My Pad"]])

    def handler(method, params):
        if method == "devices.get":
            return top
        raise FakeBridgeError(-32003, "Live error")

    fake_bridge.handler = handler
    result = await client.call_tool("get_device", {"device": RACK})
    # What the names gave is kept; no error.
    assert structured(result) == {**top, "chain_guides": [chain_guide(0, 1, "Compressor", "compressor")]}
    assert fake_bridge.methods == ["devices.get", "lom.get"]  # stopped at the first failure


async def test_odd_results_pass_through(client, fake_bridge, guide_files):
    odd = {"loaded": "not a device", "devices": "nope", "class_name": 7, "chains": "x"}
    fake_bridge.handler = lambda method, params: odd
    assert structured(await client.call_tool("get_device", {"device": RACK})) == odd
    assert structured(await client.call_tool("get_track", {"track": 0})) == odd


async def test_batch_results_get_guides(client, fake_bridge, guide_files):
    racks = [device("InstrumentGroupDevice", "Rack", path=f"live_set tracks {t} devices 0", chains=[
        {"i": i, "path": f"live_set tracks {t} devices 0 chains {i}", "name": "c", "devices": ["A", "B"]}
        for i in range(4)]) for t in range(2)]

    def handler(method, params):
        if method == "lom.get":
            return {"props": {"class_name": "Reverb", "name": "Reverb"}}
        return {"results": [
            {"ok": True, "result": device("Operator")},
            {"ok": True, "result": {"path": RACK, "set": []}},
            {"ok": False, "error": {"code": -32003, "message": "x"}, "result": device("Operator")},
            {"ok": True, "result": {"loaded": racks[0], "replaced": False, "pending": False}},
            {"ok": True, "result": racks[1]},
        ], "completed": 4, "failed_at": 2}

    fake_bridge.handler = handler
    got = structured(await client.call_tool("batch", {"stop_on_error": False, "ops": [
        {"tool": "insert_device", "params": {"name": "Operator", "track": 0}},
        {"tool": "set_device", "params": {"device": "$0.path", "params": {"Volume": 0.5}}},
        {"tool": "insert_device", "params": {"name": "Operator", "track": 1}},
        {"tool": "load_browser_item", "params": {"uri": "u", "root": "sounds", "name_path": ["x"], "track": 0}},
        {"tool": "get_device", "params": {"device": "live_set tracks 1 devices 0"}},
    ]}))
    results = got["results"]
    assert results[0]["result"]["guide"] == "operator" and results[0]["tool"] == "insert_device"
    assert "guide" not in results[1]["result"]
    assert "guide" not in results[2]["result"]  # failed op: left alone
    # One budget of rack reads for the whole batch: the first rack uses all 8, the second gets none.
    assert fake_bridge.methods == ["batch"] + ["lom.get"] * guides.MAX_RACK_READS
    assert all("chain_guides" not in r for r in (results[3]["result"]["loaded"], results[4]["result"]))
