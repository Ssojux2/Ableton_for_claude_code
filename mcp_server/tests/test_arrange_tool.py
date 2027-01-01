import pytest

pytestmark = pytest.mark.anyio

A = "live_set tracks 0 clip_slots 0 clip"
B = "live_set tracks 1 clip_slots 0 clip"


def arrange_handler(lengths=None, placed_length=None, arrangement=()):
    lengths = lengths or {}

    def handler(method, params):
        if method == "session.get":
            return {"signature": [4, 4]}
        if method == "clips.get":
            return {"length": lengths.get(params["clip"], 16.0), "is_arrangement": params["clip"] in arrangement}
        if method == "batch":
            return {"results": [
                {"ok": True, "result": {"start_time": op["params"]["start_beats"],
                                        "length": placed_length or lengths.get(op["params"]["clip"], 16.0)}}
                for op in params["ops"]], "completed": len(params["ops"]), "failed_at": None}
        if method == "lom.get":
            return {"props": {"back_to_arranger": False}}
        raise AssertionError(method)

    return handler


def batch_ops(fake_bridge):
    """Ops of the only batch sent."""
    sent, = [r for r in fake_bridge.requests if r["method"] == "batch"]
    return sent["params"]["ops"]


SECTIONS = [{"name": "intro", "bars": 4, "clips": [A]}, {"name": "verse", "bars": 8, "clips": [A, B]}]


async def test_arrange_fills_sections_in_one_batch(client, fake_bridge):
    fake_bridge.handler = arrange_handler()
    result = await client.call_tool("arrange_sections", {"sections": SECTIONS})
    assert not result.is_error, result.content
    assert fake_bridge.methods == ["session.get", "clips.get", "clips.get", "batch", "lom.get"]
    ops = batch_ops(fake_bridge)
    assert [(op["params"]["clip"], op["params"]["start_beats"]) for op in ops] == [
        (A, 0.0), (A, 16.0), (A, 32.0), (B, 16.0), (B, 32.0)]
    assert all(op["method"] == "clips.duplicate_to_arrangement" for op in ops)
    out = result.structured_content
    assert out["sections"][1] == {"name": "verse", "start_beats": 16.0, "length_beats": 32.0, "placed": 4}
    assert (out["undo_steps"], out["failed"], out["warnings"]) == (1, 0, [])


async def test_arrange_fill_false_and_start_bar(client, fake_bridge):
    fake_bridge.handler = arrange_handler()
    result = await client.call_tool("arrange_sections", {"sections": SECTIONS, "fill": False, "start_bar": 2,
                                                         "beats_per_bar": 3.0})
    assert "session.get" not in fake_bridge.methods
    ops = batch_ops(fake_bridge)
    assert [op["params"]["start_beats"] for op in ops] == [6.0, 18.0, 18.0]
    assert result.structured_content["beats_per_bar"] == 3.0


async def test_arrange_rejects_arrangement_clips(client, fake_bridge):
    fake_bridge.handler = arrange_handler(arrangement={B})
    result = await client.call_tool("arrange_sections", {"sections": SECTIONS})
    assert result.is_error
    assert "batch" not in fake_bridge.methods


async def test_arrange_chunks_past_64_copies(client, fake_bridge):
    fake_bridge.handler = arrange_handler(lengths={A: 4.0})
    result = await client.call_tool("arrange_sections", {"sections": [{"name": "long", "bars": 65, "clips": [A]}]})
    assert fake_bridge.methods.count("batch") == 2
    assert result.structured_content["undo_steps"] == 2
    assert result.structured_content["ops"] == 65


async def test_arrange_warns_on_unexpected_length(client, fake_bridge):
    fake_bridge.handler = arrange_handler(placed_length=8.0)
    result = await client.call_tool("arrange_sections", {"sections": SECTIONS[:1]})
    assert result.structured_content["warnings"]


async def test_arrange_long_clip_placed_once_with_warning(client, fake_bridge):
    fake_bridge.handler = arrange_handler(lengths={A: 32.0})
    result = await client.call_tool("arrange_sections", {"sections": SECTIONS[:1]})
    out = result.structured_content
    assert out["sections"][0]["placed"] == 1
    assert any("longer than the section" in w for w in out["warnings"])
