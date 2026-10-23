from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from ._common import Beats, SceneRef, TrackRef, call, tool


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
        """Transport control: play (optionally from position), stop, continue, stop_all_clips, undo, redo, tap_tempo.
        position in beats (play only).
        undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. undo/redo cannot run inside `batch`. Cmd+Z in Live is the same stack."""
        return call(ctx, "transport", locals())
