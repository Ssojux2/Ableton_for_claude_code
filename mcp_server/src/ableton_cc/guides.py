"""Instrument guides: the index in the ableton-instruments skill and the documents it lists (phase-7.md 2).

The guides live in `.claude/skills/ableton-instruments/`: `SKILL.md` holds the index table and
`instruments/<slug>.md` one document per instrument. Both are optional: a missing index means no
guides, never an error at server start. Files are re-read when their mtime or size changes.
"""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

log = logging.getLogger("ableton_cc.guides")

SKILL_NAME = "ableton-instruments"
MAX_GUIDE_CHARS = 20000  # the panel cuts tool results at 30000 characters

PLUGIN_CLASSES = ("PluginDevice", "AuPluginDevice")

# Instrument Rack presets hold the instrument inside a chain, and the rack summary lists chain devices by
# name only, so attach() reads their class_name with lom.get: at most this many reads for one tool call.
RACK_CLASS = "InstrumentGroupDevice"
MAX_RACK_CHAINS = 4
MAX_CHAIN_DEVICES = 2
MAX_RACK_READS = MAX_RACK_CHAINS * MAX_CHAIN_DEVICES

# | `key` | kind | `insert name` | `slug` |
INDEX_ROW = re.compile(r"^\| `([^`]+)` \| (live|plugin|hardware) \| `([^`]+)` \| `([a-z0-9-]+)` \|$")

SKILLS_DIR = Path(os.environ.get("ABLETON_CC_SKILLS_DIR") or Path(__file__).resolve().parents[3] / ".claude" / "skills")


@dataclass(frozen=True)
class GuideRow:
    key: str   # class_name for kind "live", the browser name of the plugin for kind "plugin"
    kind: str  # live | plugin | hardware
    name: str  # the name insert_device / load_browser_item takes
    slug: str  # instruments/<slug>.md


def skills_dir() -> Path:
    """The skills folder; the env var is read on every call so tests can point it elsewhere."""
    env = os.environ.get("ABLETON_CC_SKILLS_DIR")
    return Path(env) if env else SKILLS_DIR


def guide_dir() -> Path:
    return skills_dir() / SKILL_NAME


def guide_path(slug: str) -> Path:
    return guide_dir() / "instruments" / f"{slug}.md"


@lru_cache(maxsize=32)
def _read_text(path: str, mtime_ns: int, size: int) -> str:
    # mtime_ns and size are part of the cache key only: a changed file gets a new entry.
    with open(path, encoding="utf-8") as f:
        return f.read()


def _text(path: Path) -> str | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return _read_text(str(path), st.st_mtime_ns, st.st_size)


def parse_index(text: str) -> list[GuideRow]:
    rows = []
    for line in text.splitlines():
        match = INDEX_ROW.match(line.strip())
        if match:
            rows.append(GuideRow(*match.groups()))
    return rows


def load_index() -> list[GuideRow]:
    """Rows of the index table in SKILL.md; empty when the skill is missing."""
    text = _text(guide_dir() / "SKILL.md")
    return parse_index(text) if text is not None else []


def _same(a: str | None, b: str | None) -> bool:
    return a is not None and b is not None and a.strip().casefold() == b.strip().casefold()


def available() -> list[str]:
    """Slugs of the guides that can be read: an index row whose document exists."""
    return sorted(row.slug for row in load_index() if guide_path(row.slug).is_file())


def guide_for(class_name: str | None, name: str | None = None, class_display_name: str | None = None) -> str | None:
    """The guide slug for a device, or None. Plugins all share a class_name, so they match by name."""
    if not class_name:
        return None
    plugin = class_name in PLUGIN_CLASSES
    for row in load_index():
        if plugin:
            match = row.kind == "plugin" and (_same(row.key, class_display_name) or _same(row.key, name))
        else:
            match = row.kind == "live" and row.key == class_name
        if match:
            return row.slug if guide_path(row.slug).is_file() else None
    return None


def read_guide(ref: str) -> dict:
    """The guide named by slug, key or insert name (case-insensitive). ValueError when there is none."""
    rows = load_index()
    for row in rows:
        if any(_same(ref, candidate) for candidate in (row.slug, row.key, row.name)):
            text = _text(guide_path(row.slug))
            if text is None:
                break
            return {"guide": row.slug, "key": row.key, "kind": row.kind, "name": row.name, "chars": len(text),
                    "text": text}
    available = ", ".join(sorted(row.slug for row in rows)) or "none"
    raise ValueError(f"no guide '{ref}'; available: {available}")


# ------------------------------------------------------------------ attaching to tool results


def _device_guide(device: dict[str, Any]) -> str | None:
    return guide_for(device.get("class_name"), device.get("name"), device.get("class_display_name"))


def _chain_guides(ctx: Any, rack: dict[str, Any], budget: list[int]) -> list[dict[str, Any]]:
    """Guides of the devices inside an Instrument Rack's chains; stops a chain at its first device with a guide."""
    from .tools._common import forward

    found = []
    for chain in rack["chains"][:MAX_RACK_CHAINS]:
        if not isinstance(chain, dict) or not isinstance(chain.get("path"), str):
            continue
        for j in range(min(len(chain.get("devices") or []), MAX_CHAIN_DEVICES)):
            if budget[0] <= 0:
                return found
            budget[0] -= 1
            path = f"{chain['path']} devices {j}"
            props = forward(ctx, "lom.get", {"path": path, "props": ["class_name", "name", "class_display_name"]})
            props = props.get("props") or {}
            slug = _device_guide(props)
            if slug:
                found.append({"device": path, "name": props.get("name"), "guide": slug})
                break
    return found


def _attach_device(ctx: Any, device: Any, budget: list[int] | None) -> None:
    if not isinstance(device, dict):
        return
    slug = _device_guide(device)
    if slug:
        device["guide"] = slug
    if budget is not None and device.get("class_name") == RACK_CLASS and isinstance(device.get("chains"), list):
        found = _chain_guides(ctx, device, budget)
        if found:
            device["chain_guides"] = found


def attach(ctx: Any, tool: str, result: Any, budget: list[int] | None = None) -> Any:
    """Add "guide" (and "chain_guides" for an Instrument Rack) to a device tool's result, in place.

    The result is returned also when anything here fails: the device is already loaded by then, and an
    error would make the model load it a second time. `budget` is the number of lom.get reads left
    ([n], shared by the results of one batch); get_track never reads into racks.
    """
    try:
        if not isinstance(result, dict) or not load_index():
            return result
        if budget is None:
            budget = [MAX_RACK_READS]
        if tool in ("get_device", "insert_device"):
            _attach_device(ctx, result, budget)
        elif tool == "load_browser_item":
            _attach_device(ctx, result.get("loaded"), budget)
        elif tool == "get_track":
            for device in result.get("devices") or []:
                _attach_device(ctx, device, None)
    except Exception as e:  # noqa: BLE001 - see the docstring: never fail the tool over a guide
        log.debug("guide not attached to %s result: %r", tool, e)
    return result
