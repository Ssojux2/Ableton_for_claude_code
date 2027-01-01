from types import SimpleNamespace

import pytest
from fake_bridge import FakeBridgeError
from mcp import Client
from pydantic import BaseModel

from ableton_cc.server import INSTRUCTIONS, create_server
from ableton_cc.tools import TOOLS, _common

pytestmark = pytest.mark.anyio

CLIP = "live_set tracks 0 clip_slots 0 clip"

# Phase 1: 32 forwarding tools (phase-1.md 8.3 said 33; its table lists 32). Phase 2 adds 6 composite tools.
# Phase 3 adds 18 (15 forwarding, 3 composite read-only).
EXPECTED_TOOL_COUNT = 56
DESTRUCTIVE = {"delete_track", "delete_scene", "delete_clip", "remove_notes", "delete_device"}
UNBATCHABLE = DESTRUCTIVE | {"lom_set", "lom_call", "batch", "transform_notes", "arrange_sections",
                             "browser_search", "device_catalog", "get_meters", "transport"}
# Tools that send one more request after their own, to read back what Live applied (test_handover.py).
FOLLOW_UP = {"lom_set"}
MAX_TEXT = 2048  # where Claude Code before v2.1.296 cuts server instructions and tool descriptions (4,096 since then)
DEVICE = "live_set tracks 0 devices 1"
CHAIN = "live_set tracks 0 devices 0 chains 0"

# tool -> (arguments, params the bridge must receive). None-valued args must be dropped.
SAMPLES = {
    "bridge_status": ({}, {}),
    "get_session_overview": ({"max_scenes": 8}, {"include_clips": True, "max_scenes": 8}),
    "get_session_state": ({}, {}),
    "set_session_state": (
        {"tempo": 128.0, "root_note": 9, "scale_name": "Minor", "metronome": None, "selected_track": "live_set tracks 1"},
        {"tempo": 128.0, "root_note": 9, "scale_name": "Minor", "selected_track": "live_set tracks 1"},
    ),
    "transport": ({"action": "tap_tempo"}, {"action": "tap_tempo"}),
    "create_track": ({"kind": "midi", "name": "Bass"}, {"kind": "midi", "index": -1, "name": "Bass"}),
    "get_track": ({"track": "live_set return_tracks 0"}, {"track": "live_set return_tracks 0"}),
    "set_track": (
        {"track": 0, "name": None, "mute": True, "volume_db": -6.0, "pan": -0.25,
         "sends": {"0": 0.5}, "sends_db": {"A-Reverb": -12.0}, "crossfade_assign": "A"},
        {"track": 0, "mute": True, "volume_db": -6.0, "pan": -0.25,
         "sends": {"0": 0.5}, "sends_db": {"A-Reverb": -12.0}, "crossfade_assign": "A"},
    ),
    "delete_track": ({"track": 3}, {"track": 3}),
    "duplicate_track": ({"track": 1}, {"track": 1}),
    "create_scene": ({"name": "Verse"}, {"index": -1, "name": "Verse"}),
    "set_scene": ({"scene": 2, "tempo": 90.0, "tempo_enabled": True}, {"scene": 2, "tempo": 90.0, "tempo_enabled": True}),
    "delete_scene": ({"scene": "live_set scenes 4"}, {"scene": "live_set scenes 4"}),
    "duplicate_scene": ({"scene": 0}, {"scene": 0}),
    "fire_scene": ({"scene": 1}, {"scene": 1}),
    "create_session_clip": (
        {"track": 0, "slot": 0, "length_beats": 16.0, "name": "Chords"},
        {"track": 0, "slot": 0, "length_beats": 16.0, "name": "Chords", "replace": False},
    ),
    "create_arrangement_clip": (
        {"track": "live_set tracks 2", "start_beats": 0.0, "length_beats": 8.0},
        {"track": "live_set tracks 2", "start_beats": 0.0, "length_beats": 8.0},
    ),
    "get_clip": ({"clip": CLIP}, {"clip": CLIP}),
    "set_clip": (
        {"clip": CLIP, "looping": True, "loop_start": 4.0, "loop_end": 8.0, "name": None},
        {"clip": CLIP, "looping": True, "loop_start": 4.0, "loop_end": 8.0},
    ),
    "delete_clip": ({"clip": CLIP}, {"clip": CLIP}),
    "fire_clip": ({"slot": "live_set tracks 0 clip_slots 0"}, {"slot": "live_set tracks 0 clip_slots 0", "action": "fire"}),
    "duplicate_clip_to_arrangement": ({"clip": CLIP, "start_beats": 16.0}, {"clip": CLIP, "start_beats": 16.0}),
    "get_notes": (
        {"clip": CLIP, "start": 0.0, "end": 4.0},
        {"clip": CLIP, "pitch_from": 0, "pitch_to": 127, "start": 0.0, "end": 4.0, "limit": 2000},
    ),
    "add_notes": (
        {"clip": CLIP, "notes": [
            {"pitch": 48, "start": 0.0, "duration": 4.0},
            {"pitch": 51, "start": 0.0, "duration": 4.0, "velocity": 90.0, "probability": 0.5, "mute": None},
        ], "replace": "all"},
        {"clip": CLIP, "notes": [
            {"pitch": 48, "start": 0.0, "duration": 4.0},
            {"pitch": 51, "start": 0.0, "duration": 4.0, "velocity": 90.0, "probability": 0.5},
        ], "replace": "all"},
    ),
    "modify_notes": (
        {"clip": CLIP, "notes": [{"id": 7, "pitch": 60}]},
        {"clip": CLIP, "notes": [{"id": 7, "pitch": 60}]},
    ),
    "remove_notes": (
        {"clip": CLIP, "ids": [1, 2]},
        {"clip": CLIP, "ids": [1, 2], "pitch_from": 0, "pitch_to": 127},
    ),
    "lom_get": ({"path": "live_set", "props": ["tempo"]}, {"path": "live_set", "props": ["tempo"]}),
    "lom_describe": ({"path": "live_set tracks 0"}, {"path": "live_set tracks 0"}),
    "lom_children": ({"path": "live_set tracks 0", "prop": "devices"},
                     {"path": "live_set tracks 0", "prop": "devices", "offset": 0, "limit": 128}),
    "lom_set": ({"path": "live_set", "prop": "tempo", "value": 100.5},
                {"path": "live_set", "prop": "tempo", "value": 100.5}),
    "lom_call": ({"path": "live_set", "method": "stop_playing"},
                 {"path": "live_set", "method": "stop_playing", "args": []}),
    "batch": (
        {"ops": [{"tool": "create_track", "params": {"kind": "midi", "name": None}},
                 {"tool": "create_session_clip", "params": {"track": "$0.path", "slot": 0, "length_beats": 16}}]},
        {"ops": [{"method": "tracks.create", "params": {"kind": "midi"}},
                 {"method": "clips.create_session", "params": {"track": "$0.path", "slot": 0, "length_beats": 16}}],
         "stop_on_error": True},
    ),
    # Phase 3 devices / browser / mixer / automation
    "insert_device": ({"name": "Operator", "track": 2}, {"name": "Operator", "track": 2, "index": -1}),
    "get_device": ({"device": DEVICE, "names": ["Frequency", 3]},
                   {"device": DEVICE, "names": ["Frequency", 3], "pads": False}),
    "set_device": (
        {"device": DEVICE, "params": {"Frequency": {"text": "1 kHz"}, "Attack": 0.2, "Device On": True}, "name": None},
        {"device": DEVICE, "params": {"Frequency": {"text": "1 kHz"}, "Attack": 0.2, "Device On": True}},
    ),
    "delete_device": ({"device": DEVICE}, {"device": DEVICE}),
    "move_device": ({"device": DEVICE, "index": 0, "chain": CHAIN}, {"device": DEVICE, "index": 0, "chain": CHAIN}),
    "insert_chain": ({"device": "live_set tracks 0 devices 0", "name": "Wet"},
                     {"device": "live_set tracks 0 devices 0", "index": -1, "name": "Wet"}),
    "set_chain": ({"chain": CHAIN, "volume_db": -3.0, "mute": True, "solo": None},
                  {"chain": CHAIN, "volume_db": -3.0, "mute": True}),
    "simpler_set_sample": ({"device": DEVICE, "path": "/tmp/kick.wav", "playback_mode": 1},
                           {"device": DEVICE, "path": "/tmp/kick.wav", "playback_mode": 1}),
    "load_browser_item": (
        {"uri": "query:AudioFx#Utility", "root": "audio_effects", "name_path": ["Utility"], "track": 1},
        {"uri": "query:AudioFx#Utility", "root": "audio_effects", "name_path": ["Utility"], "track": 1},
    ),
    "get_track_routing": ({"track": "live_set master_track"}, {"track": "live_set master_track"}),
    "set_track_routing": ({"track": 0, "output_type": "Sends Only", "monitor": "in", "input_type": None},
                          {"track": 0, "output_type": "Sends Only", "monitor": "in"}),
    "get_mixer_snapshot": ({}, {}),
    "get_automation": ({"clip": CLIP, "param": "Frequency", "device": DEVICE, "times": [1.0, 3.0]},
                       {"clip": CLIP, "param": "Frequency", "device": DEVICE, "times": [1.0, 3.0]}),
    "set_automation": (
        {"clip": CLIP, "param": "live_set tracks 0 mixer_device volume",
         "points": [{"time": 0, "norm": 0.2}, {"time": 2, "text": "-6 dB"}, {"time": 3, "item": 1, "db": None}],
         "mode": "linear"},
        {"clip": CLIP, "param": "live_set tracks 0 mixer_device volume",
         "points": [{"time": 0.0, "norm": 0.2}, {"time": 2.0, "text": "-6 dB"}, {"time": 3.0, "item": 1}],
         "mode": "linear", "replace": True, "align_start": True},
    ),
    "clear_automation": ({"clip": CLIP, "all": True}, {"clip": CLIP, "all": True}),
    # Composite tools run their own request flow (tests in test_compose_tools.py / test_arrange_tool.py,
    # test_browser_tools.py, test_mixer_tools.py, test_catalog.py).
    "browser_search": None,
    "get_meters": None,
    "device_catalog": None,
    "compose_chords": None,
    "compose_drums": None,
    "compose_bass": None,
    "compose_melody": None,
    "transform_notes": None,
    "arrange_sections": None,
}


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


def test_samples_cover_every_tool():
    assert set(SAMPLES) == set(TOOLS)
    assert len(TOOLS) == EXPECTED_TOOL_COUNT


@pytest.mark.parametrize("name", sorted(TOOLS))
async def test_tool_forwards_method_and_params(name, client, fake_bridge):
    if TOOLS[name].composite:
        pytest.skip("composite tool: own request flow")
    args, expected = SAMPLES[name]
    result = await client.call_tool(name, args)
    assert not result.is_error, result.content
    if name in FOLLOW_UP:
        assert fake_bridge.requests[0] == {"method": TOOLS[name].method, "params": expected}
        return
    assert fake_bridge.requests == [{"method": TOOLS[name].method, "params": expected}]
    if name != "batch":
        version = {"bridge_version": "fake"} if name == "bridge_status" else {}  # from the answer to `auth`
        assert result.structured_content == {"echo": TOOLS[name].method, "params": expected, **version}


async def test_list_tools_count_and_annotations(client):
    tools = {t.name: t for t in (await client.list_tools()).tools}
    assert len(tools) == EXPECTED_TOOL_COUNT
    assert set(tools) == set(TOOLS)
    destructive = {n for n, t in tools.items() if t.annotations and t.annotations.destructive_hint}
    assert destructive == DESTRUCTIVE
    for name, t in tools.items():
        spec = TOOLS[name]
        assert bool(t.annotations.read_only_hint) == spec.read_only, name
        assert spec.destructive == (name in DESTRUCTIVE)
        assert spec.batchable == (name not in UNBATCHABLE), name
        assert 1 <= len(t.description.splitlines()) <= 3, name
        assert not t.description.startswith(" ")
        assert len(t.description) <= MAX_TEXT, name
    assert "$N.field" in tools["batch"].description
    assert '"$0.path"' in tools["batch"].description
    assert "Cmd+Z" in tools["batch"].description
    assert "not rolled back" in tools["batch"].description


async def test_server_identity(client):
    assert client.server_info.name == "ableton"
    assert client.instructions == INSTRUCTIONS
    assert len(INSTRUCTIONS) <= MAX_TEXT


async def test_add_notes_pitch_out_of_range_never_reaches_bridge(client, fake_bridge):
    result = await client.call_tool("add_notes", {"clip": CLIP, "notes": [{"pitch": 128, "start": 0, "duration": 1}]})
    assert "pitch" in error_text(result)
    assert fake_bridge.requests == []


@pytest.mark.parametrize("bad", [
    {"pitch": 60, "start": -1, "duration": 1},
    {"pitch": 60, "start": 0, "duration": 0},
    {"pitch": 60, "start": 0, "duration": 1, "velocity": 0},
    {"pitch": 60, "start": 0, "duration": 1, "probability": 1.5},
    {"pitch": 60, "start": 0, "duration": 1, "velocty": 90},
])
async def test_add_notes_validation(bad, client, fake_bridge):
    result = await client.call_tool("add_notes", {"clip": CLIP, "notes": [bad]})
    assert result.is_error
    assert fake_bridge.requests == []


async def test_batch_refuses_delete_track(client, fake_bridge):
    result = await client.call_tool("batch", {"ops": [
        {"tool": "create_track", "params": {"kind": "midi"}},
        {"tool": "delete_track", "params": {"track": 0}},
    ]})
    text = error_text(result)
    assert "ops[1]" in text and "delete_track" in text
    assert fake_bridge.requests == []  # nothing sent, not even the valid first op


@pytest.mark.parametrize("op", [
    {"tool": "lom_call", "params": {"path": "live_set", "method": "undo"}},
    {"tool": "remove_notes", "params": {"clip": CLIP, "ids": [1]}},
    {"tool": "batch", "params": {"ops": []}},
    {"tool": "transport", "params": {"action": "undo"}},
    {"tool": "no_such_tool", "params": {}},
    {"tool": "add_notes", "params": {"clip": CLIP, "notes": [{"pitch": 128, "start": 0, "duration": 1}]}},
])
async def test_batch_refuses_before_sending(op, client, fake_bridge):
    result = await client.call_tool("batch", {"ops": [op]})
    assert result.is_error
    assert fake_bridge.requests == []


async def test_batch_maps_tools_to_methods_and_labels_results(client, fake_bridge):
    def handler(method, params):
        assert method == "batch"
        return {
            "results": [{"ok": True, "result": {"path": "live_set tracks 4"}}, {"ok": True, "result": {}},
                        {"ok": False, "error": {"code": -32602, "message": "bad"}}],
            "completed": 2,
            "failed_at": 2,
        }

    fake_bridge.handler = handler
    result = await client.call_tool("batch", {"ops": [
        {"tool": "create_track", "params": {"kind": "midi"}},
        {"tool": "fire_scene", "params": {"scene": 1}},
        {"tool": "add_notes", "params": {"clip": "$0.path", "notes": [{"pitch": 60, "start": 0, "duration": 1,
                                                                        "mute": None}]}},
    ], "stop_on_error": False})
    assert not result.is_error, result.content
    sent = fake_bridge.requests[0]["params"]
    assert sent == {"ops": [
        {"method": "tracks.create", "params": {"kind": "midi"}},
        {"method": "scenes.fire", "params": {"scene": 1}},
        {"method": "notes.add", "params": {"clip": "$0.path", "notes": [{"pitch": 60, "start": 0.0, "duration": 1.0}]}},
    ], "stop_on_error": False}
    out = result.structured_content
    assert [r["tool"] for r in out["results"]] == ["create_track", "fire_scene", "add_notes"]
    assert out["failed_at"] == 2


async def test_batch_op_limits(client, fake_bridge):
    assert (await client.call_tool("batch", {"ops": []})).is_error
    ops = [{"tool": "bridge_status", "params": {}}] * 65
    assert (await client.call_tool("batch", {"ops": ops})).is_error
    assert fake_bridge.requests == []


async def test_bridge_error_surfaces_with_code(client, fake_bridge):
    def handler(method, params):
        raise FakeBridgeError(-32602, "expected Clip at 'live_set tracks 0', got Track")

    fake_bridge.handler = handler
    text = error_text(await client.call_tool("get_clip", {"clip": "live_set tracks 0"}))
    assert "[-32602] expected Clip at 'live_set tracks 0', got Track" in text


async def test_live_error_includes_type_and_first_line_only(client, fake_bridge):
    def handler(method, params):
        raise FakeBridgeError(-32003, "live error", {
            "type": "RuntimeError", "message": "Invalid scale name\nsecond line",
            "traceback": "Traceback (most recent call last): SECRET-TB",
        })

    fake_bridge.handler = handler
    text = error_text(await client.call_tool("set_session_state", {"scale_name": "Bogus"}))
    assert "[-32003] live error: RuntimeError: Invalid scale name" in text
    assert "second line" not in text and "SECRET-TB" not in text


async def test_bridge_down_mentions_live(free_port, token_file):
    server = create_server(port=free_port, token_path=token_file)
    async with Client(server) as c:
        text = error_text(await c.call_tool("bridge_status", {}))
    assert "Live" in text and "ClaudeBridge" in text


async def test_tool_errors_do_not_break_the_connection(client, fake_bridge):
    fake_bridge.handler = lambda m, p: (_ for _ in ()).throw(FakeBridgeError(-32004, "busy"))
    assert "[-32004] busy" in error_text(await client.call_tool("get_session_state", {}))
    fake_bridge.handler = lambda m, p: {"tempo": 120.0}
    result = await client.call_tool("get_session_state", {})
    assert result.structured_content == {"tempo": 120.0}
    assert fake_bridge.connections == 1


def test_settings_permissions_match_tool_table():
    """.claude/settings.json: read-only tools run without prompts; destructive + lom_set/lom_call ask."""
    import json
    from pathlib import Path

    settings = json.loads((Path(__file__).resolve().parents[2] / ".claude/settings.json").read_text())
    perms = settings["permissions"]
    allow = {p.removeprefix("mcp__ableton__") for p in perms.get("allow", [])}
    ask = {p.removeprefix("mcp__ableton__") for p in perms.get("ask", [])}
    assert allow == {name for name, spec in TOOLS.items() if spec.read_only}
    assert ask == DESTRUCTIVE | {"lom_set", "lom_call"}
    assert not allow & ask


# --- unknown arguments ---


async def test_every_schema_forbids_unknown_arguments(client):
    for t in (await client.list_tools()).tools:
        assert t.input_schema.get("additionalProperties") is False, t.name


@pytest.mark.parametrize("name", sorted(TOOLS))
async def test_unknown_argument_is_refused(name, client, fake_bridge):
    args = (SAMPLES[name] or ({},))[0]
    text = error_text(await client.call_tool(name, {**args, "volume_dB": -6}))
    assert "volume_dB" in text and "Extra inputs are not permitted" in text
    assert fake_bridge.requests == []


def test_registration_fails_loudly_if_the_sdk_changes(monkeypatch):
    monkeypatch.setattr(_common, "PARAM_NAMES", {})

    class Args(BaseModel):
        track: int = 0

    def fake_mcp(tool):
        return SimpleNamespace(_tool_manager=SimpleNamespace(get_tool=lambda name: tool))

    with pytest.raises(RuntimeError, match="cannot make tool 'fake' refuse unknown arguments"):
        _common._forbid_unknown_args(fake_mcp(None), "fake")
    lenient = SimpleNamespace(arg_model=Args, validate_arguments=lambda args: args)  # ignores arg_model
    with pytest.raises(RuntimeError, match="'fake' still accepts unknown arguments"):
        _common._forbid_unknown_args(fake_mcp(SimpleNamespace(fn_metadata=lenient, parameters={})), "fake")


async def test_misspelled_compose_argument_is_refused(client, fake_bridge):
    text = error_text(await client.call_tool("compose_drums", {"pattern": {"hh": "xxxx"}, "swnig": 0.5}))
    assert "swnig" in text
    assert fake_bridge.requests == []


@pytest.mark.parametrize(("op", "key"), [
    ({"tool": "set_track", "params": {"track": 0, "volume_dB": -6}}, "volume_dB"),
    ({"tool": "compose_drums", "params": {"clip": CLIP, "pattern": {"hh": "xxxx"}, "swnig": 0.5}}, "swnig"),
    ({"tool": "create_track", "params": {"kind": "midi", "colour": None}}, "colour"),
    ({"tool": "get_track", "params": {"track": 0, "ctx": 1}}, "ctx"),
])
async def test_batch_refuses_unknown_params(op, key, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "compose_chords", "params": {"clip": CLIP, "chords": ["i"]}}, op]}))
    assert "ops[1]" in text and op["tool"] in text and f"'{key}'" in text
    assert fake_bridge.requests == []


@pytest.mark.parametrize("name", sorted(n for n, s in TOOLS.items() if s.batchable and not s.composite))
async def test_batch_accepts_every_sample(name, client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [{"ok": True, "result": {}} for _ in p["ops"]]}
    result = await client.call_tool("batch", {"ops": [{"tool": name, "params": SAMPLES[name][0]}]})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"]["ops"][0]["method"] == TOOLS[name].method


async def test_batch_allows_references_in_typed_fields(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [{"ok": True, "result": {}} for _ in p["ops"]]}
    result = await client.call_tool("batch", {"ops": [
        {"tool": "create_scene", "params": {}},
        {"tool": "create_session_clip", "params": {"track": 0, "slot": "$0.index", "length_beats": 4}}]})
    assert not result.is_error, result.content


async def test_oversized_batch_is_refused_with_a_clear_error(client, fake_bridge):
    notes = [{"pitch": 60, "start": i * 0.123456, "duration": 0.123456, "velocity": 100.5} for i in range(4096)]
    ops = [{"tool": "add_notes", "params": {"clip": CLIP, "notes": notes}}] * 5
    text = error_text(await client.call_tool("batch", {"ops": ops}))
    assert "request too large" in text and "split the batch" in text and "Is Live running" not in text
    assert fake_bridge.requests == [] and fake_bridge.connections == 0
