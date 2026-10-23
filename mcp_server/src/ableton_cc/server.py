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
Controls Ableton Live 12 through the ClaudeBridge Remote Script (56 tools).
1. Read get_session_overview once before changing the set; get_track / get_clip for detail.
2. Group related changes in one `batch`: one write request (or batch) = one undo step. Exceptions: \
load_browser_item, duplicate_track and duplicate_scene always make their own undo step. Tell the user how many Cmd+Z a job needs.
3. Units: beats (4/4: 1 bar = 4.0), volume_db, pan -1..1, MIDI 60 = C3; meters are raw 0-1, not dB.
4. Write tools return the re-read result: check it. Clip envelopes: Session clips only; the last point must be before the \
clip end (a point at the end is moved 0.25 beat earlier).
5. No dedicated tool: lom_describe, then lom_get / lom_set / lom_call. Saving, export, freeze, grouping and filling drum \
pads are not possible: hand them to the user. Delete only what the user allowed."""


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
