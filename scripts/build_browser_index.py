# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build the browser index from Live's browser via browser.list (bridge >= 0.3.0).

    uv run --python 3.11 scripts/build_browser_index.py                 # your full index, outside the repo
    uv run --python 3.11 scripts/build_browser_index.py --public        # catalog/browser_index.json, filtered
    uv run --python 3.11 scripts/build_browser_index.py --public --from-file catalog/browser_index.json   # no Live

The repo is public, so catalog/browser_index.json is only ever written filtered (public_items below;
docs/design/phase-7-device-guides.md 5.1): no plug-in list, and of the User Library only the devices
scripts/install.sh installs. The full index goes to ~/.config/ableton-cc/browser_index.json
(or $ABLETON_CC_LOCAL_INDEX), which the MCP server prefers when it exists.

Read-only for the set: walks each root breadth-first in time-budgeted chunks (browser.list returns the
subtrees it could not expand as `pending`) and stores loadable items with their name paths,
which load_browser_item needs because Live has no "item by URI" lookup.
"""

import argparse
import datetime
import json
import os
import re
import sys
import time
from collections import Counter, deque
from pathlib import Path
from urllib.parse import unquote

from bridge_rpc import BridgeClient, BridgeError

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_FILE = ROOT / "catalog/browser_index.json"
INSTALL_SH = ROOT / "scripts/install.sh"
LOCAL_ENV = "ABLETON_CC_LOCAL_INDEX"
LOCAL_FILE = Path.home() / ".config/ableton-cc/browser_index.json"

USER_LIBRARY = "user_library"
PUBLIC_ROOTS = ["instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "sounds"]
DEFAULT_ROOTS = ["instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "plugins", "sounds",
                 USER_LIBRARY]

FILTER_VERSION = 1
M4L_TEMPLATES = (["Max Audio Effect", "Max Audio Effect"], ["Max Instrument", "Max Instrument"],
                 ["Max MIDI Effect", "Max MIDI Effect"])
USER_LIBRARY_URI = "query:UserLibrary#"
PATH_MARKS = ("/Users/", "/home/", "\\Users\\", "file:")
# The uri of Live's own devices at the top level of the three device roots: prefix + URL-encoded name.
BUILTIN_URI = {"instruments": "query:Synths#", "audio_effects": "query:AudioFx#", "midi_effects": "query:MidiFx#"}


def is_builtin_device(item):
    """True for a top-level item of a device root that has the shape of Live's own devices."""
    prefix, uri, name = BUILTIN_URI.get(item.get("root")), item.get("uri") or "", item.get("name")
    if prefix is None or not item.get("device") or item.get("path") != [name] or not uri.startswith(prefix):
        return False
    encoded = uri[len(prefix):]
    return not re.search(r"[:#/]", encoded) and unquote(encoded) == name


def allowed_paths(install_sh):
    """Browser paths (under user_library) of the .amxd devices listed in install.sh's M4L_DEVICES."""
    block = re.search(r"^M4L_DEVICES=\((.*?)^\)", install_sh, flags=re.M | re.S)
    entries = re.findall(r'^\s*"([^"|]+)\.amxd\|([^"|]+)"', block.group(1) if block else "", flags=re.M)
    return [["Presets", *target.split("/"), source.rsplit("/", 1)[-1]] for source, target in entries]


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def public_items(items, allowed):
    """-> (items that may be published, [(number of the rule that dropped it, item), ...]).

    `allowed` is allowed_paths(): the User Library paths of this project's own devices."""
    allowed_names = {path[-1] for path in allowed}
    user_names = {i.get("name") for i in items if i.get("root") == USER_LIBRARY} - allowed_names

    def dropped_by(item):
        root, name, path = item.get("root"), item.get("name"), item.get("path")
        if root == USER_LIBRARY:
            if path not in allowed:
                return 2
        elif root not in PUBLIC_ROOTS:
            return 1
        elif root == "max_for_live":  # where a user's own M4L devices show up
            if path not in M4L_TEMPLATES and name not in allowed_names:
                return 3
        elif (item.get("uri") or "").startswith(USER_LIBRARY_URI) and name not in allowed_names:
            return 4
        elif name in user_names and not is_builtin_device(item):  # a saved preset listed under its device
            return 5
        if any(mark in text or mark in unquote(text) for text in _strings(item) for mark in PATH_MARKS):
            return 6
        return None

    kept, dropped = [], []
    for item in items:
        rule = dropped_by(item)
        if rule is None:
            kept.append(item)
        else:
            dropped.append((rule, item))
    return kept, dropped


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


def walk(roots, max_items, depth, quiet_errors=False):
    """The full index read from Live, or None when the bridge cannot be reached."""
    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return None
    call = lambda m, p: client.call(m, p, timeout=30.0)  # noqa: E731

    all_items, infos = [], {}
    started = time.monotonic()
    for root in roots:
        try:
            items, truncated, ms = build_root(call, root, max_items, depth)
        except BridgeError as e:
            # the message can hold the name of a browser folder: --public output gets copied into docs
            print(f"  {root:14} FAILED {e.code}{'' if quiet_errors else f': {e.message}'}")
            infos[root] = {"items": 0, "truncated": False, "ms": 0, "error": e.message}
            continue
        infos[root] = {"items": len(items), "truncated": truncated, "ms": ms}
        all_items.extend(items)
        print(f"  {root:14} {len(items):6} items  {ms / 1000:6.1f}s{'  (truncated)' if truncated else ''}", flush=True)
    client.close()
    elapsed = time.monotonic() - started
    print(f"walked {len(all_items)} items in {elapsed:.1f}s")
    if elapsed > 300:
        print("took over 5 minutes: consider --depth 2 for sounds (and note it in docs/api-findings.md)")
    return {"live_version": hello.get("live_version"),
            "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "roots": infos, "items": all_items}


def write_json(path, data, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode), "w", encoding="utf-8") as f:
        os.fchmod(f.fileno(), mode)
        f.write(json.dumps(data, ensure_ascii=False))
    os.replace(tmp, path)


def write_public(data, show_dropped=False):
    """Filter `data` and write it to the repo. The only code that writes PUBLIC_FILE. -> exit code."""
    allowed = allowed_paths(INSTALL_SH.read_text(encoding="utf-8"))
    if not allowed:
        print(f"found no .amxd in M4L_DEVICES of {INSTALL_SH}: nothing written", file=sys.stderr)
        return 1
    roots = data.get("roots") or {}
    failed = [root for root, info in roots.items() if info.get("error")]
    if failed:
        print(f"could not read {', '.join(failed)}: nothing written", file=sys.stderr)
        return 1
    if USER_LIBRARY not in roots or roots[USER_LIBRARY].get("truncated"):
        # rule 5 recognises saved presets by their User Library names, so it needs all of them
        print("the User Library was not read completely: nothing written", file=sys.stderr)
        return 1

    items = data.get("items") or []
    kept, dropped = public_items(items, allowed)
    walked, written = Counter(i.get("root") for i in items), Counter(i.get("root") for i in kept)
    dropped_roots = Counter(i.get("root") for _, i in dropped)
    # filtering a file that was filtered before keeps the record of what was dropped then
    recorded = Counter((data.get("filter") or {}).get("dropped") or {}) + dropped_roots
    write_json(PUBLIC_FILE, {
        "live_version": data.get("live_version"),
        "generated_at": data.get("generated_at"),
        "public": True,
        "filter": {"version": FILTER_VERSION, "user_library_allowed": allowed, "dropped": dict(recorded)},
        "roots": {root: {**info, "items": written[root]} for root, info in roots.items()
                  if root in PUBLIC_ROOTS or root == USER_LIBRARY},
        "items": kept,
    }, 0o644)

    print(f"\n  {'root':14} {'walked':>7} {'written':>7} {'dropped':>7}")
    for root in roots:
        print(f"  {root:14} {walked[root]:7} {written[root]:7} {dropped_roots[root]:7}")
    rules = Counter(rule for rule, _ in dropped)
    print("  dropped per rule (phase-7-device-guides.md 5.1): " + ", ".join(f"{r}: {rules[r]}" for r in range(1, 7)))
    present = [i.get("path") for i in kept if i.get("root") == USER_LIBRARY]
    for path in allowed:
        if path not in present:
            print(f"  [info] {path[-1]} is not in the User Library index (not installed, or listed elsewhere)")
    if show_dropped:
        print("dropped items (personal: do not copy into docs, commits or reports):", file=sys.stderr)
        for rule, item in dropped:
            print(f"  rule {rule} {item.get('root')}: {' / '.join(map(str, item.get('path') or []))}", file=sys.stderr)
    print(f"{len(kept)} items -> {PUBLIC_FILE} ({PUBLIC_FILE.stat().st_size // 1024} KB)")
    return 0


def local_target():
    """Where the full index goes, or None when that would be nowhere or inside the repo."""
    env = os.environ.get(LOCAL_ENV)
    if env == "":
        print(f"{LOCAL_ENV} is empty (no local index): nothing to write", file=sys.stderr)
        return None
    path = (Path(env).expanduser() if env else LOCAL_FILE).resolve()
    if any(parent.exists() and parent.samefile(ROOT) for parent in path.parents):
        print(f"{path} is inside the repo: the unfiltered index must stay outside it", file=sys.stderr)
        return None
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--public", action="store_true",
                        help="write the filtered catalog/browser_index.json instead of the local index")
    parser.add_argument("--from-file", type=Path, metavar="PATH",
                        help="with --public: filter this index file instead of reading Live")
    parser.add_argument("--show-dropped", action="store_true",
                        help="with --public: list the dropped items on stderr (personal names; do not copy them)")
    parser.add_argument("--roots", nargs="+",
                        help="browser roots, replacing the default ones (samples / packs are large; not with --public)")
    parser.add_argument("--max-items", type=int, default=20000, help="per root")
    parser.add_argument("--depth", type=int, default=3)
    args = parser.parse_args(argv)
    if not args.public and (args.from_file or args.show_dropped):
        parser.error("--from-file and --show-dropped need --public")
    if args.from_file and args.roots:
        parser.error("--roots does not apply to --from-file")

    if args.public:
        roots = [r for r in args.roots or PUBLIC_ROOTS if r != USER_LIBRARY] + [USER_LIBRARY]
        refused = [r for r in roots if r not in PUBLIC_ROOTS and r != USER_LIBRARY]
        if refused:
            print(f"--public does not take these roots: {', '.join(refused)}. Nothing written.", file=sys.stderr)
            return 2
        if args.from_file:
            data = json.loads(args.from_file.read_text(encoding="utf-8"))
        else:
            data = walk(roots, args.max_items, args.depth, quiet_errors=True)
        return 2 if data is None else write_public(data, args.show_dropped)

    target = local_target()
    if target is None:
        return 2
    data = walk(args.roots or DEFAULT_ROOTS, args.max_items, args.depth)
    if data is None:
        return 2
    write_json(target, data, 0o600)
    print(f"{len(data['items'])} items -> {target} ({target.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
