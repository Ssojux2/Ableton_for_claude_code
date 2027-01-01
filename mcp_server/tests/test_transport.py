"""transport with position (phase-7.md 3.5): play first, then move the playhead, then read where it is."""

import pytest
from fake_bridge import FakeBridgeError

pytestmark = pytest.mark.anyio

PLAY = {"method": "session.transport", "params": {"action": "play"}}
GET = {"method": "session.get", "params": {}}


def put(position):
    return {"method": "session.set", "params": {"position": position}}


def state(time, tempo=120.0, is_playing=True):
    return {"tempo": tempo, "is_playing": is_playing, "time": time, "loop": {"on": False, "start": 0.0, "length": 4.0},
            "arrangement_overridden": False, "view": "session"}


def bridge(*reads):
    """session.get answers `reads` in order; the other methods answer a state that must not end up in the result."""
    left = list(reads)

    def handler(method, params):
        if method == "session.get":
            return left.pop(0)
        assert method in ("session.transport", "session.set")
        return {**state(-1.0), "changed": True, "pending": {"position": 1}, "note": "stale"}
    return handler


def structured(result):
    assert not result.is_error, result.content
    return result.structured_content


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


@pytest.mark.parametrize("action", ["undo", "redo", "tap_tempo"])
async def test_without_position_is_one_request(action, client, fake_bridge):
    fake_bridge.handler = lambda m, p: {**state(1.0), "changed": False}
    got = structured(await client.call_tool("transport", {"action": action}))
    assert got == {**state(1.0), "changed": False}  # the bridge result as is
    assert fake_bridge.requests == [{"method": "session.transport", "params": {"action": action}}]


async def test_play_from_position(client, fake_bridge):
    fake_bridge.handler = bridge(state(16.6))
    got = structured(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert fake_bridge.requests == [PLAY, put(16.0), GET]
    assert got == {**state(16.6), "changed": True, "position": {"requested": 16.0, "time": 16.6, "jumped": True}}


async def test_playhead_that_did_not_move_is_reported_not_raised(client, fake_bridge):
    fake_bridge.handler = bridge(state(1.4))
    got = structured(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert got["position"] == {"requested": 16.0, "time": 1.4, "jumped": False}
    assert fake_bridge.requests == [PLAY, put(16.0), GET]


@pytest.mark.parametrize(("read", "jumped"), [
    (state(16.0), True),
    (state(15.9995), True),                # the 0.001 beat of rounding
    (state(15.9), False),
    (state(20.0), True),                   # 120 BPM: 2 seconds are 4 beats
    (state(20.1), False),
    (state(18.0, tempo=30.0), True),       # 2 seconds are 1 beat here, the window is never under 2
    (state(18.1, tempo=30.0), False),
    (state(16.6, is_playing=False), False),
])
async def test_jumped_window(read, jumped, client, fake_bridge):
    fake_bridge.handler = bridge(read)
    got = structured(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert got["position"]["jumped"] is jumped


async def test_position_zero_is_not_written_when_play_started_there(client, fake_bridge):
    fake_bridge.handler = bridge(state(0.6))
    got = structured(await client.call_tool("transport", {"action": "play", "position": 0}))
    assert fake_bridge.requests == [PLAY, GET]
    assert got == {**state(0.6), "changed": True, "position": {"requested": 0.0, "time": 0.6, "jumped": True}}


async def test_position_zero_is_written_when_play_started_elsewhere(client, fake_bridge):
    fake_bridge.handler = bridge(state(33.0), state(0.7))
    got = structured(await client.call_tool("transport", {"action": "play", "position": 0}))
    assert fake_bridge.requests == [PLAY, GET, put(0.0), GET]
    assert got["time"] == 0.7
    assert got["position"] == {"requested": 0.0, "time": 0.7, "jumped": True}


@pytest.mark.parametrize("position", [4, 0])
async def test_position_needs_play(position, client, fake_bridge):
    text = error_text(await client.call_tool("transport", {"action": "stop", "position": position}))
    assert "position is only used with action='play'" in text
    assert fake_bridge.requests == []


NOT_MOVED = "playback started, but the playhead was not moved to {}: [-32004] busy"
NOT_READ_BACK = "playback started and position {} was written, but the state could not be read back: [-32004] busy"
NOT_READ = ("playback started, but the state could not be read, so position {} was neither checked nor written: "
            "[-32004] busy")


@pytest.mark.parametrize(("position", "sent", "message"), [
    (16, [PLAY, put(16.0)], NOT_MOVED),
    (16, [PLAY, put(16.0), GET], NOT_READ_BACK),
    (0, [PLAY, GET], NOT_READ),
    (0, [PLAY, GET, put(0.0)], NOT_MOVED),
    (0, [PLAY, GET, put(0.0), GET], NOT_READ_BACK),
])
async def test_failure_after_play_says_how_far_it_got(position, sent, message, client, fake_bridge):
    """The last request of `sent` fails; a first read that works finds the playhead at 33."""
    def handler(method, params):
        if len(fake_bridge.requests) == len(sent):
            raise FakeBridgeError(-32004, "busy")
        return state(33.0)

    fake_bridge.handler = handler
    text = error_text(await client.call_tool("transport", {"action": "play", "position": position}))
    assert message.format(float(position)) in text
    assert fake_bridge.requests == sent


async def test_failing_play_is_a_plain_error(client, fake_bridge):
    fake_bridge.handler = lambda m, p: (_ for _ in ()).throw(FakeBridgeError(-32004, "busy"))
    text = error_text(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert "[-32004] busy" in text and "playback started" not in text
    assert fake_bridge.requests == [PLAY]


@pytest.mark.parametrize("params", [{"action": "play"}, {"action": "play", "position": 8}, {"action": "stop"},
                                    {"action": "undo"}])
async def test_batch_refuses_transport(params, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [{"tool": "transport", "params": params}]}))
    assert "ops[0]: 'transport' cannot run inside batch; call it on its own. Nothing was run." in text
    assert fake_bridge.requests == []
