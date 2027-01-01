"""browser_search (index first, live browser.find fallback; phase-3.md 7.1) and load_browser_item."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from .. import catalog, guides
from ._common import TrackRef, call, forward, tool

Root = Literal["instruments", "drums", "audio_effects", "midi_effects", "sounds", "max_for_live", "plugins",
               "user_library", "samples", "packs", "user_folders"]
Kind = Literal["device", "preset", "rack", "sample", "plugin", "m4l", "set", "clip", "folder", "item"]

# Roots that are slow to walk live; with an index present, a search limited to them never goes to Live.
SLOW_ROOTS = frozenset({"sounds", "samples", "user_library"})
ITEM_KEYS = ("name", "uri", "root", "path", "kind")
INDEX_HINT = "Build the index with: uv run --python 3.11 scripts/build_browser_index.py (Live must be open)"


def _slim(item: dict[str, Any]) -> dict[str, Any]:
    return {k: item.get(k) for k in ITEM_KEYS}


def search(ctx: Context, query: str, roots: list[str] | None, kinds: list[str] | None, limit: int,
           live: bool) -> dict[str, Any]:
    index = catalog.load_browser_index()
    found: list[dict[str, Any]] = []
    used_index = False
    if index is not None:
        found = catalog.search_index(index, query, roots, kinds)
        used_index = bool(found)
    only_slow_roots = bool(roots) and set(roots) <= SLOW_ROOTS
    go_live = live or index is None or (not found and not only_slow_roots)
    used_live = False
    if go_live:
        params: dict[str, Any] = {"name": query, "limit": limit}
        if roots:
            params["roots"] = roots
        result = forward(ctx, "browser.find", params)
        seen = {item.get("uri") for item in found}
        for item in result.get("items") or []:
            if not isinstance(item, dict):
                continue
            if kinds and item.get("kind") not in kinds:
                continue
            if item.get("uri") in seen:
                continue
            seen.add(item.get("uri"))
            found.append(item)
            used_live = True
    if not found and index is None:
        raise ToolError(f"no browser item matches '{query}'. {INDEX_HINT}")
    source = "index+live" if used_index and used_live else ("live" if used_live else "index")
    return {"items": [_slim(item) for item in found[:limit]], "total": len(found), "source": source,
            "index": catalog.index_info(index)}


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def browser_search(
        ctx: Context,
        query: Annotated[str, Field(min_length=1, description="name words, e.g. 'Electric', 'Kit 808', 'Utility'")],
        roots: Annotated[list[Root] | None, Field(min_length=1)] = None,
        kinds: Annotated[list[Kind] | None, Field(min_length=1)] = None,
        limit: Annotated[int, Field(ge=1, le=200)] = 20,
        live: bool = False,
    ) -> dict[str, Any]:
        """Find loadable browser items (devices, presets .adv, racks/drum kits .adg, samples, plugins) by name; uses the browser index (your local one built by scripts/build_browser_index.py when it exists, else the bundled public one, which leaves out your User Library and plug-ins) and falls back to a live search.
        roots: instruments drums audio_effects midi_effects sounds max_for_live plugins user_library samples; kinds: device preset rack sample plugin m4l.
        Read-only. Pass an item's uri + root + path to load_browser_item."""
        return search(ctx, query, roots, kinds, limit, live)

    @tool(mcp)
    def load_browser_item(
        ctx: Context,
        uri: str,
        root: Root,
        name_path: Annotated[list[str], Field(min_length=1, description="the item's `path` from browser_search")],
        track: TrackRef,
        device_index: Annotated[int | None, Field(ge=0)] = None,
    ) -> dict[str, Any]:
        """Load a browser item (from browser_search: uri, root, path as name_path) onto a track; device_index moves the loaded device there.
        The track is selected briefly and then restored. Loading an instrument onto a track that has one replaces it (replaced=true).
        Returns loaded (device, with path; "$N.loaded.path" in batch; "guide" or "chain_guides" names the device guide to read with device_catalog), replaced, pending. The load is its own undo step, also inside batch."""
        return guides.attach(ctx, "load_browser_item", call(ctx, "load_browser_item", locals()))
