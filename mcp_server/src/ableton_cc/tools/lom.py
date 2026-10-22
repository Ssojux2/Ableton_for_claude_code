from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import Field

from ._common import Path, call, tool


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
        """Set one property on a LOM object (check with lom_describe first). Object-valued props take a path string.
        Raw Live units (e.g. DeviceParameter.value within its min..max).
        Returns the value re-read after the change; cannot run inside `batch`."""
        return call(ctx, "lom_set", locals())

    @tool(mcp)
    def lom_call(ctx: Context, path: Path, method: str, args: list[Any] = []) -> dict[str, Any]:  # noqa: B006
        """Call an allow-listed method on a LOM object (check lom_describe's methods first).
        Object args are path strings; note args are note dicts.
        May change or delete things (undoable with transport undo); cannot run inside `batch`."""
        return call(ctx, "lom_call", locals())
