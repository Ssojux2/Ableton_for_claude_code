"""Device and automation tool forwarding, AutomationPoint validation, batch refs (phase-3.md 7, 9.2)."""

import pytest

pytestmark = pytest.mark.anyio

DEVICE = "live_set tracks 0 devices 1"
CLIP = "live_set tracks 0 clip_slots 0 clip"


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


async def test_set_device_forwards_specs_unchanged(client, fake_bridge):
    result = await client.call_tool("set_device", {"device": DEVICE, "params": {"Frequency": {"text": "1 kHz"}}})
    assert not result.is_error, result.content
    assert fake_bridge.requests == [{"method": "devices.set",
                                     "params": {"device": DEVICE, "params": {"Frequency": {"text": "1 kHz"}}}}]


async def test_set_device_mixed_specs(client, fake_bridge):
    specs = {"Dry/Wet": {"norm": 0.3}, "Filter Type": {"item": "Highpass"}, "Threshold": {"db": -18},
             "Attack": 0.2, "Device On": False, "Gain": {"default": True}}
    result = await client.call_tool("set_device", {"device": DEVICE, "params": specs, "on": True})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"] == {"device": DEVICE, "params": specs, "on": True}


async def test_set_device_empty_params_refused(client, fake_bridge):
    assert (await client.call_tool("set_device", {"device": DEVICE, "params": {}})).is_error
    assert fake_bridge.requests == []


async def test_delete_device_refused_in_batch(client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "insert_device", "params": {"track": 0, "name": "Utility"}},
        {"tool": "delete_device", "params": {"device": "$0.path"}}]}))
    assert "ops[1]" in text and "delete_device" in text
    assert fake_bridge.requests == []


async def test_device_catalog_refused_in_batch(client, fake_bridge):
    assert (await client.call_tool("batch", {"ops": [{"tool": "device_catalog", "params": {}}]})).is_error
    assert fake_bridge.requests == []


async def test_batch_insert_then_set_device_by_ref(client, fake_bridge):
    def handler(method, params):
        assert method == "batch"
        return {"results": [{"ok": True, "result": {"path": "live_set tracks 2 devices 0"}},
                            {"ok": True, "result": {"path": "live_set tracks 2 devices 0", "set": []}}],
                "completed": 2, "failed_at": None}

    fake_bridge.handler = handler
    result = await client.call_tool("batch", {"ops": [
        {"tool": "insert_device", "params": {"track": 2, "name": "Operator", "chain": None}},
        {"tool": "set_device", "params": {"device": "$0.path",
                                          "params": {"Transpose": {"text": "-12"}, "Volume": {"db": -8}}}},
    ]})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"] == {"ops": [
        {"method": "devices.insert", "params": {"track": 2, "name": "Operator"}},
        {"method": "devices.set", "params": {"device": "$0.path",
                                             "params": {"Transpose": {"text": "-12"}, "Volume": {"db": -8}}}},
    ], "stop_on_error": True}
    assert [r["tool"] for r in result.structured_content["results"]] == ["insert_device", "set_device"]


# ------------------------------------------------------------------ automation points


@pytest.mark.parametrize("point", [
    {"time": 0, "norm": 0.2, "db": -6},          # two value keys
    {"time": 0},                                 # no value key
    {"time": -1, "value": 0.5},                  # negative time
    {"time": 0, "norm": 1.5},                    # norm out of 0-1
    {"time": 0, "value": 0.5, "curve": "exp"},   # unknown key
])
async def test_set_automation_point_validation(point, client, fake_bridge):
    result = await client.call_tool("set_automation", {"clip": CLIP, "param": "Frequency", "device": DEVICE,
                                                       "points": [point]})
    assert result.is_error
    assert fake_bridge.requests == []


async def test_set_automation_two_value_keys_message(client, fake_bridge):
    text = error_text(await client.call_tool("set_automation", {
        "clip": CLIP, "param": "Frequency", "points": [{"time": 0, "value": 0.1, "text": "1 kHz"}]}))
    assert "exactly one" in text
    assert fake_bridge.requests == []


async def test_set_automation_points_checked_inside_batch(client, fake_bridge):
    result = await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": {"clip": CLIP, "param": "x",
                                              "points": [{"time": 0, "norm": 0.1, "value": 0.2}]}}]})
    assert "invalid points" in error_text(result)
    assert fake_bridge.requests == []


async def test_set_automation_in_batch_serializes_points(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [], "completed": 1, "failed_at": None}
    result = await client.call_tool("batch", {"ops": [
        {"tool": "set_automation", "params": {"clip": "$0.path", "param": "Frequency", "device": DEVICE,
                                              "points": [{"time": 0, "norm": 0.2}, {"time": 4, "item": "Saw"}],
                                              "mode": "linear"}}]})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"]["ops"][0] == {"method": "automation.set", "params": {
        "clip": "$0.path", "param": "Frequency", "device": DEVICE,
        "points": [{"time": 0.0, "norm": 0.2}, {"time": 4.0, "item": "Saw"}], "mode": "linear"}}


async def test_get_automation_limits(client, fake_bridge):
    assert (await client.call_tool("get_automation", {"clip": CLIP, "param": "p", "step": 0})).is_error
    assert (await client.call_tool("get_automation", {"clip": CLIP, "param": "p", "times": [0.0] * 257})).is_error
    assert fake_bridge.requests == []


async def test_clear_automation_needs_param_or_all(client, fake_bridge):
    text = error_text(await client.call_tool("clear_automation", {"clip": CLIP}))
    assert "all=true" in text
    assert fake_bridge.requests == []
    result = await client.call_tool("clear_automation", {"clip": CLIP, "param": "live_set tracks 0 mixer_device volume"})
    assert not result.is_error, result.content
    assert fake_bridge.requests == [{"method": "automation.clear", "params": {
        "clip": CLIP, "param": "live_set tracks 0 mixer_device volume", "all": False}}]


async def test_set_automation_forwards_align_start(client, fake_bridge):
    result = await client.call_tool("set_automation", {"clip": CLIP, "param": "Frequency", "device": DEVICE,
                                                        "points": [{"time": 0, "norm": 0.2}], "align_start": False})
    assert not result.is_error, result.content
    sent = fake_bridge.requests[0]["params"]
    assert sent["align_start"] is False
    default = await client.call_tool("set_automation", {"clip": CLIP, "param": "Frequency", "device": DEVICE,
                                                         "points": [{"time": 0, "norm": 0.2}]})
    assert not default.is_error
    assert fake_bridge.requests[1]["params"]["align_start"] is True
