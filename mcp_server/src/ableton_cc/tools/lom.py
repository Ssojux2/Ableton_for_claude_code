from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from ._common import Path, call, forward, tool

STALE_NOTE = "value was read in the same tick as the write and may be stale; read it again with lom_get"
BACK_TO_ARRANGER_NOTE = ("back_to_arranger is true while Session overrides the Arrangement. Writing false presses "
                         "Back to Arrangement; writing true does nothing. set_session_state back_to_arrangement=true "
                         "does the same.")


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def lom_get(ctx: Context, path: Path, props: list[str] | None = None) -> dict[str, Any]:
        """Read properties of any Live Object Model object (default: a per-type summary).
        Objects come back as refs {path, type, name}; parameters as value + text.
        Read-only."""
        return call(ctx, "lom_get", locals())

    @tool(mcp)
    def lom_describe(ctx: Context, path: Path) -> dict[str, Any]:
        """List an object's properties (kind, value, settable), callable methods and child counts.
        Use before lom_set / lom_call.
        Read-only."""
        return call(ctx, "lom_describe", locals())

    @tool(mcp)
    def lom_children(
        ctx: Context,
        path: Path,
        prop: str | None = None,
        offset: Annotated[int, Field(ge=0)] = 0,
        limit: Annotated[int, Field(ge=1)] = 128,
    ) -> dict[str, Any]:
        """Without prop: child collection counts. With prop (e.g. 'devices'): refs of those children.
        offset/limit page through long lists.
        Read-only."""
        return call(ctx, "lom_children", locals())

    @tool(mcp)
    def lom_set(ctx: Context, path: Path, prop: str, value: bool | int | float | str) -> dict[str, Any]:
        """Set one property on a LOM object (check with lom_describe first). Object-valued props take a path string. bool props take true/false.
        Raw Live units (e.g. DeviceParameter.value within its min..max).
        Returns the value read back in a second request (Live applies some properties a tick later); cannot run inside `batch`."""
        result = call(ctx, "lom_set", locals())
        try:
            props = forward(ctx, "lom.get", {"path": path, "props": [prop]}).get("props") or {}
        except ToolError:  # the write has already happened
            props = {}
        if prop in props:
            result["value"] = props[prop]
        else:
            result["note"] = STALE_NOTE
        if prop == "back_to_arranger":
            result["note"] = BACK_TO_ARRANGER_NOTE
        return result

    @tool(mcp)
    def lom_call(ctx: Context, path: Path, method: str, args: list[Any] = []) -> dict[str, Any]:  # noqa: B006
        """Call an allow-listed method on a LOM object (check lom_describe's methods first).
        Object args are path strings; note args are note dicts.
        May change or delete things (undoable with transport undo); cannot run inside `batch`."""
        return call(ctx, "lom_call", locals())
