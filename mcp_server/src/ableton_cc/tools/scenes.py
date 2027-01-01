from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from ._common import ColorIndex, SceneRef, call, tool


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def create_scene(ctx: Context, index: int = -1, name: str | None = None) -> dict[str, Any]:
        """Create a scene at index (-1 = end).
        clips in the result = [[track_index, name, length_beats]].
        Returns the new scene. One request = one undo step; use `batch` to group."""
        return call(ctx, "create_scene", locals())

    @tool(mcp)
    def set_scene(
        ctx: Context,
        scene: SceneRef,
        name: str | None = None,
        color_index: ColorIndex | None = None,
        tempo: Annotated[float | None, Field(ge=20, le=999)] = None,
        tempo_enabled: bool | None = None,
    ) -> dict[str, Any]:
        """Set scene name, color, or launch tempo; only the given keys are written.
        scene = index or path; color_index 0-69; tempo in BPM (applies when tempo_enabled).
        Returns the scene re-read after the change. One request = one undo step; use `batch` to group."""
        return call(ctx, "set_scene", locals())

    @tool(mcp)
    def delete_scene(ctx: Context, scene: SceneRef) -> dict[str, Any]:
        """Delete a scene and the clips in its row.
        scene = index or path.
        Destructive (undoable with transport undo); never runs inside `batch`."""
        return call(ctx, "delete_scene", locals())

    @tool(mcp)
    def duplicate_scene(ctx: Context, scene: SceneRef) -> dict[str, Any]:
        """Duplicate a scene with its clips; the copy is inserted right after it.
        scene = index or path.
        Returns the new scene. Live makes the copy its own undo step, also inside batch (one more Cmd+Z)."""
        return call(ctx, "duplicate_scene", locals())

    @tool(mcp)
    def fire_scene(ctx: Context, scene: SceneRef) -> dict[str, Any]:
        """Launch a scene (all its clip slots), quantized like a click in Live.
        scene = index or path.
        Starts playback; returns whether the song is playing. Its tracks then follow Session, not the Arrangement, until set_session_state back_to_arrangement=true."""
        return call(ctx, "fire_scene", locals())
