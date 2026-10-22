"""MCP tools. Each tool forwards to one ClaudeBridge method with the same parameter names."""

from typing import TYPE_CHECKING

from ._common import ToolSpec

if TYPE_CHECKING:
    from mcp.server import MCPServer

RO = {"read_only": True}

# tool name -> bridge method, annotations, and whether `batch` may run it.
TOOLS: dict[str, ToolSpec] = {
    # session
    "bridge_status": ToolSpec("ping", **RO),
    "get_session_overview": ToolSpec("session.overview", **RO),
    "get_session_state": ToolSpec("session.get", **RO),
    "set_session_state": ToolSpec("session.set"),
    "transport": ToolSpec("session.transport", unbatchable_actions=frozenset({"undo", "redo"})),
    # tracks
    "create_track": ToolSpec("tracks.create"),
    "get_track": ToolSpec("tracks.get", **RO),
    "set_track": ToolSpec("tracks.set"),
    "delete_track": ToolSpec("tracks.delete", destructive=True, batchable=False),
    "duplicate_track": ToolSpec("tracks.duplicate"),
    # scenes
    "create_scene": ToolSpec("scenes.create"),
    "set_scene": ToolSpec("scenes.set"),
    "delete_scene": ToolSpec("scenes.delete", destructive=True, batchable=False),
    "duplicate_scene": ToolSpec("scenes.duplicate"),
    "fire_scene": ToolSpec("scenes.fire"),
    # clips
    "create_session_clip": ToolSpec("clips.create_session"),
    "create_arrangement_clip": ToolSpec("clips.create_arrangement"),
    "get_clip": ToolSpec("clips.get", **RO),
    "set_clip": ToolSpec("clips.set"),
    "delete_clip": ToolSpec("clips.delete", destructive=True, batchable=False),
    "fire_clip": ToolSpec("clips.fire"),
    "duplicate_clip_to_arrangement": ToolSpec("clips.duplicate_to_arrangement"),
    # notes
    "get_notes": ToolSpec("notes.get", **RO),
    "add_notes": ToolSpec("notes.add"),
    "modify_notes": ToolSpec("notes.modify"),
    "remove_notes": ToolSpec("notes.remove", destructive=True, batchable=False),
    # generic LOM
    "lom_get": ToolSpec("lom.get", **RO),
    "lom_describe": ToolSpec("lom.describe", **RO),
    "lom_children": ToolSpec("lom.children", **RO),
    "lom_set": ToolSpec("lom.set", batchable=False),
    "lom_call": ToolSpec("lom.call", batchable=False),
    # batch
    "batch": ToolSpec("batch", batchable=False),
}


def register_all(mcp: "MCPServer") -> None:
    from . import batch, clips, lom, notes, scenes, session, tracks

    for module in (session, tracks, scenes, clips, notes, lom, batch):
        module.register(mcp)


__all__ = ["TOOLS", "ToolSpec", "register_all"]
