"""browser.list / find / load

Stateless: the searchable index is catalog/browser_index.json, built by scripts/build_browser_index.py
from repeated browser.list calls (docs/design/phase-3.md 0.2 and 4). Items are addressed by root +
name path, because Live has no API that returns a browser item from its URI.
"""

import re
import time
from collections import deque

from .. import lom_path
from . import common
from .common import has, in_range, invalid, opt, require, safe

ROOTS = ("instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "plugins", "sounds",
         "samples", "packs", "user_library", "user_folders")
FIND_ROOTS = ("instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "plugins")
AUDIO_EXTENSIONS = (".wav", ".aif", ".aiff", ".mp3", ".flac", ".ogg", ".m4a")
FILE_KINDS = {".adg": "rack", ".adv": "preset", ".amxd": "m4l", ".als": "set", ".alc": "clip"}
MAX_DEPTH = 6
LOAD_MAX_VISITS = 3000
LOAD_TIME_BUDGET = 2.0


def browser():
    found = safe(common.app(), "browser")
    if found is None:
        raise invalid("Live's browser is not available")
    return found


def _root_node(name):
    if name not in ROOTS:
        raise invalid("root must be one of %s" % ", ".join(ROOTS))
    node = safe(browser(), name)
    if node is None:
        raise invalid("browser root '%s' is not available" % name)
    return node


def children(node):
    """Child items; `user_folders` is itself a list of items."""
    if lom_path.is_sequence(node):
        return list(node)
    return list(safe(node, "children") or [])


def _expandable(item):
    return bool(safe(item, "is_folder") or safe(item, "is_device") or not safe(item, "is_loadable"))


def _extension(text):
    match = re.search(r"(\.[A-Za-z0-9]+)$", text or "")
    return match.group(1).lower() if match else ""


def item_kind(item, root):
    if safe(item, "is_device"):
        return "device"
    ext = _extension(safe(item, "name") or "") or _extension(safe(item, "uri") or "")
    if ext in FILE_KINDS:
        return FILE_KINDS[ext]
    if ext in AUDIO_EXTENSIONS:
        return "sample"
    if root == "plugins":
        return "plugin"
    if safe(item, "is_folder"):
        return "folder"
    return "item"


def item_json(item, root, path):
    return {
        "name": safe(item, "name"),
        "uri": safe(item, "uri"),
        "root": root,
        "path": list(path),
        "kind": item_kind(item, root),
        "loadable": bool(safe(item, "is_loadable", False)),
        "folder": bool(safe(item, "is_folder", False)),
        "device": bool(safe(item, "is_device", False)),
    }


def _child_named(node, name):
    kids = children(node)
    for kid in kids:
        if safe(kid, "name") == name:
            return kid
    lower = name.lower()
    for kid in kids:
        item_name = safe(kid, "name")
        if isinstance(item_name, str) and item_name.lower() == lower:
            return kid
    return None


def _str_list(params, key):
    values = opt(params, key, "list", [])
    if not all(isinstance(v, str) for v in values):
        raise invalid("%s: expected a list of names" % key)
    return values


def _descend(root_name, name_path):
    """-> (item, the name path as Live spells it)."""
    node = _root_node(root_name)
    actual = []
    for name in name_path:
        nxt = _child_named(node, name)
        if nxt is None:
            raise invalid("no browser item '%s' under %s" % (name, "/".join([root_name] + actual)))
        node = nxt
        actual.append(safe(node, "name"))
    return node, actual


def list_items(params):
    root = require(params, "root", "str")
    name_path = _str_list(params, "name_path")
    depth = in_range("depth", opt(params, "depth", "int", 1), 1, MAX_DEPTH)
    max_items = in_range("max_items", opt(params, "max_items", "int", 500), 1, 5000)
    budget = in_range("time_budget", opt(params, "time_budget", "float", 1.0), 0.0, 5.0)
    loadable_only = opt(params, "loadable_only", "bool", True)
    started = time.monotonic()
    node, name_path = _descend(root, name_path)
    items, pending = [], []
    visited = 0
    truncated = False
    # Each queue entry is a node to expand. The first (the requested node) is always expanded so
    # repeated calls on a pending path make progress; later expansions stop at max_items/time.
    todo = deque([(node, list(name_path), 0)])
    first = True
    while todo:
        current, path, level = todo.popleft()
        if not first and (len(items) >= max_items or time.monotonic() - started > budget):
            truncated = True
            pending.append(path)
            pending.extend(p for _, p, _ in todo)
            break
        first = False
        for kid in children(current):
            visited += 1
            kid_path = path + [safe(kid, "name")]
            if not loadable_only or safe(kid, "is_loadable"):
                items.append(item_json(kid, root, kid_path))
            if _expandable(kid):
                if level + 1 < depth:
                    todo.append((kid, kid_path, level + 1))
                else:
                    pending.append(kid_path)
    return {"root": root, "name_path": name_path, "items": items, "pending": pending, "visited": visited,
            "ms": round((time.monotonic() - started) * 1000.0, 1), "truncated": truncated}


def _tokens(text):
    return re.findall(r"[0-9a-z]+", text.lower())


def find(params):
    name = require(params, "name", "str")
    tokens = _tokens(name)
    if not tokens:
        raise invalid("name: needs letters or digits")
    roots = _str_list(params, "roots") if has(params, "roots") else list(FIND_ROOTS)
    for root in roots:
        if root not in ROOTS:
            raise invalid("roots: '%s' is not one of %s" % (root, ", ".join(ROOTS)))
    max_visits = in_range("max_visits", opt(params, "max_visits", "int", 1500), 1, 20000)
    budget = in_range("time_budget", opt(params, "time_budget", "float", 0.5), 0.0, 5.0)
    limit = in_range("limit", opt(params, "limit", "int", 20), 1, 200)
    started = time.monotonic()
    found, visited = [], 0
    exhausted = True
    for root in roots:
        node = safe(browser(), root)
        if node is None:
            continue
        todo = deque((kid, [safe(kid, "name")], 1) for kid in children(node))
        while todo:
            if visited >= max_visits or len(found) >= limit or time.monotonic() - started > budget:
                exhausted = False
                break
            item, path, level = todo.popleft()
            visited += 1
            item_name = safe(item, "name") or ""
            normed = common.norm_name(item_name)
            if safe(item, "is_loadable") and all(t in normed for t in tokens):
                found.append(item_json(item, root, path))
            if level < MAX_DEPTH and _expandable(item):
                todo.extend((kid, path + [safe(kid, "name")], level + 1) for kid in children(item))
        if not exhausted:
            break
    query = common.norm_name(name)

    def exact(entry):
        stem = re.sub(r"\.[A-Za-z0-9]+$", "", entry["name"] or "")
        return 0 if common.norm_name(stem) == query or common.norm_name(entry["name"]) == query else 1

    found.sort(key=exact)
    return {"items": found[:limit], "visited": visited, "exhausted": exhausted,
            "ms": round((time.monotonic() - started) * 1000.0, 1)}


def _find_by_uri(root, uri):
    started = time.monotonic()
    todo = deque((kid, 1) for kid in children(_root_node(root)))
    visits = 0
    while todo and visits < LOAD_MAX_VISITS and time.monotonic() - started < LOAD_TIME_BUDGET:
        item, level = todo.popleft()
        visits += 1
        if safe(item, "uri") == uri:
            return item
        if level < MAX_DEPTH and _expandable(item):
            todo.extend((kid, level + 1) for kid in children(item))
    return None


def _locate(root, name_path, uri):
    try:
        item = _descend(root, name_path)[0] if name_path else None
    except Exception:
        item = None
    if item is not None and safe(item, "uri") == uri:
        return item, "path"
    item = _find_by_uri(root, uri)
    if item is None:
        raise invalid("browser item not found: %s; rebuild the index (scripts/build_browser_index.py)" % uri)
    return item, "search"


def load(song, params):
    uri = require(params, "uri", "str")
    root = require(params, "root", "str")
    if root not in ROOTS:
        raise invalid("root must be one of %s" % ", ".join(ROOTS))
    name_path = _str_list(params, "name_path")
    track = common.resolve_track(song, require(params, "track", "ref"))
    device_index = opt(params, "device_index", "int")
    if device_index is not None and device_index < 0:
        raise invalid("device_index must be >= 0")
    item, found_by = _locate(root, name_path, uri)
    if not safe(item, "is_loadable", True):
        raise invalid("browser item is not loadable: %s" % uri)

    view = song.view
    previous = view.selected_track
    before = list(track.devices)
    before_classes = [d.class_name for d in before]
    try:
        view.selected_track = track
        browser().load_item(item)
    finally:
        if previous is not None:
            view.selected_track = previous
    restored = previous is None or lom_path.same(view.selected_track, previous)

    after = list(track.devices)
    loaded = None
    for device in after:
        if not any(lom_path.same(device, old) for old in before):
            loaded = device
            break
    replaced = loaded is not None and len(after) <= len(before)
    if loaded is None and len(after) == len(before):
        for index, device in enumerate(after):
            if device.class_name != before_classes[index]:
                loaded, replaced = device, True
                break
    if loaded is not None and device_index is not None:
        target = min(device_index, len(after) - 1)
        if common.index_in(track.devices, loaded) != target:
            song.move_device(loaded, track, target)
    return {
        "loaded": common.device_summary(loaded, song) if loaded is not None else None,
        "replaced": bool(replaced),
        "pending": loaded is None,
        "devices_before": len(before),
        "devices_after": len(track.devices),
        "selected_restored": restored,
        "found_by": found_by,
    }


def register(dispatcher, surface, logger):
    dispatcher.register("browser.list", list_items, timeout=20.0, batchable=False, undo_step=False)
    dispatcher.register("browser.find", find, timeout=20.0, batchable=False, undo_step=False)
    dispatcher.register("browser.load", lambda p: load(surface.song(), p), timeout=20.0)
