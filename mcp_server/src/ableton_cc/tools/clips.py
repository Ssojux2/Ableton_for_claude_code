from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from ._common import Beats, ClipPath, ColorIndex, Length, Path, TrackRef, call, tool


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def create_session_clip(
        ctx: Context,
        track: TrackRef,
        slot: Annotated[int, Field(ge=0)],
        length_beats: Length,
        name: str | None = None,
        replace: bool = False,
    ) -> dict[str, Any]:
        """Create an empty MIDI clip in a Session clip slot (MIDI tracks only).
        length_beats in beats (4/4: 1 bar = 4.0); replace=true overwrites an existing clip.
        Returns the new clip with its path. One request = one undo step; use `batch` to group."""
        return call(ctx, "create_session_clip", locals())

    @tool(mcp)
    def create_arrangement_clip(
        ctx: Context,
        track: TrackRef,
        start_beats: Beats,
        length_beats: Length,
        name: str | None = None,
    ) -> dict[str, Any]:
        """Create an empty MIDI clip in the Arrangement (MIDI tracks only).
        start_beats/length_beats in beats from the song start.
        Returns the new clip with its path. One request = one undo step; use `batch` to group."""
        return call(ctx, "create_arrangement_clip", locals())

    @tool(mcp)
    def get_clip(ctx: Context, clip: ClipPath) -> dict[str, Any]:
        """Clip detail: name, length, loop, markers, mute, color, play state, note_count (MIDI).
        All times in beats.
        Read-only."""
        return call(ctx, "get_clip", locals())

    @tool(mcp)
    def set_clip(
        ctx: Context,
        clip: ClipPath,
        name: str | None = None,
        color_index: ColorIndex | None = None,
        looping: bool | None = None,
        loop_start: Beats | None = None,
        loop_end: Beats | None = None,
        start_marker: Beats | None = None,
        end_marker: Beats | None = None,
        muted: bool | None = None,
    ) -> dict[str, Any]:
        """Set clip properties; only the given keys are written (loop_end must be > loop_start).
        loop/markers in beats within the clip; color_index 0-69.
        Returns the clip re-read after the change. One request = one undo step; use `batch` to group."""
        return call(ctx, "set_clip", locals())

    @tool(mcp)
    def delete_clip(ctx: Context, clip: ClipPath) -> dict[str, Any]:
        """Delete a Session or Arrangement clip.
        clip = clip path.
        Destructive (undoable with transport undo); never runs inside `batch`."""
        return call(ctx, "delete_clip", locals())

    @tool(mcp)
    def fire_clip(ctx: Context, slot: Path, action: Literal["fire", "stop"] = "fire") -> dict[str, Any]:
        """Launch or stop a Session clip slot (a clip path also works; Arrangement clips are refused).
        Quantized like a click in Live.
        Starts/stops playback of that slot; returns its play state. That track then follows Session, not the Arrangement, until set_session_state back_to_arrangement=true."""
        return call(ctx, "fire_clip", locals())

    @tool(mcp)
    def duplicate_clip_to_arrangement(ctx: Context, clip: ClipPath, start_beats: Beats) -> dict[str, Any]:
        """Copy a Session clip into its track's Arrangement at start_beats.
        start_beats in beats from the song start.
        Returns the new Arrangement clip. One request = one undo step; use `batch` to group."""
        return call(ctx, "duplicate_clip_to_arrangement", locals())
