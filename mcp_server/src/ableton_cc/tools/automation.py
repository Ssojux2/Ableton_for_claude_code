"""Clip envelope tools (phase-3.md 6). Arrangement automation recording is out of scope."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ConfigDict, Field, model_validator

from ._common import ClipPath, call, re_enable_automation, tool

VALUE_KEYS = ("value", "text", "db", "norm", "item")

ParamRef = Annotated[str, Field(description="parameter LOM path (e.g. 'live_set tracks 0 mixer_device volume', "
                                            "'... devices 1 parameters 2'), or a parameter name together with device")]
DeviceRef = Annotated[str, Field(description="device LOM path; then param is a parameter name (fuzzy)")]


class AutomationPoint(BaseModel):
    """One envelope point: time in clip beats and exactly one of value (raw), text, db, norm (0-1), item."""

    model_config = ConfigDict(extra="forbid")

    time: float = Field(ge=0, description="beats from the clip start")
    value: float | None = Field(None, description="raw parameter value (min..max)")
    text: str | None = Field(None, description="display text, e.g. '1 kHz'")
    db: float | None = None
    norm: float | None = Field(None, ge=0, le=1)
    item: str | int | None = Field(None, description="quantized item name or index")

    @model_validator(mode="after")
    def _exactly_one_value(self):
        given = [k for k in VALUE_KEYS if getattr(self, k) is not None]
        if len(given) != 1:
            raise ValueError(f"give exactly one of {', '.join(VALUE_KEYS)} (got {', '.join(given) or 'none'})")
        return self


PointList = Annotated[list[AutomationPoint], Field(min_length=1, max_length=512)]


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def get_automation(
        ctx: Context,
        clip: ClipPath,
        param: ParamRef,
        device: DeviceRef | None = None,
        times: Annotated[list[Annotated[float, Field(ge=0)]] | None, Field(min_length=1, max_length=256)] = None,
        step: Annotated[float | None, Field(gt=0)] = None,
    ) -> dict[str, Any]:
        """Read a clip envelope for a parameter: exists, range and points [time, value, text] at times or every step beats (default length/32).
        param = parameter path, or a parameter name with device. Times in beats from the clip start.
        Read-only."""
        return call(ctx, "get_automation", locals())

    @tool(mcp)
    def set_automation(
        ctx: Context,
        clip: ClipPath,
        param: ParamRef,
        points: PointList,
        device: DeviceRef | None = None,
        mode: Literal["steps", "linear"] = "steps",
        replace: bool = True,
        end: Annotated[float | None, Field(gt=0)] = None,
        align_start: bool = True,
        re_enable: bool = False,
    ) -> dict[str, Any]:
        """Write a clip envelope: points [{"time": 0, "norm": 0.2}, {"time": 8, "text": "5 kHz"}] (one of value/text/db/norm/item each); mode steps holds, linear ramps.
        param = parameter path (e.g. '... mixer_device volume') or a name with device. end defaults to the clip length and is exclusive: a last point at end is moved to end-0.25 (see warnings). align_start sets the parameter to the first point's value before creating the envelope so t=0 reads correctly.
        Returns the points re-read, aligned_start, warnings. One request = one undo step; use `batch` to group. Session clips only (Arrangement clips are refused by Live). re_enable=true: the align_start write switches off this parameter's Arrangement automation, so it is turned back on after the write (inside batch: after the whole batch); result re_enable [{param, before, called, automation_state}] (0 none, 1 on, 2 overridden)."""
        args = dict(locals())
        del args["re_enable"]  # not a bridge param
        result = call(ctx, "set_automation", args)
        if re_enable:
            result["re_enable"] = re_enable_automation(ctx, [{"param": result.get("param")}])
        return result

    @tool(mcp)
    def clear_automation(
        ctx: Context,
        clip: ClipPath,
        param: ParamRef | None = None,
        device: DeviceRef | None = None,
        all: bool = False,
    ) -> dict[str, Any]:
        """Clear a clip's envelope for one parameter, or every envelope in the clip with all=true.
        param = parameter path, or a parameter name with device.
        Returns cleared and exists_after. One request = one undo step (undoable)."""
        if param is None and not all:
            raise ToolError("give param, or all=true to clear every envelope in the clip")
        return call(ctx, "clear_automation", locals())
