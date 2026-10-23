# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build catalog/browser_index.json from Live's browser via browser.list (bridge >= 0.3.0).

    uv run --python 3.11 scripts/build_browser_index.py [--roots instruments drums ...] [--max-items 20000]

Read-only: walks each root breadth-first in time-budgeted chunks (browser.list returns the
subtrees it could not expand as `pending`) and stores loadable items with their name paths,
which load_browser_item needs because Live has no "item by URI" lookup.
"""

import argparse
import datetime
import json
import sys
import time
from collections import deque
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

OUT = Path(__file__).resolve().parent.parent / "catalog/browser_index.json"
DEFAULT_ROOTS = ["instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "plugins", "sounds",
                 "user_library"]


def build_root(call, root, max_items, depth):
    items, seen = [], set()
    queue = deque([[]])
    truncated = False
    started = time.monotonic()
    while queue:
        name_path = queue.popleft()
        result = call("browser.list", {"root": root, "name_path": name_path, "depth": depth, "max_items": 2000,
                                       "time_budget": 2.0, "loadable_only": True})
        for item in result.get("items", []):
            key = (item.get("uri"), tuple(item.get("path", [])))
            if key in seen:
                continue
            seen.add(key)
            items.append(item)
        queue.extend(result.get("pending", []))
        if len(items) >= max_items:
            truncated = True
            break
    return items[:max_items], truncated, int((time.monotonic() - started) * 1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", nargs="+", default=DEFAULT_ROOTS,
                        help="browser roots (add samples / packs explicitly; they are large)")
    parser.add_argument("--max-items", type=int, default=20000, help="per root")
    parser.add_argument("--depth", type=int, default=3)
    args = parser.parse_args()

    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    call = lambda m, p: client.call(m, p, timeout=30.0)  # noqa: E731

    all_items, roots = [], {}
    total_started = time.monotonic()
    for root in args.roots:
        try:
            items, truncated, ms = build_root(call, root, args.max_items, args.depth)
        except BridgeError as e:
            print(f"  {root:14} FAILED {e.code}: {e.message}")
            roots[root] = {"items": 0, "truncated": False, "ms": 0, "error": e.message}
            continue
        roots[root] = {"items": len(items), "truncated": truncated, "ms": ms}
        all_items.extend(items)
        print(f"  {root:14} {len(items):6} items  {ms / 1000:6.1f}s{'  (truncated)' if truncated else ''}", flush=True)
    client.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "live_version": hello.get("live_version"),
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "roots": roots,
        "items": all_items,
    }, ensure_ascii=False), encoding="utf-8")
    elapsed = time.monotonic() - total_started
    print(f"\n{len(all_items)} items in {elapsed:.1f}s -> {OUT} ({OUT.stat().st_size // 1024} KB)")
    if elapsed > 300:
        print("took over 5 minutes: consider --depth 2 for sounds (and note it in docs/api-findings.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
