"""MCP tools. Most forward to one ClaudeBridge method with the same parameter names; composite tools
(compose_*, transform_notes, arrange_sections, browser_search, get_meters, device_catalog) run their own
flow of ordinary bridge requests (device_catalog makes none). transport, set_session_state with view /
back_to_arrangement, lom_set, arrange_sections and set_automation / set_device with re_enable send follow-up
requests."""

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
    "transport": ToolSpec("session.transport", batchable=False),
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
    # compose (Phase 2): generated server-side, written with ordinary bridge requests
    "compose_chords": ToolSpec("notes.add", composite=True),
    "compose_drums": ToolSpec("notes.add", composite=True),
    "compose_bass": ToolSpec("notes.add", composite=True),
    "compose_melody": ToolSpec("notes.add", composite=True),
    "transform_notes": ToolSpec("notes.modify", composite=True, batchable=False),
    "arrange_sections": ToolSpec("batch", composite=True, batchable=False),
    # devices (Phase 3)
    "insert_device": ToolSpec("devices.insert"),
    "get_device": ToolSpec("devices.get", **RO),
    "set_device": ToolSpec("devices.set"),
    "delete_device": ToolSpec("devices.delete", destructive=True, batchable=False),
    "move_device": ToolSpec("devices.move"),
    "insert_chain": ToolSpec("devices.insert_chain"),
    "set_chain": ToolSpec("devices.set_chain"),
    "simpler_set_sample": ToolSpec("devices.simpler_sample"),
    "device_catalog": ToolSpec("catalog", composite=True, read_only=True, batchable=False),  # no bridge call
    # browser
    "browser_search": ToolSpec("browser.find", composite=True, read_only=True, batchable=False),
    "load_browser_item": ToolSpec("browser.load"),
    # mixer / routing / meters
    "get_track_routing": ToolSpec("tracks.routing", **RO),
    "set_track_routing": ToolSpec("tracks.set_routing"),
    "get_meters": ToolSpec("tracks.meters", composite=True, read_only=True, batchable=False),
    "get_mixer_snapshot": ToolSpec("session.mixer", **RO),
    # clip automation
    "get_automation": ToolSpec("automation.get", **RO),
    "set_automation": ToolSpec("automation.set"),
    "clear_automation": ToolSpec("automation.clear"),
    # batch
    "batch": ToolSpec("batch", batchable=False),
}


def register_all(mcp: "MCPServer") -> None:
    from . import (arrange, automation, batch, browser, clips, compose, devices, lom, mixer, notes, scenes,
                   session, tracks)

    for module in (session, tracks, scenes, clips, notes, lom, compose, arrange, devices, browser, mixer,
                   automation, batch):
        module.register(mcp)


__all__ = ["TOOLS", "ToolSpec", "register_all"]
