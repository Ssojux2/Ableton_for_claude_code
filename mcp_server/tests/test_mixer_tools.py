"""get_meters sampling and mixer/routing forwarding (phase-3.md 7.3, 9.2)."""

import pytest

pytestmark = pytest.mark.anyio

LEVELS = [0.2, 0.5, 0.3]


def meters_handler(playing=True):
    calls = {"n": 0}

    def handler(method, params):
        if method == "tracks.meters":
            k = calls["n"]
            calls["n"] += 1
            lv = LEVELS[k % len(LEVELS)]
            return {
                "tracks": [{"i": 0, "name": "Bass", "l": lv, "r": lv / 2, "level": lv},
                           {"i": 1, "name": "Keys", "l": 0.0, "r": 0.0, "level": 0.0}],
                "returns": [{"i": 0, "name": "A-Reverb", "l": 0.1 * (k + 1), "r": 0.05, "level": 0.1 * (k + 1)}],
                "master": {"l": lv + 0.1, "r": lv, "level": lv + 0.1},
            }
        if method == "session.get":
            return {"is_playing": playing, "tempo": 120.0}
        raise AssertionError(method)

    return handler


async def test_get_meters_samples_and_aggregates(client, fake_bridge):
    fake_bridge.handler = meters_handler()
    result = await client.call_tool("get_meters", {"samples": 3, "interval_ms": 50, "tracks": [0, 1]})
    assert not result.is_error, result.content
    assert fake_bridge.methods == ["tracks.meters"] * 3 + ["session.get"]
    assert fake_bridge.requests[0]["params"] == {"tracks": [0, 1], "returns": True, "master": True}
    out = result.structured_content
    assert out["samples"] == 3 and out["playing"] is True
    bass, keys = out["tracks"]
    assert bass["i"] == 0 and bass["name"] == "Bass"
    assert bass["peak"] == max(LEVELS)
    assert bass["avg"] == pytest.approx(sum(LEVELS) / 3, abs=1e-4)
    assert bass["l"] == 0.5 and bass["r"] == 0.25
    assert keys == {"i": 1, "name": "Keys", "peak": 0.0, "avg": 0.0, "l": 0.0, "r": 0.0}
    assert out["returns"][0]["peak"] == pytest.approx(0.3) and out["returns"][0]["name"] == "A-Reverb"
    assert out["master"]["peak"] == pytest.approx(0.6) and out["master"]["r"] == 0.5
    assert "i" not in out["master"]


async def test_get_meters_without_returns_and_master(client, fake_bridge):
    fake_bridge.handler = meters_handler(playing=False)
    out = (await client.call_tool("get_meters", {"samples": 1, "returns": False, "master": False})).structured_content
    assert fake_bridge.methods == ["tracks.meters", "session.get"]
    assert fake_bridge.requests[0]["params"] == {"returns": False, "master": False}
    assert "returns" not in out and "master" not in out and out["playing"] is False


@pytest.mark.parametrize("args", [{"samples": 0}, {"samples": 21}, {"interval_ms": 10}, {"interval_ms": 600}])
async def test_get_meters_limits(args, client, fake_bridge):
    assert (await client.call_tool("get_meters", args)).is_error
    assert fake_bridge.requests == []


async def test_get_meters_refused_in_batch(client, fake_bridge):
    result = await client.call_tool("batch", {"ops": [{"tool": "get_meters", "params": {}}]})
    assert result.is_error and fake_bridge.requests == []


async def test_set_track_sends_db_forwarded(client, fake_bridge):
    result = await client.call_tool("set_track", {"track": 2, "sends_db": {"A-Reverb": -12.0, "B": -18}})
    assert not result.is_error, result.content
    assert fake_bridge.requests == [{"method": "tracks.set",
                                     "params": {"track": 2, "sends_db": {"A-Reverb": -12.0, "B": -18.0}}}]


async def test_set_track_sends_raw_range_checked(client, fake_bridge):
    assert (await client.call_tool("set_track", {"track": 0, "sends": {"0": 1.5}})).is_error
    assert (await client.call_tool("set_track", {"track": 0, "crossfade_assign": "C"})).is_error
    assert fake_bridge.requests == []


async def test_set_track_sends_in_batch(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [], "completed": 1, "failed_at": None}
    result = await client.call_tool("batch", {"ops": [
        {"tool": "set_track", "params": {"track": 0, "sends_db": {"A": -10}, "volume_db": -6}}]})
    assert not result.is_error, result.content
    assert fake_bridge.requests[0]["params"]["ops"] == [
        {"method": "tracks.set", "params": {"track": 0, "sends_db": {"A": -10}, "volume_db": -6}}]


async def test_routing_monitor_literal(client, fake_bridge):
    assert (await client.call_tool("set_track_routing", {"track": 0, "monitor": "on"})).is_error
    assert fake_bridge.requests == []
