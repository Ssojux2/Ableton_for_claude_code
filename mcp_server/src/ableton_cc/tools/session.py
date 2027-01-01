from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from ._common import Beats, SceneRef, TrackRef, call, forward, tool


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
    return {**state, "changed": True,
            "position": {"requested": position, "time": state.get("time"), "jumped": _near(state, position)}}


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def bridge_status(ctx: Context) -> dict[str, Any]:
        """Check that Live and the ClaudeBridge Remote Script are reachable.
        Returns bridge version, Live version and track count.
        Read-only."""
        return call(ctx, "bridge_status", locals())

    @tool(mcp)
    def get_session_overview(
        ctx: Context,
        include_clips: bool = True,
        max_scenes: Annotated[int, Field(ge=0)] = 32,
    ) -> dict[str, Any]:
        """Compact summary of the whole set: tempo, scale, tracks, returns, master, scenes. Read this first.
        tracks[].clips = [[slot, name, length_beats]]; arr = arrangement clip count; vol/pan are display text.
        Read-only."""
        return call(ctx, "get_session_overview", locals())

    @tool(mcp)
    def get_session_state(ctx: Context) -> dict[str, Any]:
        """Song state: tempo, signature, transport, loop, metronome, record mode, scale, undo, selection.
        Times in beats.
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
    ) -> dict[str, Any]:
        """Set song properties (only given keys); returns the state re-read after the change.
        tempo 20-999 BPM, root_note 0-11 (0=C), scale_name e.g. 'Minor', loop/position in beats.
        loop/record_mode/position apply next tick ("pending"; re-read). record_mode=true starts recording."""
        return call(ctx, "set_session_state", locals())

    @tool(mcp)
    def transport(
        ctx: Context,
        action: Literal["play", "stop", "continue", "stop_all_clips", "undo", "redo", "tap_tempo"],
        position: Beats | None = None,
    ) -> dict[str, Any]:
        """Transport control: play, stop, continue, stop_all_clips, undo, redo, tap_tempo. Never runs inside `batch`.
        position (beats, play only): Live starts at its own start point and the playhead is then moved there, so the start of the song may sound for about 0.4 s. The result has position {requested, time, jumped}; check jumped.
        undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. Cmd+Z in Live is the same stack."""
        if position is None:
            return call(ctx, "transport", {"action": action})
        if action != "play":
            raise ToolError("position is only used with action='play'")
        return _play_from(ctx, position)
