"""Going from Session to the Arrangement (docs/design/arrange-handover.md 7.2): which requests are sent, in which
order, what the result says, and what an older bridge (no arrangement_overridden, no focus_view) gets."""

import pytest
from fake_bridge import FakeBridgeError

from ableton_cc.tools._common import ARRANGEMENT_OVERRIDDEN
from ableton_cc.tools.automation import ARRANGEMENT_CLEAR, ARRANGEMENT_GET, ARRANGEMENT_SET, START_VALUE_WRITTEN

pytestmark = pytest.mark.anyio

SET = {"method": "lom.set", "params": {"path": "live_set", "prop": "back_to_arranger", "value": False}}
GET = {"method": "session.get", "params": {}}
READ = {"method": "lom.get", "params": {"path": "live_set", "props": ["back_to_arranger"]}}
PLAY = {"method": "session.transport", "params": {"action": "play"}}

CLIP = "live_set tracks 0 clip_slots 0 clip"
OLD = {"tempo": 120.0, "is_playing": False, "time": 0.0}  # the state of bridge 0.3.0
STILL_LIT = "back_to_arrangement was written but arrangement_overridden is still true; read get_session_state again"
COMBINED = ("view and back_to_arrangement cannot be combined with other keys: send those in a separate call. "
            "Nothing was changed.")
ONLY_TRUE = ("back_to_arrangement only takes true: it presses Live's Back to Arrangement button. To give a track to "
             "Session, launch a clip or scene (fire_clip, fire_scene). Nothing was changed.")
OLD_BRIDGE = ("view needs a newer ClaudeBridge than the one Live has loaded. Nothing was changed. Call again without "
              "view: back_to_arrangement=true works with this bridge, and the user can switch the view with the Tab "
              "key. To make view work, open a new Live set (or restart Live) so the Remote Script reloads. "
              "([-32602] method not allowed: View.focus_view)")
IN_BATCH = ("ops[1] (set_session_state): view and back_to_arrangement cannot run inside batch; call set_session_state "
            "on its own. Nothing was run.")


def focus(name):
    return {"method": "lom.call", "params": {"path": "live_app view", "method": "focus_view", "args": [name]}}


def new(overridden=False, view="session", **extra):
    """The state of a reloaded bridge."""
    return {**OLD, "arrangement_overridden": overridden, "view": view, **extra}


class Live:
    """Answers by method. An exception is raised; `lit` is what lom.get reads for back_to_arranger."""

    def __init__(self, state=None, lit=False, **answers):
        self.answers = {"session.get": state if state is not None else new(), "lom.set": {"value": True},
                        "lom.call": {"result": None}, "lom.get": {"props": {"back_to_arranger": lit}},
                        "session.set": {}, "session.transport": {**OLD, "stale": True, "changed": True}}
        self.answers.update({k.replace("_", ".", 1): v for k, v in answers.items()})

    def __call__(self, method, params):
        answer = self.answers[method]
        if isinstance(answer, Exception):
            raise answer
        return answer


BUSY = FakeBridgeError(-32004, "busy")


def structured(result):
    assert not result.is_error, result.content
    return result.structured_content


def error_text(result) -> str:
    assert result.is_error
    return " ".join(getattr(c, "text", "") for c in result.content)


# --------------------------------------------------------------- set_session_state


async def test_back_to_arrangement(client, fake_bridge):
    fake_bridge.handler = Live(new(view="arrangement"))
    got = structured(await client.call_tool("set_session_state", {"back_to_arrangement": True}))
    assert fake_bridge.requests == [SET, GET]
    assert got == new(view="arrangement")


@pytest.mark.parametrize("lit", [False, True])
async def test_back_to_arrangement_on_an_older_bridge(lit, client, fake_bridge):
    fake_bridge.handler = Live(OLD, lit=lit)
    got = structured(await client.call_tool("set_session_state", {"back_to_arrangement": True}))
    assert fake_bridge.requests == [SET, GET, READ]
    assert got == {**OLD, "arrangement_overridden": lit, **({"warnings": [STILL_LIT]} if lit else {})}


@pytest.mark.parametrize(("view", "name"), [("arrangement", "Arranger"), ("session", "Session")])
async def test_view(view, name, client, fake_bridge):
    fake_bridge.handler = Live(new(overridden=True, view=view))
    got = structured(await client.call_tool("set_session_state", {"view": view}))
    assert fake_bridge.requests == [focus(name), GET]
    assert got == new(overridden=True, view=view)  # no warning: nobody asked to give the tracks back


async def test_view_and_back_to_arrangement(client, fake_bridge):
    fake_bridge.handler = Live(new(view="arrangement"))
    got = structured(await client.call_tool("set_session_state", {"view": "arrangement", "back_to_arrangement": True}))
    assert fake_bridge.requests == [focus("Arranger"), SET, GET]
    assert got == new(view="arrangement")


async def test_view_on_an_older_bridge_changes_nothing(client, fake_bridge):
    fake_bridge.handler = Live(OLD, lom_call=FakeBridgeError(-32602, "method not allowed: View.focus_view"))
    text = error_text(await client.call_tool("set_session_state", {"view": "arrangement", "back_to_arrangement": True}))
    assert OLD_BRIDGE in text
    assert fake_bridge.requests == [focus("Arranger")]


@pytest.mark.parametrize(("args", "message"), [
    ({"back_to_arrangement": True, "tempo": 120}, COMBINED),
    ({"view": "session", "position": 0}, COMBINED),
    ({"view": "session", "loop": False}, COMBINED),
    ({"back_to_arrangement": True, "root_note": 0}, COMBINED),
    ({"back_to_arrangement": False}, ONLY_TRUE),
    ({"back_to_arrangement": False, "view": "arrangement"}, ONLY_TRUE),
])
async def test_refused_before_sending(args, message, client, fake_bridge):
    assert message in error_text(await client.call_tool("set_session_state", args))
    assert fake_bridge.requests == []


async def test_what_did_not_take_effect_is_a_warning(client, fake_bridge):
    fake_bridge.handler = Live(new(overridden=True, view="session"))
    got = structured(await client.call_tool("set_session_state", {"view": "arrangement", "back_to_arrangement": True}))
    assert got == new(overridden=True, view="session", warnings=[
        STILL_LIT, "view was written but Live reports 'session'; read get_session_state again"])


@pytest.mark.parametrize(("args", "failing", "sent", "message"), [
    ({"view": "session"}, "lom_call", [focus("Session")], "view was not changed: [-32004] busy. Nothing was changed."),
    ({"view": "arrangement", "back_to_arrangement": True}, "lom_set", [focus("Arranger"), SET],
     "view is now 'arrangement', but Back to Arrangement was not pressed: [-32004] busy"),
    ({"back_to_arrangement": True}, "lom_set", [SET], "Back to Arrangement was not pressed: [-32004] busy"),
    ({"back_to_arrangement": True}, "session_get", [SET, GET],
     "the change was written, but the state could not be read back: [-32004] busy"),
])
async def test_failures_say_how_far_it_got(args, failing, sent, message, client, fake_bridge):
    fake_bridge.handler = Live(**{failing: BUSY})
    text = error_text(await client.call_tool("set_session_state", args))
    assert message in text
    assert ("view is now" in text) == ("view is now" in message)
    assert fake_bridge.requests == sent


async def test_back_to_arranger_that_cannot_be_read(client, fake_bridge):
    fake_bridge.handler = Live(OLD, lom_get=BUSY)
    got = structured(await client.call_tool("set_session_state", {"back_to_arrangement": True}))
    assert got == {**OLD, "arrangement_overridden": None}


# --------------------------------------------------------------------------- batch


@pytest.mark.parametrize("params", [{"view": "arrangement"}, {"back_to_arrangement": True},
                                    {"back_to_arrangement": False}, {"tempo": 90, "view": "session"}])
async def test_batch_refuses_the_new_keys(params, client, fake_bridge):
    text = error_text(await client.call_tool("batch", {"ops": [
        {"tool": "create_track", "params": {"kind": "midi"}}, {"tool": "set_session_state", "params": params}]}))
    assert IN_BATCH in text
    assert fake_bridge.requests == []


async def test_batch_null_keys_are_dropped(client, fake_bridge):
    fake_bridge.handler = lambda m, p: {"results": [{"ok": True, "result": {}}]}
    structured(await client.call_tool("batch", {"ops": [{"tool": "set_session_state", "params": {
        "tempo": 90, "view": None, "back_to_arrangement": None}}]}))
    assert fake_bridge.requests == [{"method": "batch", "params": {
        "ops": [{"method": "session.set", "params": {"tempo": 90}}], "stop_on_error": True}}]


# ----------------------------------------------------------------------- transport


@pytest.mark.parametrize("action", ["play", "stop", "continue", "stop_all_clips"])
@pytest.mark.parametrize("state", [new(overridden=True), OLD])
async def test_transport_reads_the_state_in_a_second_request(state, action, client, fake_bridge):
    fake_bridge.handler = Live(state)
    got = structured(await client.call_tool("transport", {"action": action}))
    assert fake_bridge.requests == [{"method": "session.transport", "params": {"action": action}}, GET]
    assert got == {**state, "changed": True}  # no warning: it may be meant to play Session


async def test_transport_second_request_fails(client, fake_bridge):
    fake_bridge.handler = Live(session_get=BUSY)
    text = error_text(await client.call_tool("transport", {"action": "stop"}))
    assert "'stop' was sent, but the state could not be read back: [-32004] busy" in text


async def test_transport_first_request_fails(client, fake_bridge):
    fake_bridge.handler = Live(session_transport=BUSY)
    text = error_text(await client.call_tool("transport", {"action": "stop"}))
    assert "[-32004] busy" in text and "was sent" not in text
    assert fake_bridge.methods == ["session.transport"]


PUT = {"method": "session.set", "params": {"position": 16.0}}
POSITION = {"requested": 16.0, "time": 16.5, "jumped": True}


async def test_play_from_position_warns_when_overridden(client, fake_bridge):
    state = new(overridden=True, is_playing=True, time=16.5)
    fake_bridge.handler = Live(state)
    got = structured(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert fake_bridge.requests == [PLAY, PUT, GET]
    assert got == {**state, "changed": True, "position": POSITION, "warnings": [ARRANGEMENT_OVERRIDDEN]}


@pytest.mark.parametrize(("answer", "overridden"), [
    ({"props": {"back_to_arranger": True}}, True), ({"props": {"back_to_arranger": False}}, False), (BUSY, None),
    ({"props": {"back_to_arranger": 1}}, None), ({"props": {}}, None), ({}, None),
])
async def test_play_from_position_on_an_older_bridge(answer, overridden, client, fake_bridge):
    state = {**OLD, "is_playing": True, "time": 16.5}
    fake_bridge.handler = Live(state, lom_get=answer)
    got = structured(await client.call_tool("transport", {"action": "play", "position": 16}))
    assert fake_bridge.requests == [PLAY, PUT, GET, READ]
    assert got == {**state, "changed": True, "position": POSITION, "arrangement_overridden": overridden,
                   **({"warnings": [ARRANGEMENT_OVERRIDDEN]} if overridden else {})}


# ---------------------------------------------------------------- arrange_sections


@pytest.mark.parametrize(("answer", "overridden"), [
    ({"props": {"back_to_arranger": True}}, True), ({"props": {"back_to_arranger": False}}, False), (BUSY, None)])
async def test_arrange_sections(answer, overridden, client, fake_bridge):
    fake_bridge.handler = Live({"signature": [4, 4]}, lom_get=answer, clips_get={"length": 16.0},
                               batch={"results": [{"ok": True, "result": {"start_time": 0.0, "length": 16.0}}]})
    got = structured(await client.call_tool("arrange_sections", {"sections": [
        {"name": "intro", "bars": 4, "clips": [CLIP]}]}))
    assert fake_bridge.methods == ["session.get", "clips.get", "batch", "lom.get"]
    assert fake_bridge.requests[-1] == READ
    assert got["arrangement_overridden"] is overridden
    assert got["warnings"] == ([ARRANGEMENT_OVERRIDDEN] if overridden else [])
    assert got["failed"] == 0


# ------------------------------------------------------------------------- lom_set

STALE = "value was read in the same tick as the write and may be stale; read it again with lom_get"
BACK = ("back_to_arranger is true while Session overrides the Arrangement. Writing false presses Back to Arrangement; "
        "writing true does nothing. set_session_state back_to_arrangement=true does the same.")


def lom_set_result(prop, value):
    return {"path": "live_set", "prop": prop, "value": value}


@pytest.mark.parametrize(("prop", "answer", "value", "note"), [
    ("loop", {"props": {"loop": True}}, True, None),
    ("loop", {"props": {"loop": None}}, None, None),
    ("loop", BUSY, False, STALE),
    ("loop", {"path": "live_set", "type": None, "value": None}, False, STALE),
    ("back_to_arranger", {"props": {"back_to_arranger": True}}, True, BACK),
    ("back_to_arranger", BUSY, False, BACK),
])
async def test_lom_set_reads_back(prop, answer, value, note, client, fake_bridge):
    fake_bridge.handler = Live(lom_set=lom_set_result(prop, False), lom_get=answer)
    got = structured(await client.call_tool("lom_set", {"path": "live_set", "prop": prop, "value": True}))
    assert fake_bridge.requests == [
        {"method": "lom.set", "params": {"path": "live_set", "prop": prop, "value": True}},
        {"method": "lom.get", "params": {"path": "live_set", "props": [prop]}}]
    assert got == {**lom_set_result(prop, value), **({"note": note} if note else {})}


async def test_lom_set_that_fails_is_not_read_back(client, fake_bridge):
    fake_bridge.handler = Live(lom_set=FakeBridgeError(-32602, "value: 'loop' is a bool"))
    text = error_text(await client.call_tool("lom_set", {"path": "live_set", "prop": "loop", "value": 2}))
    assert "[-32602] value: 'loop' is a bool" in text
    assert fake_bridge.methods == ["lom.set"]


# --------------------------------------------- envelope tools on an Arrangement clip

ARR = "live_set tracks 0 arrangement_clips 0"
DETAIL = "live_set view detail_clip"  # the path does not say which kind of clip it is
VOLUME = "live_set tracks 0 mixer_device volume"
REFUSED = "Not a session clip or parameter belongs to another track."
LIVE_REFUSES = FakeBridgeError(-32003, f"{REFUSED} (the parameter must belong to the clip's track)",
                               {"type": "RuntimeError", "message": REFUSED})
ORIGINAL = (f"[-32003] {REFUSED} (the parameter must belong to the clip's track): RuntimeError: {REFUSED}")
CLIP_READ = {"method": "clips.get", "params": {"clip": DETAIL}}
# (clip, answer to clips.get, is it an Arrangement clip, is clips.get sent)
CLIPS = [
    (ARR, None, True, False),
    (CLIP, None, False, False),
    (DETAIL, {"is_arrangement": True}, True, True),
    (DETAIL, {"is_arrangement": False}, False, True),
    (DETAIL, BUSY, False, True),
]


def envelope_args(clip, **extra):
    return {"clip": clip, "param": VOLUME, "points": [{"time": 0, "norm": 0.2}, {"time": 4, "norm": 0.8}], **extra}


@pytest.mark.parametrize(("clip", "answer", "arrangement", "read"), CLIPS)
async def test_set_automation_is_refused_before_sending(clip, answer, arrangement, read, client, fake_bridge):
    written = {"param": VOLUME, "steps_written": 2}
    fake_bridge.handler = Live(automation_set=written, clips_get=answer)
    result = await client.call_tool("set_automation", envelope_args(clip))
    if arrangement:
        text = error_text(result)
        assert text.endswith(f"{ARRANGEMENT_SET}Nothing was changed.")
    else:
        assert structured(result) == written
    assert fake_bridge.requests[:read] == [CLIP_READ] * read
    assert fake_bridge.methods[read:] == ([] if arrangement else ["automation.set"])


@pytest.mark.parametrize(("clip", "answer", "read"), [(CLIP, None, 0), (DETAIL, {"is_arrangement": False}, 1)])
async def test_set_automation_error_on_a_session_clip_stays_as_it_is(clip, answer, read, client, fake_bridge):
    fake_bridge.handler = Live(automation_set=LIVE_REFUSES, clips_get=answer)
    text = error_text(await client.call_tool("set_automation", envelope_args(clip)))
    assert ORIGINAL in text and "Arrangement clips cannot" not in text
    assert fake_bridge.methods == ["clips.get"] * read + ["automation.set"]


def unknown_at_first(second, refusal=LIVE_REFUSES):
    """The clip cannot be read before the write; `second` answers the read after it."""
    reads = [BUSY, second]

    def handler(method, params):
        answer = reads.pop(0) if method == "clips.get" else {"automation.set": refusal}[method]
        if isinstance(answer, Exception):
            raise answer
        return answer
    return handler


@pytest.mark.parametrize(("extra", "said"), [
    ({}, START_VALUE_WRITTEN), ({"align_start": False}, "Nothing was changed."),
    ({"points": [{"time": 1, "norm": 0.5}]}, "Nothing was changed.")])
async def test_set_automation_refused_by_live_after_all(extra, said, client, fake_bridge):
    fake_bridge.handler = unknown_at_first({"is_arrangement": True})
    text = error_text(await client.call_tool("set_automation", envelope_args(DETAIL, **extra)))
    assert f"{ARRANGEMENT_SET}{said} ({ORIGINAL})" in text
    assert fake_bridge.methods == ["clips.get", "automation.set", "clips.get"]


@pytest.mark.parametrize("second", [BUSY, {"is_arrangement": False}])
async def test_set_automation_refused_by_live_for_an_unknown_clip(second, client, fake_bridge):
    fake_bridge.handler = unknown_at_first(second)
    text = error_text(await client.call_tool("set_automation", envelope_args(DETAIL)))
    assert ORIGINAL in text and "Arrangement clips cannot" not in text


async def test_set_automation_refusal_of_a_newer_bridge_is_not_wrapped(client, fake_bridge):
    message = ("Arrangement clips cannot take envelopes (Live refuses). Write the envelope on a Session clip, then copy "
               "it with duplicate_clip_to_arrangement or arrange_sections. Nothing was changed.")
    fake_bridge.handler = unknown_at_first(BUSY, FakeBridgeError(-32602, message))
    text = error_text(await client.call_tool("set_automation", envelope_args(DETAIL)))
    assert text.endswith(f"[-32602] {message}") and text.count("Arrangement clips cannot") == 1
    assert fake_bridge.methods == ["clips.get", "automation.set"]


@pytest.mark.parametrize(("clip", "answer", "arrangement", "read"), CLIPS)
async def test_get_automation_that_finds_nothing(clip, answer, arrangement, read, client, fake_bridge):
    found = {"param": VOLUME, "exists": False}
    fake_bridge.handler = Live(automation_get=found, clips_get=answer)
    got = structured(await client.call_tool("get_automation", {"clip": clip, "param": VOLUME}))
    assert got == {**found, **({"note": ARRANGEMENT_GET} if arrangement else {})}
    assert fake_bridge.methods == ["automation.get"] + ["clips.get"] * read


async def test_get_automation_that_exists_is_one_request(client, fake_bridge):
    found = {"param": VOLUME, "exists": True, "points": []}
    fake_bridge.handler = Live(automation_get=found)
    assert structured(await client.call_tool("get_automation", {"clip": DETAIL, "param": VOLUME})) == found
    assert fake_bridge.methods == ["automation.get"]


@pytest.mark.parametrize("target", [{"param": VOLUME}, {"all": True}])
@pytest.mark.parametrize(("clip", "answer", "arrangement", "read"), CLIPS)
async def test_clear_automation(clip, answer, arrangement, read, target, client, fake_bridge):
    cleared = {"cleared": "x", "exists_after": False}
    fake_bridge.handler = Live(automation_clear=cleared, clips_get=answer)
    got = structured(await client.call_tool("clear_automation", {"clip": clip, **target}))
    assert got == {**cleared, **({"note": ARRANGEMENT_CLEAR} if arrangement else {})}
    assert fake_bridge.methods == ["automation.clear"] + ["clips.get"] * read
