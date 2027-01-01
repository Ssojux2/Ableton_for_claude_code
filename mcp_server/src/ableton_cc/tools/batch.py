from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError

from .. import guides
from ._common import PARAM_NAMES, clean_params, forward, re_enable_automation, tool
from .automation import PointList
from .devices import re_enable_targets
from .notes import NoteList, NoteModList

MAX_OPS = 64

# Batchable tools that create or move tracks, devices or chains, so the LOM paths earlier ops returned may point at
# something else afterwards. Classify every new batchable tool: test_reenable.py compares this set with TOOLS.
RENUMBERING = frozenset({"create_track", "duplicate_track", "insert_device", "move_device", "insert_chain",
                         "load_browser_item"})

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


def _re_enable_op(op: BatchOp, i: int, wire_op: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Take `re_enable` out of one op's wire form. Returns (wire op, whether work is left for after the batch).

    The bridge refuses lom.call inside batch, so nothing is re-enabled here: a set_device op becomes the
    devices.get that finds its parameters, and `_re_enable_after` does the rest.
    """
    if "re_enable" not in op.params:
        return wire_op, False
    value = op.params["re_enable"]
    if op.tool == "set_automation":
        if not isinstance(value, bool):
            raise ToolError(f"ops[{i}] (set_automation): re_enable must be true or false. Nothing was run.")
        params = {k: v for k, v in wire_op["params"].items() if k != "re_enable"}
        return {**wire_op, "params": params}, value
    if value is None:  # set_device's default; clean_params dropped it
        return wire_op, False
    if not (isinstance(value, list) and 1 <= len(value) <= 64
            and all(isinstance(key, (str, int)) and not isinstance(key, bool) for key in value)):
        raise ToolError(f"ops[{i}] (set_device): re_enable must be a list of parameter names or indexes. "
                        "Nothing was run.")
    if any(op.params.get(k) is not None for k in ("params", "on", "name")):
        raise ToolError(f"ops[{i}] (set_device): re_enable cannot be combined with params, on or name. "
                        "Nothing was run.")
    return {"method": "devices.get", "params": clean_params({"device": op.params.get("device"), "names": value})}, True


def _re_enable_after(ctx: Context, tool_name: str, item: Any) -> None:
    """The re_enable of one finished op, in place; the result gets the shape of the tool's own call."""
    if not isinstance(item, dict) or not item.get("ok") or not isinstance(item.get("result"), dict):
        return
    result = item["result"]
    if tool_name == "set_automation":
        result["re_enable"] = re_enable_automation(ctx, [{"param": result.get("param")}])
    else:
        item["result"] = {"path": result.get("path"),
                          "re_enable": re_enable_automation(ctx, re_enable_targets(result, with_state=False))}


def build_ops(ctx: Context, ops: list[BatchOp]) -> tuple[list[dict[str, Any]], dict[int, int], set[int]]:
    """Map tool names to bridge methods and refuse unbatchable ops before anything is sent.

    compose_* ops are generated here and replaced, at the same index, by one notes.add op, so
    "$N" references keep pointing at the right results. Returns (wire ops, {index: notes generated},
    indexes of the ops whose re_enable runs after the batch).
    Generation may read the set's key, so it starts only after every op passed the checks.
    """
    from . import TOOLS
    from .compose import check_for_batch, expand_for_batch

    wire: list[dict[str, Any]] = []
    compose: dict[int, Any] = {}  # index -> validated compose params
    re_enable: set[int] = set()
    key_changed_at: int | None = None  # last op that changes the set's key
    for i, op in enumerate(ops):
        spec = TOOLS.get(op.tool)
        if spec is None:
            raise ToolError(f"ops[{i}]: unknown tool '{op.tool}'")
        if not spec.batchable:
            raise ToolError(f"ops[{i}]: '{op.tool}' cannot run inside batch; call it on its own. Nothing was run.")
        unknown = sorted(set(op.params) - PARAM_NAMES[op.tool])
        if unknown:
            raise ToolError(f"ops[{i}] ({op.tool}): unknown param {', '.join(map(repr, unknown))}; it takes "
                            f"{', '.join(sorted(PARAM_NAMES[op.tool]))}. Nothing was run.")
        if op.tool == "set_session_state" and any(op.params.get(k) is not None for k in ("view", "back_to_arrangement")):
            raise ToolError(f"ops[{i}] (set_session_state): view and back_to_arrangement cannot run inside batch; call "
                            "set_session_state on its own. Nothing was run.")
        if re_enable and op.tool in RENUMBERING:
            first = min(re_enable)
            raise ToolError(f"ops[{i}] ({op.tool}): cannot come after ops[{first}], which has re_enable: it can "
                            "renumber tracks, devices or chains, and re_enable runs after the whole batch on the path "
                            f"ops[{first}] returned. Put it before ops[{first}] or send it in an earlier batch. "
                            "Nothing was run.")
        if spec.composite:
            compose[i] = check_for_batch(op.tool, op.params, i, key_changed_at)
            wire.append({})  # filled below
            continue
        if op.tool == "set_session_state" and any(op.params.get(k) is not None for k in ("root_note", "scale_name")):
            key_changed_at = i
        params = dict(op.params)
        field, adapter = _ITEM_ADAPTERS.get(op.tool, (None, None))
        if adapter is not None and isinstance(params.get(field), list):
            try:
                params[field] = adapter.validate_python(params[field])
            except ValidationError as e:
                raise ToolError(f"ops[{i}] ({op.tool}): invalid {field}: {e}. Nothing was run.") from e
        wire_op = {"method": spec.method, "params": clean_params(params)}
        if op.tool in ("set_automation", "set_device"):
            wire_op, later = _re_enable_op(op, i, wire_op)
            if later:
                re_enable.add(i)
        wire.append(wire_op)

    generated: dict[int, int] = {}
    key_cache: dict[str, Any] = {}
    for i, p in compose.items():
        wire_op, generated[i] = expand_for_batch(ctx, ops[i].tool, p, i, key_cache)
        wire[i] = {**wire_op, "params": clean_params(wire_op["params"])}
    return wire, generated, re_enable


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def batch(
        ctx: Context,
        ops: Annotated[list[BatchOp], Field(min_length=1, max_length=MAX_OPS)],
        stop_on_error: bool = True,
    ) -> dict[str, Any]:
        """Run up to 64 tool calls in order as [{"tool", "params"}]; a param string "$N.field" takes op N's result field, e.g. [{"tool":"create_track","params":{"kind":"midi"}}, {"tool":"create_session_clip","params":{"track":"$0.path","slot":0,"length_beats":16}}].
        The whole batch is one undo step: one Cmd+Z (or transport undo) reverts everything the batch changed. Ops that succeeded are not rolled back when a later op fails.
        Refused inside batch: delete_track/scene/clip/device, remove_notes, lom_set, lom_call, transport, set_session_state view/back_to_arrangement, transform_notes, arrange_sections, browser_search, device_catalog, get_meters; compose_* need clip ("$N.path"), and key if an earlier op sets root_note/scale_name; load_browser_item gives "$N.loaded.path". stop_on_error skips the remaining ops after a failure. duplicate_track/duplicate_scene/load_browser_item split the undo step (Live makes them their own step). re_enable (set_automation, set_device) runs after the whole batch, so no op after it may create or move a track, device or chain."""
        wire, generated, re_enable = build_ops(ctx, ops)
        result = forward(ctx, "batch", {"ops": wire, "stop_on_error": stop_on_error})
        results = result.get("results")
        if isinstance(results, list):
            reads = [guides.MAX_RACK_READS]  # rack reads left for the whole batch
            for i, (op, item) in enumerate(zip(ops, results)):
                if isinstance(item, dict):
                    item["tool"] = op.tool
                    if i in generated:
                        item["generated"] = generated[i]
                    if item.get("ok"):
                        guides.attach(ctx, op.tool, item.get("result"), reads)
            for i in sorted(re_enable):
                if i < len(results):
                    _re_enable_after(ctx, ops[i].tool, results[i])
        return result
