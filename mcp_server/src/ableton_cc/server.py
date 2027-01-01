"""MCP server `ableton` (stdio; `--http` for the Live panel): forwards tool calls to the ClaudeBridge Remote Script in Live."""

import argparse
import logging
import os
import sys
from collections.abc import AsyncIterator, Sequence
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
pads are not possible: hand them to the user. Delete only what the user allowed.
6. Device guides: Live's own instruments, audio effects and MIDI effects have guides (device_catalog lists them). Before \
setting a device's parameters (also before a batch that loads it and sets it), read its guide once per session with \
device_catalog guide="<name>". Device results carry "guide" or "chain_guides" as a reminder; a device without one has no \
guide, so use the names get_device returns. Parameter names that look alike mean different things on different devices.
7. A launched Session clip or scene keeps its track off the Arrangement (arrangement_overridden: true). To hear the \
Arrangement, first call set_session_state back_to_arrangement=true; it stops those Session clips, so ask if the user is \
listening to them."""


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


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """No arguments = stdio (Claude Code, `.mcp.json`). `--http` = streamable HTTP for the Live panel."""
    from .http import DEFAULT_HTTP_PORT, LOOPBACK_HOSTS

    parser = argparse.ArgumentParser(prog="ableton-cc-mcp", description="ableton MCP server (stdio by default)")
    parser.add_argument("--http", action="store_true", help="serve streamable HTTP at /mcp instead of stdio")
    parser.add_argument("--port", type=int, default=None,
                        help=f"HTTP port (default: $ABLETON_CC_HTTP_PORT or {DEFAULT_HTTP_PORT})")
    parser.add_argument("--host", default=None, help="HTTP bind host, loopback only (default: 127.0.0.1)")
    parser.add_argument("--exit-with-stdin", action="store_true", help="exit when stdin is closed (panel spawn)")
    args = parser.parse_args(argv)
    if not args.http:
        if args.port is not None or args.host is not None or args.exit_with_stdin:
            parser.error("--port, --host and --exit-with-stdin need --http")
        return args
    if args.host is None:
        args.host = "127.0.0.1"
    if args.host not in LOOPBACK_HOSTS:
        parser.error("panel HTTP mode binds loopback only")
    if args.port is None:
        env_port = os.environ.get("ABLETON_CC_HTTP_PORT", "")
        try:
            args.port = int(env_port) if env_port else DEFAULT_HTTP_PORT
        except ValueError:
            parser.error(f"ABLETON_CC_HTTP_PORT is not a number: {env_port!r}")
    if not 1 <= args.port <= 65535:
        parser.error(f"invalid port {args.port}")
    return args


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    # stdout carries the MCP protocol in stdio mode; logs go to stderr only.
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    log.info("starting ableton MCP server (bridge port %s)", os.environ.get("ABLETON_CC_PORT", DEFAULT_PORT))
    if not args.http:
        mcp.run()
        return
    from .http import run_http

    run_http(
        mcp,
        host=args.host,
        port=args.port,
        token_path=os.environ.get("ABLETON_CC_TOKEN_PATH", DEFAULT_TOKEN_PATH),
        exit_with_stdin=args.exit_with_stdin,
    )


if __name__ == "__main__":
    main()
