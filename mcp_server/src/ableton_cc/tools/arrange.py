"""arrange_sections: lay Session clips out in the Arrangement as song sections."""

from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ConfigDict, Field

from ._common import ARRANGEMENT_OVERRIDDEN, ClipPath, arrangement_overridden, forward, tool

MAX_BATCH_OPS = 64
MAX_COPIES = 256


class Section(BaseModel):
    """A song section: its length in bars and the Session clips that play in it."""

    model_config = ConfigDict(extra="forbid")

    name: str
    bars: int = Field(ge=1, description="Length in bars")
    clips: list[ClipPath] = Field(default_factory=list, description="Session clip paths; empty = rest")


def plan_copies(sections: list[Section], lengths: dict[str, float], start_bar: int, fill: bool,
                beats_per_bar: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    """Return (copy ops, per-section summary, warnings). Pure, so it is easy to test."""
    ops: list[dict[str, Any]] = []
    summary = []
    warnings = []
    bar = start_bar
    for section in sections:
        start = bar * beats_per_bar
        end = start + section.bars * beats_per_bar
        placed = 0
        for clip in section.clips:
            length = lengths[clip]
            t = start
            if length > end - start:
                warnings.append(f"{section.name}: {clip} ({length} beats) is longer than the section; placed once")
            while True:
                ops.append({"method": "clips.duplicate_to_arrangement", "params": {"clip": clip, "start_beats": t}})
                placed += 1
                t += length
                if not fill or t + length > end + 1e-9:
                    break
        summary.append({"name": section.name, "start_beats": start, "length_beats": end - start, "placed": placed})
        bar += section.bars
    return ops, summary, warnings


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def arrange_sections(
        ctx: Context,
        sections: Annotated[list[Section], Field(min_length=1, max_length=32)],
        start_bar: Annotated[int, Field(ge=0)] = 0,
        fill: bool = True,
        beats_per_bar: Annotated[float | None, Field(gt=0)] = None,
    ) -> dict[str, Any]:
        """Lay out song form in the Arrangement: for each section (name, bars, Session clip paths) copy the clips to fill its bars in order.
        start_bar from 0; beats_per_bar defaults to the set's signature; fill=false places each clip once.
        Overlapping Arrangement clips are overwritten by Live; the whole call is one undo step (undo_steps > 1 only past 64 copies). The result has arrangement_overridden: if true, launched Session clips keep some tracks from playing the Arrangement; call set_session_state back_to_arrangement=true before playing it."""
        if beats_per_bar is None:
            numerator, denominator = forward(ctx, "session.get")["signature"]
            beats_per_bar = numerator * 4.0 / denominator
        lengths: dict[str, float] = {}
        for section in sections:
            for clip in section.clips:
                if clip in lengths:
                    continue
                info = forward(ctx, "clips.get", {"clip": clip})
                if info.get("is_arrangement"):
                    raise ToolError(f"{clip} is an Arrangement clip; arrange_sections takes Session clips only")
                lengths[clip] = float(info["length"])

        ops, summary, warnings = plan_copies(sections, lengths, start_bar, fill, beats_per_bar)
        if len(ops) > MAX_COPIES:
            raise ToolError(f"{len(ops)} clip copies needed; at most {MAX_COPIES} per call. Nothing was written.")
        failed = 0
        undo_steps = 0
        for offset in range(0, len(ops), MAX_BATCH_OPS):
            chunk = ops[offset:offset + MAX_BATCH_OPS]
            result = forward(ctx, "batch", {"ops": chunk, "stop_on_error": False})
            undo_steps += 1
            for op, item in zip(chunk, result.get("results", [])):
                if not item.get("ok"):
                    failed += 1
                    message = (item.get("error") or {}).get("message", "skipped")
                    warnings.append(f"copy of {op['params']['clip']} at {op['params']['start_beats']} failed: {message}")
                    continue
                placed = item.get("result") or {}
                expected_start = op["params"]["start_beats"]
                expected_length = lengths[op["params"]["clip"]]
                if (abs(float(placed.get("start_time", expected_start)) - expected_start) > 1e-3
                        or abs(float(placed.get("length", expected_length)) - expected_length) > 1e-3):
                    warnings.append(f"copy of {op['params']['clip']} at {expected_start}: Live placed it at "
                                    f"{placed.get('start_time')} with length {placed.get('length')}")
        overridden = arrangement_overridden(ctx)
        if overridden:
            warnings.append(ARRANGEMENT_OVERRIDDEN)
        return {"beats_per_bar": beats_per_bar, "sections": summary, "ops": len(ops), "failed": failed,
                "undo_steps": undo_steps, "arrangement_overridden": overridden, "warnings": warnings}
