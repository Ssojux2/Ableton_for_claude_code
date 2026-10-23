"""Routing, meters and the mixer snapshot (phase-3.md 5, 7.3)."""

from __future__ import annotations

import time
from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from ._common import TrackRef, call, forward, tool


def _meter_key(entry: dict[str, Any], position: int) -> Any:
    return entry.get("i", position)


def _summarize(samples: list[dict[str, Any]]) -> dict[str, Any]:
    """Peak/avg of `level` and peaks of l/r over one meter's samples."""
    levels = [float(s.get("level") or 0.0) for s in samples]
    out = {k: samples[-1][k] for k in ("i", "name") if k in samples[-1]}
    out["peak"] = round(max(levels), 4)
    out["avg"] = round(sum(levels) / len(levels), 4)
    out["l"] = round(max(float(s.get("l") or 0.0) for s in samples), 4)
    out["r"] = round(max(float(s.get("r") or 0.0) for s in samples), 4)
    return out


def _merge_list(reads: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    groups: dict[Any, list[dict[str, Any]]] = {}
    for read in reads:
        for pos, entry in enumerate(read.get(key) or []):
            if isinstance(entry, dict):
                groups.setdefault(_meter_key(entry, pos), []).append(entry)
    return [_summarize(entries) for entries in groups.values()]


def sample_meters(ctx: Context, tracks: list[int | str] | None, samples: int, interval_ms: int, returns: bool,
                  master: bool) -> dict[str, Any]:
    params: dict[str, Any] = {"returns": returns, "master": master}
    if tracks is not None:
        params["tracks"] = tracks
    reads = []
    for n in range(samples):
        if n:
            time.sleep(interval_ms / 1000.0)
        reads.append(forward(ctx, "tracks.meters", params))
    out: dict[str, Any] = {"samples": samples, "tracks": _merge_list(reads, "tracks")}
    if returns:
        out["returns"] = _merge_list(reads, "returns")
    if master:
        masters = [r["master"] for r in reads if isinstance(r.get("master"), dict)]
        out["master"] = _summarize(masters) if masters else None
    out["playing"] = forward(ctx, "session.get").get("is_playing")
    return out


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def get_track_routing(ctx: Context, track: TrackRef) -> dict[str, Any]:
        """A track's input/output routing (type and channel, with the available names) and monitor state (in/auto/off).
        track = index or path (return/master via path; master has no input).
        Read-only."""
        return call(ctx, "get_track_routing", locals())

    @tool(mcp)
    def set_track_routing(
        ctx: Context,
        track: TrackRef,
        input_type: str | None = None,
        input_channel: str | None = None,
        output_type: str | None = None,
        output_channel: str | None = None,
        monitor: Literal["in", "auto", "off"] | None = None,
    ) -> dict[str, Any]:
        """Set routing by name (case-insensitive, unique substring), e.g. output_type="Sends Only", input_type="Ext. In"; monitor in/auto/off.
        Type is set before channel; names come from get_track_routing.
        Returns the routing re-read. One request = one undo step; use `batch` to group."""
        return call(ctx, "set_track_routing", locals())

    @tool(mcp)
    def get_meters(
        ctx: Context,
        tracks: Annotated[list[TrackRef] | None, Field(max_length=128)] = None,
        samples: Annotated[int, Field(ge=1, le=20)] = 5,
        interval_ms: Annotated[int, Field(ge=50, le=500)] = 100,
        returns: bool = True,
        master: bool = True,
    ) -> dict[str, Any]:
        """Sample output meters `samples` times every interval_ms: per track peak/avg of level and l/r peaks, plus returns and master.
        tracks = indexes or paths (default all); result includes playing (transport state).
        Raw 0-1 meter values (not dB); needs playback. After level changes wait ~2 s and re-measure (samples=10, interval_ms=300); peak may hold the previous value, compare avg. Read-only."""
        return sample_meters(ctx, tracks, samples, interval_ms, returns, master)

    @tool(mcp)
    def get_mixer_snapshot(ctx: Context) -> dict[str, Any]:
        """Compact mixer of the whole set: per track/return vol (text + raw), pan, sends, mute/solo, output, devices; master; return names.
        Send order matches return_names.
        Read-only."""
        return call(ctx, "get_mixer_snapshot", locals())
