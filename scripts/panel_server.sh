#!/usr/bin/env bash
# Run the ableton MCP server in streamable HTTP mode for the Live panel (docs/design/phase-5.md 2).
# Default: http://127.0.0.1:8765/mcp (or $ABLETON_CC_HTTP_PORT), bearer token = ~/.config/ableton-cc/token.
# Extra arguments go to ableton-cc-mcp, e.g. --port 8766. Stop with Ctrl+C.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec uv run --directory "$ROOT/mcp_server" ableton-cc-mcp --http "$@"
