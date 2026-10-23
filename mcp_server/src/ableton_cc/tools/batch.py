from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError

from ._common import clean_params, forward, tool
from .automation import PointList
from .notes import NoteList, NoteModList

MAX_OPS = 64

# Item-level validation that would otherwise only happen in the tool's own signature: tool -> (param, adapter).
_ITEM_ADAPTERS = {
    "add_notes": ("notes", TypeAdapter(NoteList)),
    "modify_notes": ("notes", TypeAdapter(NoteModList)),
    "set_automation": ("points", TypeAdapter(PointList)),
}


class BatchOp(BaseModel):
    """One step of a batch: a tool name from this server and that tool's params."""

    model_config = ConfigDict(extra="forbid")

    tool: str = Field(description="Tool name, e.g. 'create_track'")
    params: dict[str, Any] = Field(
        default_factory=dict,
        description="That tool's params; a string '$N.field' is replaced by op N's result field",
    )


def build_ops(ctx: Context, ops: list[BatchOp]) -> tuple[list[dict[str, Any]], dict[int, int]]:
    """Map tool names to bridge methods and refuse unbatchable ops before anything is sent.

    compose_* ops are generated here and replaced, at the same index, by one notes.add op, so
    "$N" references keep pointing at the right results. Returns (wire ops, {index: notes generated}).
    """
    from . import TOOLS
    from .compose import expand_for_batch

    wire = []
    generated: dict[int, int] = {}
    key_cache: dict[str, Any] = {}
    for i, op in enumerate(ops):
        spec = TOOLS.get(op.tool)
        if spec is None:
            raise ToolError(f"ops[{i}]: unknown tool '{op.tool}'")
        if not spec.batchable:
            raise ToolError(f"ops[{i}]: '{op.tool}' cannot run inside batch; call it on its own. Nothing was run.")
        action = op.params.get("action")
        if isinstance(action, str) and action in spec.unbatchable_actions:
            raise ToolError(f"ops[{i}]: '{op.tool}' action '{action}' cannot run inside batch. Nothing was run.")
        if spec.composite:
            wire_op, count = expand_for_batch(ctx, op.tool, op.params, i, key_cache)
            wire_op["params"] = clean_params(wire_op["params"])
            wire.append(wire_op)
            generated[i] = count
            continue
        params = dict(op.params)
        field, adapter = _ITEM_ADAPTERS.get(op.tool, (None, None))
        if adapter is not None and isinstance(params.get(field), list):
            try:
                params[field] = adapter.validate_python(params[field])
            except ValidationError as e:
                raise ToolError(f"ops[{i}] ({op.tool}): invalid {field}: {e}. Nothing was run.") from e
        wire.append({"method": spec.method, "params": clean_params(params)})
    return wire, generated


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def batch(
        ctx: Context,
        ops: Annotated[list[BatchOp], Field(min_length=1, max_length=MAX_OPS)],
        stop_on_error: bool = True,
    ) -> dict[str, Any]:
        """Run up to 64 tool calls in order as [{"tool", "params"}]; a param string "$N.field" takes op N's result field, e.g. [{"tool":"create_track","params":{"kind":"midi"}}, {"tool":"create_session_clip","params":{"track":"$0.path","slot":0,"length_beats":16}}].
        The whole batch is one undo step: one Cmd+Z (or transport undo) reverts everything the batch changed. Ops that succeeded are not rolled back when a later op fails.
        Refused inside batch: delete_track/scene/clip/device, remove_notes, lom_set, lom_call, transport undo/redo, transform_notes, arrange_sections, browser_search, device_catalog, get_meters; compose_* need clip ("$N.path"); load_browser_item gives "$N.loaded.path". stop_on_error skips the remaining ops after a failure. duplicate_track/duplicate_scene/load_browser_item split the undo step (Live makes them their own step)."""
        wire, generated = build_ops(ctx, ops)
        result = forward(ctx, "batch", {"ops": wire, "stop_on_error": stop_on_error})
        results = result.get("results")
        if isinstance(results, list):
            for i, (op, item) in enumerate(zip(ops, results)):
                if isinstance(item, dict):
                    item["tool"] = op.tool
                    if i in generated:
                        item["generated"] = generated[i]
        return result
