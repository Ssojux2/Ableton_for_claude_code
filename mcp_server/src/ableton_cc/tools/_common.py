"""Shared pieces for the tool modules: tool table entry, parameter types, forwarding, error mapping."""

from __future__ import annotations

import inspect
import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated, Any, Callable

from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..bridge_client import BridgeClient, BridgeError, BridgeTimeout, BridgeUnavailable, RequestTooLarge

if TYPE_CHECKING:
    from mcp.server import MCPServer

log = logging.getLogger("ableton_cc.tools")

LIVE_ERROR = -32003


@dataclass(frozen=True)
class ToolSpec:
    method: str
    destructive: bool = False
    batchable: bool = True
    read_only: bool = False
    # Values of the `action` param that make an otherwise batchable tool unbatchable.
    unbatchable_actions: frozenset[str] = frozenset()
    # Composite tools run their own request flow instead of forwarding to `method` once.
    composite: bool = False

    def annotations(self) -> ToolAnnotations:
        if self.read_only:
            return ToolAnnotations(read_only_hint=True)
        # destructive_hint defaults to true in MCP, so say false explicitly for plain writes.
        return ToolAnnotations(read_only_hint=False, destructive_hint=self.destructive)


# ---------------------------------------------------------------- param types

Path = Annotated[str, Field(description="LOM path, e.g. 'live_set tracks 0 clip_slots 1 clip'")]
TrackRef = Annotated[int | str, Field(description="Track index (int) or LOM path, e.g. 'live_set return_tracks 0'")]
SceneRef = Annotated[int | str, Field(description="Scene index (int) or LOM path, e.g. 'live_set scenes 2'")]
ClipPath = Annotated[str, Field(description="Clip LOM path, e.g. 'live_set tracks 0 clip_slots 1 clip'")]
ColorIndex = Annotated[int, Field(ge=0, le=69, description="Live color index 0-69")]
Beats = Annotated[float, Field(ge=0, description="Time in beats (4/4: 1 bar = 4.0)")]
Length = Annotated[float, Field(gt=0, description="Length in beats (4/4: 1 bar = 4.0)")]
Pitch = Annotated[int, Field(ge=0, le=127, description="MIDI pitch 0-127 (60 = C3 in Live)")]
KeyStr = Annotated[str, Field(description="e.g. 'A minor', 'F# Dorian', 'C'")]
GridStr = Annotated[str, Field(description="step grid, e.g. 'x...x...x...x...'")]


# ----------------------------------------------------------------- forwarding


def get_client(ctx: Context) -> BridgeClient:
    return ctx.request_context.lifespan_context.client


def to_wire(value: Any) -> Any:
    """Turn pydantic models into plain JSON values (None fields dropped)."""
    if isinstance(value, BaseModel):
        return value.model_dump(exclude_none=True)
    if isinstance(value, dict):
        return {k: to_wire(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_wire(v) for v in value]
    return value


def clean_params(params: dict[str, Any]) -> dict[str, Any]:
    """Drop None values (the bridge writes only the keys it is given) and serialize models."""
    return {k: to_wire(v) for k, v in params.items() if v is not None}


def tool_error(exc: Exception) -> ToolError:
    if isinstance(exc, BridgeError):
        text = f"[{exc.code}] {exc.message}"
        if exc.code == LIVE_ERROR and isinstance(exc.data, dict):
            detail_type = exc.data.get("type") or ""
            detail_msg = str(exc.data.get("message") or "").strip().splitlines()
            detail = ": ".join(p for p in (detail_type, detail_msg[0] if detail_msg else "") if p)
            if detail:
                text = f"{text}: {detail}"
            if exc.data.get("traceback"):
                log.warning("Live error traceback:\n%s", exc.data["traceback"])
        return ToolError(text)
    if isinstance(exc, (BridgeUnavailable, BridgeTimeout, RequestTooLarge)):
        return ToolError(str(exc))
    return ToolError(f"unexpected error talking to ClaudeBridge: {exc}")


def forward(ctx: Context, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Send one bridge request; map bridge failures to ToolError."""
    try:
        result = get_client(ctx).call(method, clean_params(params or {}))
    except (BridgeError, BridgeUnavailable, BridgeTimeout, RequestTooLarge) as e:
        raise tool_error(e) from e
    if isinstance(result, dict):
        return result
    return {"result": result}


def call(ctx: Context, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Forward a tool's own arguments (its `locals()`) to the bridge method from the TOOLS table.

    Tool param names equal bridge param names, so the arguments go over unchanged.
    """
    from . import TOOLS

    params = {k: v for k, v in args.items() if k != "ctx"}
    return forward(ctx, TOOLS[tool_name].method, params)


# tool name -> its parameter names, filled at registration (`batch` checks op params against it).
PARAM_NAMES: dict[str, frozenset[str]] = {}


def _forbid_unknown_args(mcp: MCPServer, tool_name: str) -> None:
    """Make a registered tool refuse arguments it does not have (the SDK drops them silently).

    mcp 2.x has no option for this, so its Tool object is changed: `fn_metadata.arg_model` validates calls and
    `parameters` is the schema tools/list publishes. If a later SDK moves either, this raises at startup.
    """
    try:
        registered = mcp._tool_manager.get_tool(tool_name)
        model = registered.fn_metadata.arg_model
        strict = type(model.__name__, (model,), {"model_config": ConfigDict(extra="forbid"),
                                                 "__module__": model.__module__})
        registered.fn_metadata.arg_model = strict
        registered.parameters = strict.model_json_schema(by_alias=True)
        PARAM_NAMES[tool_name] = frozenset(registered.parameters["properties"])
    except (AttributeError, KeyError, TypeError, ValueError) as e:
        raise RuntimeError(f"cannot make tool '{tool_name}' refuse unknown arguments with this mcp SDK: {e!r}") from e
    try:
        registered.fn_metadata.validate_arguments({"not_a_parameter": 1})
    except ValidationError as e:
        if any(err["type"] == "extra_forbidden" for err in e.errors()):
            return
    raise RuntimeError(f"tool '{tool_name}' still accepts unknown arguments with this mcp SDK")


def tool(mcp: MCPServer, name: str | None = None) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Register a tool with annotations from the TOOLS table and a dedented docstring."""
    from . import TOOLS

    def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
        tool_name = name or fn.__name__
        spec = TOOLS[tool_name]
        mcp.add_tool(
            fn,
            name=tool_name,
            description=inspect.cleandoc(fn.__doc__ or ""),
            annotations=spec.annotations(),
        )
        _forbid_unknown_args(mcp, tool_name)
        return fn

    return deco


# ------------------------------------------------------------------ theory glue


def theory_error(exc: ValueError) -> ToolError:
    return ToolError(str(exc))


def read_key(ctx: Context, key: str | None):
    """The given key string, or the set's key read from Live (scale_intervals, so names need not match)."""
    from ..theory import key_from_intervals, parse_key

    if key is not None:
        try:
            return parse_key(key)
        except ValueError as e:
            raise theory_error(e) from e
    props = forward(ctx, "lom.get", {"path": "live_set", "props": ["root_note", "scale_name", "scale_intervals"]})
    values = props.get("props", {})
    return key_from_intervals(int(values["root_note"]), tuple(int(i) for i in values["scale_intervals"]),
                              str(values.get("scale_name", "")))
