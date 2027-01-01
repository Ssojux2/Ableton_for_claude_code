from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from .. import guides
from ._common import ColorIndex, TrackRef, call, tool


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def create_track(
        ctx: Context,
        kind: Literal["midi", "audio", "return"],
        index: int = -1,
        name: str | None = None,
        color_index: ColorIndex | None = None,
    ) -> dict[str, Any]:
        """Create a MIDI, audio or return track at index (-1 = end).
        color_index 0-69.
        Returns the new track (same shape as get_track). One request = one undo step; use `batch` to group."""
        return call(ctx, "create_track", locals())

    @tool(mcp)
    def get_track(ctx: Context, track: TrackRef) -> dict[str, Any]:
        """Full track detail: mixer (volume/pan/sends with raw value + text), devices (with "guide" when the instrument has a guide), session and arrangement clips. arrangement_overridden = this track follows Session, not its Arrangement clips.
        track = index or path (return/master tracks via path). Times in beats.
        Read-only."""
        return guides.attach(ctx, "get_track", call(ctx, "get_track", locals()))

    @tool(mcp)
    def set_track(
        ctx: Context,
        track: TrackRef,
        name: str | None = None,
        color_index: ColorIndex | None = None,
        mute: bool | None = None,
        solo: bool | None = None,
        arm: bool | None = None,
        volume: Annotated[float | None, Field(ge=0, le=1)] = None,
        volume_db: float | None = None,
        pan: Annotated[float | None, Field(ge=-1, le=1)] = None,
        send_index: Annotated[int | None, Field(ge=0)] = None,
        send_value: Annotated[float | None, Field(ge=0, le=1)] = None,
        sends: Annotated[dict[str, Annotated[float, Field(ge=0, le=1)]] | None, Field(min_length=1)] = None,
        sends_db: Annotated[dict[str, float] | None, Field(min_length=1)] = None,
        crossfade_assign: Literal["A", "none", "B"] | None = None,
    ) -> dict[str, Any]:
        """Set track properties; only the given keys are written (volume and volume_db are exclusive).
        volume raw 0-1, volume_db in dB (e.g. -6), pan -1..1, sends {"0"|"A"|"A-Reverb": raw 0-1}, sends_db {"A-Reverb": -12}, send_index+send_value, color_index 0-69.
        Returns the track re-read after the change. One request = one undo step; use `batch` to group."""
        return call(ctx, "set_track", locals())

    @tool(mcp)
    def delete_track(ctx: Context, track: TrackRef) -> dict[str, Any]:
        """Delete a track or return track (not master).
        track = index or path.
        Destructive (undoable with transport undo); never runs inside `batch`."""
        return call(ctx, "delete_track", locals())

    @tool(mcp)
    def duplicate_track(ctx: Context, track: TrackRef) -> dict[str, Any]:
        """Duplicate a regular track; the copy is inserted right after it.
        track = index or path (return tracks are refused).
        Returns the new track. Live makes the copy its own undo step, also inside batch (one more Cmd+Z)."""
        return call(ctx, "duplicate_track", locals())
