"""Device tools (phase-3.md 3, 7): forward to devices.* on the bridge; device_catalog reads catalog/devices.json."""

from __future__ import annotations

from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from .. import catalog, guides
from ._common import TrackRef, automation_state, call, forward, re_enable_automation, tool

DevicePath = Annotated[str, Field(description="Device LOM path, e.g. 'live_set tracks 0 devices 1'")]
ChainPath = Annotated[str, Field(description="Rack chain LOM path, e.g. 'live_set tracks 0 devices 0 chains 0'")]
ParamKey = Annotated[str | int, Field(description="parameter name (fuzzy) or index")]
# bool before float so true/false stay toggles; dicts are {"text"|"db"|"norm"|"item"|"default": ...}.
ParamSpec = bool | float | dict[str, Any]

LOAD_TOOL = "load_browser_item"  # the catalog's `via` of devices that insert_device cannot load
CATALOG_HINT = ("Build it with: uv run --python 3.11 scripts/dump_device_catalog.py "
                "(Live must be open, empty set)")


def _norm(text: Any) -> str:
    return str(text or "").strip().lower()


def _find_device(devices: dict[str, Any], query: str) -> tuple[str, dict[str, Any]]:
    """Catalog entry by insert name or class_name: exact (case-insensitive) first, then a unique substring."""
    q = _norm(query)
    entries = [(name, entry) for name, entry in devices.items() if isinstance(entry, dict)]
    exact = [(n, e) for n, e in entries if q in (_norm(n), _norm(e.get("class_name")))]
    if len(exact) == 1:
        return exact[0]
    partial = exact or [(n, e) for n, e in entries if q in _norm(n) or q in _norm(e.get("class_name"))]
    if len(partial) == 1:
        return partial[0]
    if not partial:
        names = ", ".join(sorted(n for n, _ in entries)[:40])
        raise ToolError(f"no device '{query}' in catalog/devices.json; devices: {names}")
    names = ", ".join(sorted(n for n, _ in partial)[:12])
    raise ToolError(f"ambiguous device '{query}': {names}")


def device_catalog_result(query: str | None, device: str | None, guide: str | None = None) -> dict[str, Any]:
    if guide is not None:
        if query is not None or device is not None:
            raise ToolError("give one of query, device, guide")
        try:
            return guides.read_guide(guide)
        except ValueError as e:
            raise ToolError(str(e)) from e
    data = catalog.load_devices()
    if data is None:
        raise ToolError(f"device catalog not found ({catalog.catalog_dir() / catalog.DEVICES_FILE}). {CATALOG_HINT}")
    devices = data.get("devices") or {}
    if device is not None:
        name, entry = _find_device(devices, device)
        params = []
        for p in entry.get("parameters") or []:
            if isinstance(p, dict):
                params.append({k: p.get(k) for k in ("name", "min", "max", "default", "quantized", "items", "samples")})
        out = {"name": name, "class_name": entry.get("class_name"), "type": entry.get("type"), "parameters": params}
        if entry.get("via") == LOAD_TOOL:  # insert_device refuses it: where load_browser_item finds it
            out["via"], out["browser"] = LOAD_TOOL, entry.get("browser")
        slug = guides.guide_for(entry.get("class_name"), name, entry.get("class_display_name"))
        if slug:
            out["guide"] = slug
        return out
    tokens = _norm(query).split()
    listed = []
    for name, entry in devices.items():
        if not isinstance(entry, dict):
            continue
        haystack = " ".join(_norm(x) for x in (name, entry.get("class_name"), entry.get("class_display_name"),
                                               entry.get("type")))
        if all(t in haystack for t in tokens):
            item = {"name": name, "class_name": entry.get("class_name"), "type": entry.get("type"),
                    "params": len(entry.get("parameters") or [])}
            if entry.get("via") == LOAD_TOOL:
                item["via"] = LOAD_TOOL
            slug = guides.guide_for(entry.get("class_name"), name, entry.get("class_display_name"))
            if slug:
                item["guide"] = slug
            listed.append(item)
    out = {"devices": listed, "generated_at": data.get("generated_at"), "live_version": data.get("live_version")}
    slugs = guides.available()
    if slugs:
        out["guides"] = slugs
    return out


def re_enable_targets(got: dict[str, Any], with_state: bool) -> list[dict[str, Any]]:
    """Targets for re_enable_automation from a devices.get result that expanded `names`.

    with_state=False leaves `before` out, so the state is read again: inside a batch, later ops may have
    changed it since this devices.get ran.
    """
    targets = []
    for d in got.get("detail") or []:
        target = {"param": f"{got.get('path')} parameters {d.get('i')}", "name": d.get("name")}
        if with_state:
            target["before"] = automation_state(d.get("automation_state"))
        targets.append(target)
    return targets


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def insert_device(
        ctx: Context,
        name: Annotated[str, Field(description="built-in device name, e.g. 'Operator', 'Auto Filter', 'Reverb'")],
        track: TrackRef | None = None,
        chain: ChainPath | None = None,
        index: Annotated[int, Field(ge=-1)] = -1,
    ) -> dict[str, Any]:
        """Insert a built-in Live device by name onto a track (index, path, return/master) or a rack chain; index -1 = end.
        Names as in device_catalog (entries marked via="load_browser_item", presets, racks and plugins: load_browser_item).
        Returns the new device (same shape as get_device, with path; "guide" names the device guide to read with device_catalog). One request = one undo step; use `batch` to group."""
        return guides.attach(ctx, "insert_device", call(ctx, "insert_device", locals()))

    @tool(mcp)
    def get_device(
        ctx: Context,
        device: DevicePath,
        names: Annotated[list[ParamKey] | None, Field(max_length=64)] = None,
        pads: bool = False,
    ) -> dict[str, Any]:
        """Device detail: type, on, parent, params as [i, name, value, text], chains (racks), sample (Simpler); "guide" names the device guide to read with device_catalog ("chain_guides" for the devices in a rack's chains).
        names = parameters to expand with min/max/default/items and automation_state (0 none, 1 on, 2 overridden by a written value); pads=true lists drum pads that have chains.
        Read-only."""
        return guides.attach(ctx, "get_device", call(ctx, "get_device", locals()))

    @tool(mcp)
    def set_device(
        ctx: Context,
        device: DevicePath,
        params: Annotated[dict[str, ParamSpec] | None, Field(min_length=1, max_length=64)] = None,
        on: bool | None = None,
        name: str | None = None,
        re_enable: Annotated[list[ParamKey] | None, Field(min_length=1, max_length=64)] = None,
    ) -> dict[str, Any]:
        """Set device parameters by name (fuzzy) and/or toggle the device: params {"Frequency": {"text": "1 kHz"}, "Dry/Wet": {"norm": 0.3}, "Filter Type": {"item": "High-pass"}, "Threshold": {"db": -18}, "Attack": 0.2}.
        Plain numbers are raw min..max values; text/db/norm/item are converted by Live's display. Nothing is written if any key or value is invalid.
        Returns the written params re-read (value + text). One request = one undo step; use `batch` to group. re_enable=["Volume"] (alone: no params/on/name) writes nothing and turns those parameters' overridden automation back on; writing a value to a parameter that has Arrangement automation switches that automation off."""
        if re_enable is None:
            return call(ctx, "set_device", locals())
        if params is not None or on is not None or name is not None:
            raise ToolError("re_enable cannot be combined with params, on or name: turning automation back on discards "
                            "a value written in the same call. Send them as separate calls.")
        got = forward(ctx, "devices.get", {"device": device, "names": re_enable})
        return {"path": got.get("path"), "re_enable": re_enable_automation(ctx, re_enable_targets(got, with_state=True))}

    @tool(mcp)
    def delete_device(ctx: Context, device: DevicePath) -> dict[str, Any]:
        """Delete a device from its track or rack chain.
        device = LOM path (from get_track devices or get_device chains).
        Destructive (undoable with transport undo); never runs inside `batch`."""
        return call(ctx, "delete_device", locals())

    @tool(mcp)
    def move_device(
        ctx: Context,
        device: DevicePath,
        index: Annotated[int, Field(ge=0)],
        track: TrackRef | None = None,
        chain: ChainPath | None = None,
    ) -> dict[str, Any]:
        """Move a device to index on another track or rack chain; without track/chain it moves within its own container.
        Returns the target path and its device list.
        One request = one undo step; use `batch` to group."""
        return call(ctx, "move_device", locals())

    @tool(mcp)
    def insert_chain(
        ctx: Context,
        device: DevicePath,
        index: Annotated[int, Field(ge=-1)] = -1,
        name: str | None = None,
    ) -> dict[str, Any]:
        """Add a chain to a rack device (Instrument/Audio Effect/MIDI Effect Rack) at index (-1 = end), optionally named.
        Returns the new chain (path, devices, vol, pan, mute, solo, sends).
        One request = one undo step; use `batch` to group."""
        return call(ctx, "insert_chain", locals())

    @tool(mcp)
    def set_chain(
        ctx: Context,
        chain: ChainPath,
        name: str | None = None,
        mute: bool | None = None,
        solo: bool | None = None,
        volume: Annotated[float | None, Field(ge=0, le=1)] = None,
        volume_db: float | None = None,
        pan: Annotated[float | None, Field(ge=-1, le=1)] = None,
        send_index: Annotated[int | None, Field(ge=0)] = None,
        send_value: Annotated[float | None, Field(ge=0, le=1)] = None,
    ) -> dict[str, Any]:
        """Set a rack chain's name/mute/solo and mixer like set_track (volume raw 0-1 or volume_db, pan -1..1, send_value with send_index).
        Only the given keys are written.
        Returns the chain re-read. One request = one undo step; use `batch` to group."""
        return call(ctx, "set_chain", locals())

    @tool(mcp)
    def simpler_set_sample(
        ctx: Context,
        device: DevicePath,
        path: Annotated[str, Field(description="absolute path of an audio file on this machine")],
        playback_mode: Annotated[int | None, Field(ge=0, le=2, description="0 classic, 1 one-shot, 2 slicing")] = None,
    ) -> dict[str, Any]:
        """Replace the sample of a Simpler device with an audio file (absolute path); optional playback_mode 0 classic, 1 one-shot, 2 slicing.
        Returns the device path, sample file_path and playback_mode.
        One request = one undo step; use `batch` to group."""
        return call(ctx, "simpler_set_sample", locals())

    @tool(mcp)
    def device_catalog(
        ctx: Context,
        query: str | None = None,
        device: str | None = None,
        guide: str | None = None,
    ) -> dict[str, Any]:
        """Built-in device names and their parameters (name, min, max, default, items) from catalog/devices.json, without asking Live.
        No args: all devices and the names of the device guides; query filters by name/class/type; device="auto filter" gives that device's parameters (and, for via="load_browser_item", the browser uri/root/name_path to load it with).
        guide="<name>" returns the device guide (which parameter does what, look-alike names, recipes, limits); read it before changing that device's parameters. Read-only. Use these names with insert_device and set_device."""
        return device_catalog_result(query, device, guide)
