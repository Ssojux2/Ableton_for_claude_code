"""re_enable of set_automation and set_device (phase-7.md 3.5), alone and inside batch."""

import pytest
from fake_bridge import FakeBridgeError

from ableton_cc.tools import TOOLS
from ableton_cc.tools._common import automation_state
from ableton_cc.tools.batch import RENUMBERING

pytestmark = pytest.mark.anyio

CLIP = "live_set tracks 0 clip_slots 0 clip"
D = "live_set tracks 0 devices 0"
P = f"{D} parameters 12"
VOLUME = "live_set tracks 0 mixer_device volume"
POINTS = [{"time": 0.0, "norm": 1.0}, {"time": 7.0, "norm": 0.0}]
WRITTEN = {"mode": "linear", "steps_written": 32, "points": [[0.0, 1.0, "0 dB"]], "aligned_start": True,
           "warnings": []}
WIRE_SET = {"method": "automation.set", "params": {"clip": CLIP, "param": "Volume", "device": D, "points": POINTS,
                                                   "mode": "linear", "replace": True, "align_start": True}}


def get(path):
    return {"method": "lom.get", "params": {"path": path, "props": ["automation_state"]}}


def turn_on(path):
    return {"method": "lom.call", "params": {"path": path, "method": "re_enable_automation", "args": []}}


class Live:
    """Parameter states by path; lom.call turns a parameter's automation on (1). `answers` has the other methods."""

    def __init__(self, states, **answers):
        self.states = dict(states)
        self.answers = {k.replace("_", ".", 1): v for k, v in answers.items()}
        self.types = {}

    def __call__(self, method, params):
        if method == "lom.get":
            path = params["path"]
            return {"path": path, "type": self.types.get(path, "DeviceParameter"),
                    "props": {"automation_state": self.states.get(path), "text": "0 dB"}}
        if method == "lom.call":
            assert params["path"] in self.states
            self.states[params["path"]] = 1
            return {"result": None}
        return self.answers[method]


def detail(i, name, state):
    return {"i": i, "name": name, "value": 0.5, "text": "-6 dB", "automation_state": state}


def set_args(**extra):
    return {"clip": CLIP, "param": "Volume", "device": D, "points": POINTS, "mode": "linear", **extra}


def structured(result):
    assert not result.is_error, result.content
    return result.structured_content


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


def done(*results):
    """A bridge batch answer; None stands for a failed op."""
    return {"results": [{"ok": False, "error": {"code": -32003, "message": "x"}} if r is None
                        else {"ok": True, "result": r} for r in results],
            "completed": sum(r is not None for r in results), "failed_at": None}


@pytest.mark.parametrize(("value", "state"), [
    (0, 0), (1, 1), (2, 2), ("none", 0), ("playing", 1), ("Overridden", 2), ("other", None), (None, None),
    (True, None), (2.0, None), ([2], None),
])
def test_automation_state(value, state):
    assert automation_state(value) == state


# ------------------------------------------------------------------ set_automation


@pytest.mark.parametrize("path", [P, VOLUME])
async def test_set_automation_turns_overridden_automation_back_on(path, client, fake_bridge):
    fake_bridge.handler = Live({path: 2}, automation_set={"param": path, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert fake_bridge.requests == [WIRE_SET, get(path), turn_on(path), get(path)]
    assert got == {"param": path, **WRITTEN,
                   "re_enable": [{"param": path, "before": 2, "called": True, "automation_state": 1}]}


@pytest.mark.parametrize("path", [P, VOLUME])
@pytest.mark.parametrize("state", [0, 1])
async def test_automation_that_is_not_overridden_is_left_alone(state, path, client, fake_bridge):
    fake_bridge.handler = Live({path: state}, automation_set={"param": path, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got["re_enable"] == [{"param": path, "before": state, "called": False, "automation_state": state}]
    assert fake_bridge.requests == [WIRE_SET, get(path)]


@pytest.mark.parametrize("extra", [{}, {"re_enable": False}])
async def test_set_automation_without_re_enable_is_one_request(extra, client, fake_bridge):
    fake_bridge.handler = Live({P: 2}, automation_set={"param": P, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(**extra)))
    assert got == {"param": P, **WRITTEN}
    assert fake_bridge.requests == [WIRE_SET]


async def test_state_as_a_name(client, fake_bridge):
    fake_bridge.handler = Live({P: "overridden"}, automation_set={"param": P, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got["re_enable"] == [{"param": P, "before": 2, "called": True, "automation_state": 1}]


@pytest.mark.parametrize("failing", ["lom.get", "lom.call"])
async def test_failed_re_enable_keeps_the_write_result(failing, client, fake_bridge):
    live = Live({P: 2}, automation_set={"param": P, **WRITTEN})

    def handler(method, params):
        if method == failing:
            raise FakeBridgeError(-32003, "live error", {"type": "RuntimeError", "message": "no"})
        return live(method, params)

    fake_bridge.handler = handler
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got == {"param": P, **WRITTEN,
                   "re_enable": [{"param": P, "error": "[-32003] live error: RuntimeError: no"}]}


@pytest.mark.parametrize("answer", [WRITTEN, {"param": None, **WRITTEN}, {"param": "Volume", **WRITTEN},
                                    {"param": "live_set", **WRITTEN}, {"param": "live_app view", **WRITTEN}])
async def test_result_without_a_parameter_path(answer, client, fake_bridge):
    fake_bridge.handler = Live({}, automation_set=answer)
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got["re_enable"] == [{"param": answer.get("param"), "error": "no LOM path for this parameter"}]
    assert got["steps_written"] == 32
    assert fake_bridge.methods == ["automation.set"]


@pytest.mark.parametrize("kind", ["Song", "Track", None])
async def test_never_called_on_anything_but_a_parameter(kind, client, fake_bridge):
    live = Live({"live_set view": 2}, automation_set={"param": "live_set view", **WRITTEN})
    live.types["live_set view"] = kind
    fake_bridge.handler = live
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got["re_enable"] == [{"param": "live_set view", "error": "not a DeviceParameter"}]
    assert fake_bridge.methods == ["automation.set", "lom.get"]


@pytest.mark.parametrize("state", [None, "latched"])
async def test_unreadable_state_is_not_an_error(state, client, fake_bridge):
    fake_bridge.handler = Live({P: state}, automation_set={"param": P, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(re_enable=True)))
    assert got["re_enable"] == [{"param": P, "before": None, "called": False, "automation_state": None}]
    assert fake_bridge.requests == [WIRE_SET, get(P)]


@pytest.mark.parametrize("value", ["true", 1])
async def test_own_call_reads_true_like_values_as_true(value, client, fake_bridge):
    """Pins what pydantic does with the tool's own call; `batch` takes real booleans only."""
    fake_bridge.handler = Live({P: 2}, automation_set={"param": P, **WRITTEN})
    got = structured(await client.call_tool("set_automation", set_args(re_enable=value)))
    assert got["re_enable"] == [{"param": P, "before": 2, "called": True, "automation_state": 1}]
    assert fake_bridge.requests == [WIRE_SET, get(P), turn_on(P), get(P)]


# ---------------------------------------------------------------------- set_device


async def test_set_device_re_enable(client, fake_bridge):
    fake_bridge.handler = Live({P: 2}, devices_get={"path": D, "name": "Operator", "detail": [
        detail(12, "Volume", 2), detail(3, "Transpose", 1)]})
    got = structured(await client.call_tool("set_device", {"device": D, "re_enable": ["Volume", 3]}))
    assert fake_bridge.requests == [{"method": "devices.get", "params": {"device": D, "names": ["Volume", 3]}},
                                    turn_on(P), get(P)]
    assert got == {"path": D, "re_enable": [
        {"param": P, "name": "Volume", "before": 2, "called": True, "automation_state": 1},
        {"param": f"{D} parameters 3", "name": "Transpose", "before": 1, "called": False, "automation_state": 1}]}


async def test_one_failure_does_not_stop_the_other_parameters(client, fake_bridge):
    other = f"{D} parameters 3"
    live = Live({P: 2, other: 2}, devices_get={"path": D, "detail": [detail(12, "Volume", 2), detail(3, "Tone", 2)]})

    def handler(method, params):
        if method == "lom.call" and params["path"] == P:
            raise FakeBridgeError(-32004, "busy")
        return live(method, params)

    fake_bridge.handler = handler
    got = structured(await client.call_tool("set_device", {"device": D, "re_enable": ["Volume", "Tone"]}))
    assert got["re_enable"] == [{"param": P, "name": "Volume", "error": "[-32004] busy"},
                                {"param": other, "name": "Tone", "before": 2, "called": True, "automation_state": 1}]


async def test_set_device_unknown_name_is_the_bridge_error(client, fake_bridge):
    fake_bridge.handler = lambda m, p: (_ for _ in ()).throw(FakeBridgeError(-32602, "no parameter 'Volum'"))
    text = error_text(await client.call_tool("set_device", {"device": D, "re_enable": ["Volum"]}))
    assert "[-32602] no parameter 'Volum'" in text
    assert fake_bridge.methods == ["devices.get"]


@pytest.mark.parametrize("extra", [{"params": {"Volume": 0.5}}, {"on": True}, {"on": False}, {"name": "Lead"}])
async def test_set_device_re_enable_stands_alone(extra, client, fake_bridge):
    text = error_text(await client.call_tool("set_device", {"device": D, "re_enable": ["Volume"], **extra}))
    assert ("re_enable cannot be combined with params, on or name: turning automation back on discards a value "
            "written in the same call. Send them as separate calls.") in text
    assert fake_bridge.requests == []


# --------------------------------------------------------------------------- batch


async def test_batch_set_automation_re_enables_after_the_batch(client, fake_bridge):
    fake_bridge.handler = Live({P: 2}, batch=done({"path": CLIP}, {"param": P, **WRITTEN}, {"path": "copy"}))
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "create_session_clip", "params": {"track": 0, "slot": 0, "length_beats": 8}},
        {"tool": "set_automation", "params": set_args(clip="$0.path", re_enable=True)},
        {"tool": "duplicate_clip_to_arrangement", "params": {"clip": "$0.path", "start_beats": 16}}]}))
    assert fake_bridge.methods == ["batch", "lom.get", "lom.call", "lom.get"]
    sent = fake_bridge.requests[0]["params"]["ops"]
    assert [op["method"] for op in sent] == ["clips.create_session", "automation.set", "clips.duplicate_to_arrangement"]
    assert sent[1]["params"] == set_args(clip="$0.path")  # no re_enable on the wire
    assert fake_bridge.requests[1:] == [get(P), turn_on(P), get(P)]
    assert got["results"][1] == {"ok": True, "tool": "set_automation", "result": {
        "param": P, **WRITTEN, "re_enable": [{"param": P, "before": 2, "called": True, "automation_state": 1}]}}
    assert "re_enable" not in got["results"][0]["result"] and "re_enable" not in got["results"][2]["result"]


async def test_batch_set_automation_re_enable_false(client, fake_bridge):
    fake_bridge.handler = Live({P: 2}, batch=done({"param": P, **WRITTEN}))
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": set_args(re_enable=False)}]}))
    assert fake_bridge.methods == ["batch"]
    assert fake_bridge.requests[0]["params"]["ops"][0]["params"] == set_args()
    assert "re_enable" not in got["results"][0]["result"]


async def test_batch_set_device_re_enable_reads_the_state_again(client, fake_bridge):
    # devices.get ran before the set_automation op, so its state (1) is old: the parameter is overridden now.
    fake_bridge.handler = Live({P: 2}, batch=done(
        {"path": D, "name": "Operator", "detail": [detail(12, "Volume", 1)]}, {"param": P, **WRITTEN}))
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "set_device", "params": {"device": D, "re_enable": ["Volume"], "params": None}},
        {"tool": "set_automation", "params": set_args()}]}))
    assert fake_bridge.requests[0]["params"]["ops"][0] == {
        "method": "devices.get", "params": {"device": D, "names": ["Volume"]}}
    assert fake_bridge.requests[1:] == [get(P), turn_on(P), get(P)]
    assert got["results"][0] == {"ok": True, "tool": "set_device", "result": {"path": D, "re_enable": [
        {"param": P, "name": "Volume", "before": 2, "called": True, "automation_state": 1}]}}


async def test_batch_re_enables_in_op_order(client, fake_bridge):
    fake_bridge.handler = Live({P: 2, VOLUME: 2}, batch=done(
        {"param": VOLUME, **WRITTEN}, {"path": D, "detail": [detail(12, "Volume", 2)]}))
    await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": set_args(re_enable=True)},
        {"tool": "set_device", "params": {"device": D, "re_enable": [12]}}]})
    assert fake_bridge.requests[1:] == [get(VOLUME), turn_on(VOLUME), get(VOLUME), get(P), turn_on(P), get(P)]


async def test_batch_failed_ops_are_not_re_enabled(client, fake_bridge):
    answer = done(None, None)
    answer["results"][1] = {"ok": False, "skipped": True}
    fake_bridge.handler = Live({P: 2}, batch=answer)
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": set_args(re_enable=True)},
        {"tool": "set_device", "params": {"device": D, "re_enable": ["Volume"]}}]}))
    assert fake_bridge.methods == ["batch"]
    assert [r["ok"] for r in got["results"]] == [False, False]
    assert all("result" not in r for r in got["results"])


@pytest.mark.parametrize("extra", [{"params": {"Volume": 0.5}}, {"on": False}, {"name": "Lead"}])
async def test_batch_set_device_re_enable_stands_alone(extra, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "create_track", "params": {"kind": "midi"}},
        {"tool": "set_device", "params": {"device": D, "re_enable": ["Volume"], **extra}}]}))
    assert ("ops[1] (set_device): re_enable cannot be combined with params, on or name. Nothing was run.") in text
    assert fake_bridge.requests == []


@pytest.mark.parametrize("value", ["true", 1, None, ["Volume"]])
async def test_batch_set_automation_re_enable_must_be_a_bool(value, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "compose_chords", "params": {"clip": CLIP, "chords": ["i"]}},  # would read the key first
        {"tool": "set_automation", "params": set_args(re_enable=value)}]}))
    assert "ops[1] (set_automation): re_enable must be true or false. Nothing was run." in text
    assert fake_bridge.requests == []


@pytest.mark.parametrize("value", ["Volume", True, [], [True], [1.5], [None], ["Volume"] * 65])
async def test_batch_set_device_re_enable_must_be_a_list_of_keys(value, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "set_device", "params": {"device": D, "re_enable": value}}]}))
    assert "ops[0] (set_device): re_enable must be a list of parameter names or indexes. Nothing was run." in text
    assert fake_bridge.requests == []


async def test_batch_set_device_null_re_enable_is_a_plain_write(client, fake_bridge):
    fake_bridge.handler = Live({}, batch=done({"path": D, "set": []}))
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "set_device", "params": {"device": D, "params": {"Volume": 0.5}, "re_enable": None}}]}))
    assert fake_bridge.requests[0]["params"]["ops"] == [
        {"method": "devices.set", "params": {"device": D, "params": {"Volume": 0.5}}}]
    assert got["results"][0]["result"] == {"path": D, "set": []}


# ------------------------------------------- batch: ops that renumber tracks, devices or chains

# Batchable tools that leave the numbers in a parameter's path (track, device, chain, parameter) alone.
KEEPS_NUMBERS = {
    "bridge_status", "get_session_overview", "get_session_state", "set_session_state", "get_track", "set_track",
    "create_scene", "set_scene", "duplicate_scene", "fire_scene", "create_session_clip", "create_arrangement_clip",
    "get_clip", "set_clip", "fire_clip", "duplicate_clip_to_arrangement", "get_notes", "add_notes", "modify_notes",
    "lom_get", "lom_describe", "lom_children", "compose_chords", "compose_drums", "compose_bass", "compose_melody",
    "get_device", "set_device", "set_chain", "simpler_set_sample", "get_track_routing", "set_track_routing",
    "get_mixer_snapshot", "get_automation", "set_automation", "clear_automation",
}
RENUMBERING_OPS = {
    "create_track": {"kind": "midi"},
    "duplicate_track": {"track": 0},
    "insert_device": {"name": "Operator", "track": 0},
    "move_device": {"device": D, "index": 0},
    "insert_chain": {"device": D},
    "load_browser_item": {"uri": "u", "root": "sounds", "name_path": ["x"], "track": 0},
}


def test_every_batchable_tool_is_classified():
    assert RENUMBERING == set(RENUMBERING_OPS)
    assert not RENUMBERING & KEEPS_NUMBERS
    assert RENUMBERING | KEEPS_NUMBERS == {name for name, spec in TOOLS.items() if spec.batchable}


@pytest.mark.parametrize("first", [
    {"tool": "set_automation", "params": set_args(re_enable=True)},
    {"tool": "set_device", "params": {"device": D, "re_enable": ["Volume"]}},
])
@pytest.mark.parametrize("name", sorted(RENUMBERING_OPS))
async def test_batch_refuses_renumbering_after_re_enable(name, first, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [first, {"tool": name, "params": RENUMBERING_OPS[name]}]}))
    assert (f"ops[1] ({name}): cannot come after ops[0], which has re_enable: it can renumber tracks, devices or "
            "chains, and re_enable runs after the whole batch on the path ops[0] returned. Put it before ops[0] or "
            "send it in an earlier batch. Nothing was run.") in text
    assert fake_bridge.requests == []


async def test_batch_renumbering_error_names_the_first_re_enable(client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": set_args(re_enable=True)},
        {"tool": "set_device", "params": {"device": D, "re_enable": ["Volume"]}},
        {"tool": "insert_device", "params": RENUMBERING_OPS["insert_device"]}]}))
    assert "ops[2] (insert_device): cannot come after ops[0]" in text
    assert fake_bridge.requests == []


async def test_batch_renumbering_before_re_enable_is_fine(client, fake_bridge):
    fake_bridge.handler = Live({P: 1}, batch=done({"path": "live_set tracks 0"}, {"path": D}, {"path": CLIP},
                                                  {"param": P, **WRITTEN}, {"path": "copy"}))
    got = structured(await client.call_tool("batch", {"ops": [
        {"tool": "create_track", "params": {"kind": "midi"}},
        {"tool": "insert_device", "params": {"track": "$0.path", "name": "Operator"}},
        {"tool": "create_session_clip", "params": {"track": "$0.path", "slot": 0, "length_beats": 8}},
        {"tool": "set_automation", "params": set_args(clip="$2.path", device="$1.path", re_enable=True)},
        {"tool": "duplicate_clip_to_arrangement", "params": {"clip": "$2.path", "start_beats": 16}}]}))
    assert fake_bridge.methods == ["batch", "lom.get"]
    assert got["results"][3]["result"]["re_enable"] == [
        {"param": P, "before": 1, "called": False, "automation_state": 1}]


@pytest.mark.parametrize("first", [
    {"tool": "set_automation", "params": set_args(re_enable=False)},
    {"tool": "set_automation", "params": set_args()},
    {"tool": "set_device", "params": {"device": D, "params": {"Volume": 0.5}, "re_enable": None}},
])
async def test_batch_renumbering_after_an_op_without_re_enable_is_fine(first, client, fake_bridge):
    fake_bridge.handler = Live({}, batch=done({"param": P}, {"path": "live_set tracks 1"}))
    structured(await client.call_tool("batch", {"ops": [first, {"tool": "create_track", "params": {"kind": "midi"}}]}))
    assert fake_bridge.methods == ["batch"]
