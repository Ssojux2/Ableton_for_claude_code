from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from ._common import (ARRANGEMENT_OVERRIDDEN, Beats, SceneRef, TrackRef, arrangement_overridden, call, forward,
                      get_client, tool)

MAIN_VIEWS = {"session": "Session", "arrangement": "Arranger"}  # tool value -> Live's view name
# Live applies these a tick later, so the state is read in a second request.
REREAD_ACTIONS = ("play", "stop", "continue", "stop_all_clips")


def _hand_over(ctx: Context, back_to_arrangement: bool | None, view: str | None, others: bool) -> dict[str, Any]:
    """view / back_to_arrangement of set_session_state (arrange-handover.md 4.2).

    Sent as lom.call / lom.set: an older bridge drops keys it does not know from session.set without an error.
    The view goes first, because that is the request an older bridge refuses; then nothing has changed yet.
    """
    if others:
        raise ToolError("view and back_to_arrangement cannot be combined with other keys: send those in a separate "
                        "call. Nothing was changed.")
    if back_to_arrangement is False:
        raise ToolError("back_to_arrangement only takes true: it presses Live's Back to Arrangement button. To give a "
                        "track to Session, launch a clip or scene (fire_clip, fire_scene). Nothing was changed.")
    if view is not None:
        try:
            forward(ctx, "lom.call", {"path": "live_app view", "method": "focus_view", "args": [MAIN_VIEWS[view]]})
        except ToolError as e:
            if "method not allowed" in str(e):
                raise ToolError("view needs a newer ClaudeBridge than the one Live has loaded. Nothing was changed. "
                                "Call again without view: back_to_arrangement=true works with this bridge, and the "
                                "user can switch the view with the Tab key. To make view work, open a new Live set "
                                f"(or restart Live) so the Remote Script reloads. ({e})") from e
            raise ToolError(f"view was not changed: {e}. Nothing was changed.") from e
    if back_to_arrangement:
        try:
            forward(ctx, "lom.set", {"path": "live_set", "prop": "back_to_arranger", "value": False})
        except ToolError as e:
            done = f"view is now '{view}', but " if view is not None else ""
            raise ToolError(f"{done}Back to Arrangement was not pressed: {e}") from e
    try:
        state = forward(ctx, "session.get")
    except ToolError as e:
        raise ToolError(f"the change was written, but the state could not be read back: {e}") from e
    out = {**state, "arrangement_overridden": arrangement_overridden(ctx, state)}
    warnings = []
    if back_to_arrangement and out["arrangement_overridden"]:
        warnings.append("back_to_arrangement was written but arrangement_overridden is still true; read "
                        "get_session_state again")
    if view is not None and "view" in out and out["view"] != view:
        warnings.append(f"view was written but Live reports '{out['view']}'; read get_session_state again")
    if warnings:
        out["warnings"] = warnings
    return out


def _near(state: dict[str, Any], position: float) -> bool:
    """Playing, and at most 2 seconds (never less than 2 beats) past `position`."""
    if not state.get("is_playing"):
        return False
    time, tempo = state.get("time"), state.get("tempo")
    if time is None or tempo is None:
        return False
    return position - 0.001 <= time <= position + max(2.0, tempo / 30)


def _play_from(ctx: Context, position: float) -> dict[str, Any]:
    """Start playback, then move the playhead: Live ignores a position written before play (phase-7.md 3.5)."""
    forward(ctx, "session.transport", {"action": "play"})
    # What to say when the next request fails: only how far this got, because the playhead may be right anyway.
    failure = f"playback started, but the state could not be read, so position {position} was neither checked nor written"
    try:
        # From 0 the song usually starts there by itself; writing 0 again would play the first beat twice.
        # Above 0 nothing is read before the write, so the start of the song sounds as briefly as possible.
        state = forward(ctx, "session.get") if position == 0 else None
        if state is None or not _near(state, position):
            failure = f"playback started, but the playhead was not moved to {position}"
            forward(ctx, "session.set", {"position": position})
            failure = f"playback started and position {position} was written, but the state could not be read back"
            state = forward(ctx, "session.get")
    except ToolError as e:
        raise ToolError(f"{failure}: {e}") from e
    out = {**state, "changed": True,
           "position": {"requested": position, "time": state.get("time"), "jumped": _near(state, position)},
           "arrangement_overridden": arrangement_overridden(ctx, state)}
    if out["arrangement_overridden"]:
        out["warnings"] = [ARRANGEMENT_OVERRIDDEN]
    return out


def _act_and_read(ctx: Context, action: str) -> dict[str, Any]:
    """Run a transport action, then read the state in a second request: in the same tick it is still the old one."""
    first = forward(ctx, "session.transport", {"action": action})
    try:
        state = forward(ctx, "session.get")
    except ToolError as e:
        raise ToolError(f"'{action}' was sent, but the state could not be read back: {e}") from e
    return {**state, "changed": first.get("changed")}


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def bridge_status(ctx: Context) -> dict[str, Any]:
        """Check that Live and the ClaudeBridge Remote Script are reachable.
        Returns bridge version, Live version and track count.
        Read-only."""
        result = call(ctx, "bridge_status", locals())
        # The bridge tells its version in the answer to `auth`, not in `ping`.
        return {**result, "bridge_version": (get_client(ctx).hello or {}).get("bridge_version")}

    @tool(mcp)
    def get_session_overview(
        ctx: Context,
        include_clips: bool = True,
        max_scenes: Annotated[int, Field(ge=0)] = 32,
    ) -> dict[str, Any]:
        """Compact summary of the whole set: tempo, scale, tracks, returns, master, scenes. Read this first.
        tracks[].clips = [[slot, name, length_beats]]; arr = arrangement clip count; vol/pan are display text; arrangement_overridden: true appears when launched Session clips keep tracks from playing the Arrangement.
        Read-only."""
        return call(ctx, "get_session_overview", locals())

    @tool(mcp)
    def get_session_state(ctx: Context) -> dict[str, Any]:
        """Song state: tempo, signature, transport, loop, metronome, record mode, scale, undo, selection, view ("session" | "arrangement"), arrangement_overridden.
        Times in beats. arrangement_overridden = Live's Back to Arrangement button is lit: a launched Session clip or scene keeps at least one track from playing its Arrangement clips (set_session_state back_to_arrangement=true gives it back). view and arrangement_overridden are missing on an older ClaudeBridge.
        Read-only."""
        return call(ctx, "get_session_state", locals())

    @tool(mcp)
    def set_session_state(
        ctx: Context,
        tempo: Annotated[float | None, Field(ge=20, le=999)] = None,
        signature_numerator: Annotated[int | None, Field(ge=1)] = None,
        signature_denominator: Annotated[int | None, Field(ge=1)] = None,
        metronome: bool | None = None,
        loop: bool | None = None,
        loop_start: Annotated[float | None, Field(ge=0)] = None,
        loop_length: Annotated[float | None, Field(gt=0)] = None,
        record_mode: bool | None = None,
        root_note: Annotated[int | None, Field(ge=0, le=11)] = None,
        scale_name: str | None = None,
        position: Beats | None = None,
        selected_track: TrackRef | None = None,
        selected_scene: SceneRef | None = None,
        back_to_arrangement: bool | None = None,
        view: Literal["session", "arrangement"] | None = None,
    ) -> dict[str, Any]:
        """Set song properties (only given keys); returns the state re-read after the change.
        tempo 20-999 BPM, root_note 0-11 (0=C), scale_name e.g. 'Minor', loop/position in beats. loop/record_mode/position apply next tick ("pending"; re-read). record_mode=true starts recording.
        view="arrangement"|"session" switches Live's main view. back_to_arrangement=true presses Back to Arrangement: every track that follows a launched Session clip plays its Arrangement clips again (those Session clips stop). These two go alone or together, never with other keys or inside batch; check view and arrangement_overridden (false) in the result."""
        args = {k: v for k, v in locals().items() if k != "ctx"}
        if back_to_arrangement is None and view is None:
            return call(ctx, "set_session_state", args)
        others = any(v is not None for k, v in args.items() if k not in ("back_to_arrangement", "view"))
        return _hand_over(ctx, back_to_arrangement, view, others)

    @tool(mcp)
    def transport(
        ctx: Context,
        action: Literal["play", "stop", "continue", "stop_all_clips", "undo", "redo", "tap_tempo"],
        position: Beats | None = None,
    ) -> dict[str, Any]:
        """Transport control: play, stop, continue, stop_all_clips, undo, redo, tap_tempo. Never runs inside `batch`. play/stop/continue/stop_all_clips return the state read back in a second request.
        position (beats, play only): Live starts at its own start point and the playhead is then moved there, so the start of the song may sound for about 0.4 s. The result has position {requested, time, jumped}; check jumped. It also has arrangement_overridden: if true, tracks that follow Session do not play the Arrangement (warnings says how to give them back).
        undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. Cmd+Z in Live is the same stack."""
        if position is None:
            if action in REREAD_ACTIONS:
                return _act_and_read(ctx, action)
            return call(ctx, "transport", {"action": action})
        if action != "play":
            raise ToolError("position is only used with action='play'")
        return _play_from(ctx, position)
