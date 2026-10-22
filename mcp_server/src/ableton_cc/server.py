"""stdio MCP server `ableton`: forwards tool calls to the ClaudeBridge Remote Script in Live."""

import logging
import os
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from mcp.server import MCPServer

from .bridge_client import DEFAULT_HOST, DEFAULT_PORT, DEFAULT_TOKEN_PATH, BridgeClient
from .tools import register_all

log = logging.getLogger("ableton_cc")

INSTRUCTIONS = """\
Controls Ableton Live through the ClaudeBridge Remote Script.
1. Look at get_session_overview once before changing the set; use get_track / get_clip for detail.
2. Send related changes as one `batch`: one batch = one undo step; separate calls = separate undo steps.
3. Times and lengths are beats (4/4: 1 bar = 4.0). Volume via volume_db, pan -1..1.
4. Write tools return the re-read result; check it before the next step, re-read with get_* when unsure.
5. Without a dedicated tool, check lom_describe, then use lom_get / lom_set / lom_call. Saving, export, \
freeze and grouping are not possible: hand them to the user. Delete only what the user allowed."""


@dataclass
class AppState:
    client: BridgeClient


def create_server(port: int | None = None, token_path: str | os.PathLike[str] | None = None) -> MCPServer:
    """Build the server. Tests pass the fake bridge's port and a temporary token file."""
    if port is None:
        port = int(os.environ.get("ABLETON_CC_PORT", DEFAULT_PORT))
    if token_path is None:
        token_path = os.environ.get("ABLETON_CC_TOKEN_PATH", DEFAULT_TOKEN_PATH)
    bridge_port = port
    bridge_token_path = token_path

    @asynccontextmanager
    async def lifespan(server: MCPServer) -> AsyncIterator[AppState]:
        # Connecting is lazy (first tool call), so the server starts even when Live is not running.
        client = BridgeClient(DEFAULT_HOST, bridge_port, bridge_token_path)
        try:
            yield AppState(client=client)
        finally:
            client.close()

    server = MCPServer("ableton", instructions=INSTRUCTIONS, lifespan=lifespan)
    register_all(server)
    return server


mcp = create_server()


def main() -> None:
    # stdout carries the MCP protocol; logs go to stderr only.
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    log.info("starting ableton MCP server (bridge port %s)", os.environ.get("ABLETON_CC_PORT", DEFAULT_PORT))
    mcp.run()


if __name__ == "__main__":
    main()
