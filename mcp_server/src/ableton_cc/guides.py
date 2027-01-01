"""Device guides: the index in the ableton-instruments skill and the documents it lists
(docs/design/phase-7-device-guides.md 2, 4).

The guides live in `.claude/skills/ableton-instruments/`: `INDEX.md` holds the index table and
`instruments/`, `audio-effects/`, `midi-effects/` one document per device. All are optional: a missing
index means no guides, never an error at server start. Files are re-read when their mtime or size changes.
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

INDEX_FILE = "INDEX.md"
FOLDERS = {"instrument": "instruments", "audio_effect": "audio-effects", "midi_effect": "midi-effects"}

# Plugins and Max for Live devices share a class_name, so they are matched by name.
PLUGIN_CLASSES = ("PluginDevice", "AuPluginDevice")
M4L_CLASSES = ("MxDeviceInstrument", "MxDeviceAudioEffect", "MxDeviceMidiEffect")

# A rack summary lists the devices in its chains by name only. Names that are in the index cost nothing; a
# chain of an Instrument Rack without an instrument guide is read with lom.get (a preset's instrument may be
# renamed): at most MAX_RACK_READS reads for one tool call. Drum Racks are left out: many pads, and their
# guide explains how to read them.
INSTRUMENT_RACK = "InstrumentGroupDevice"
RACK_CLASSES = (INSTRUMENT_RACK, "AudioEffectGroupDevice", "MidiEffectGroupDevice")
MAX_RACK_CHAINS = 4
MAX_CHAIN_NAMES = 4
MAX_CHAIN_READS = 2
MAX_RACK_READS = MAX_RACK_CHAINS * MAX_CHAIN_READS
MAX_CHAIN_GUIDES = 8

# | `key` | kind | group | `insert name` | `slug` |
INDEX_ROW = re.compile(r"^\| `([^`]+)` \| (live|m4l|plugin|hardware) \| (instrument|audio_effect|midi_effect) "
                       r"\| `([^`]+)` \| `([a-z0-9-]+)` \|$")

SKILLS_DIR = Path(os.environ.get("ABLETON_CC_SKILLS_DIR") or Path(__file__).resolve().parents[3] / ".claude" / "skills")


@dataclass(frozen=True)
class GuideRow:
    key: str    # class_name for kind "live", the browser name for the other kinds
    kind: str   # live | m4l | plugin | hardware
    group: str  # instrument | audio_effect | midi_effect, as `type` in the device catalog
    name: str   # the name insert_device / load_browser_item takes
    slug: str   # the document: <folder of the group>/<slug>.md


def skills_dir() -> Path:
    """The skills folder; the env var is read on every call so tests can point it elsewhere."""
    env = os.environ.get("ABLETON_CC_SKILLS_DIR")
    return Path(env) if env else SKILLS_DIR


def guide_dir() -> Path:
    return skills_dir() / SKILL_NAME


def guide_path(row: GuideRow) -> Path:
    return guide_dir() / FOLDERS[row.group] / f"{row.slug}.md"


@lru_cache(maxsize=128)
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
    """Rows of the index table in INDEX.md; empty when it is missing."""
    text = _text(guide_dir() / INDEX_FILE)
    return parse_index(text) if text is not None else []


def _same(a: str | None, b: str | None) -> bool:
    return a is not None and b is not None and a.strip().casefold() == b.strip().casefold()


def available() -> list[str]:
    """Slugs of the guides that can be read: an index row whose document exists."""
    return sorted(row.slug for row in load_index() if guide_path(row).is_file())


def _with_document(row: GuideRow) -> GuideRow | None:
    return row if guide_path(row).is_file() else None


def _row_for(class_name: str | None, name: str | None, class_display_name: str | None) -> GuideRow | None:
    if not class_name:
        return None
    by_name = "plugin" if class_name in PLUGIN_CLASSES else "m4l" if class_name in M4L_CLASSES else None
    for row in load_index():
        if by_name:
            match = row.kind == by_name and (_same(row.key, class_display_name) or _same(row.key, name))
        else:
            match = row.kind == "live" and row.key == class_name
        if match:
            return _with_document(row)
    return None


def guide_for(class_name: str | None, name: str | None = None, class_display_name: str | None = None) -> str | None:
    """The guide slug for a device, or None. Live's devices match by class_name, plugins and M4L devices by name."""
    row = _row_for(class_name, name, class_display_name)
    return row.slug if row else None


def row_by_name(name: Any) -> GuideRow | None:
    """The row of one of Live's own devices (live, m4l) with this insert name; None without a document."""
    if not isinstance(name, str):
        return None
    for row in load_index():
        if row.kind in ("live", "m4l") and _same(row.name, name):
            return _with_document(row)
    return None


def read_guide(ref: str) -> dict:
    """The guide named by slug, key or insert name (case-insensitive). ValueError when there is none."""
    rows = load_index()
    for row in rows:
        if any(_same(ref, candidate) for candidate in (row.slug, row.key, row.name)):
            text = _text(guide_path(row))
            if text is None:
                break
            return {"guide": row.slug, "key": row.key, "kind": row.kind, "group": row.group, "name": row.name,
                    "chars": len(text), "text": text}
    available = ", ".join(sorted(row.slug for row in rows)) or "none"
    raise ValueError(f"no guide '{ref}'; available: {available}")


# ------------------------------------------------------------------ attaching to tool results


def _device_guide(device: dict[str, Any]) -> str | None:
    return guide_for(device.get("class_name"), device.get("name"), device.get("class_display_name"))


def _chain_guides(ctx: Any, rack: dict[str, Any], budget: list[int]) -> list[dict[str, Any]]:
    """Guides of the devices in the first chains of a rack, in chain and device order."""
    found: list[tuple[int, int, str, dict[str, Any]]] = []  # (chain, device, group, entry)
    chains = [(i, c["path"], [*(c.get("devices") or [])]) for i, c in enumerate(rack["chains"][:MAX_RACK_CHAINS])
              if isinstance(c, dict) and isinstance(c.get("path"), str)]

    def add(i: int, j: int, path: str, name: Any, row: GuideRow) -> None:
        found.append((i, j, row.group, {"device": f"{path} devices {j}", "name": name, "guide": row.slug}))

    unread = []  # (chain, path, device numbers) of the chains whose instrument is still unknown
    for i, path, names in chains:
        rows = [row_by_name(name) for name in names[:MAX_CHAIN_NAMES]]
        for j, row in enumerate(rows):
            if row:
                add(i, j, path, names[j], row)
        if not any(row and row.group == "instrument" for row in rows):
            unread.append((i, path, [j for j, row in enumerate(rows) if row is None][:MAX_CHAIN_READS]))
    if rack.get("class_name") == INSTRUMENT_RACK:
        try:
            _read_chains(ctx, unread, budget, add)
        except Exception as e:  # noqa: BLE001 - keep what the names gave
            log.debug("rack chains not read: %r", e)

    found.sort(key=lambda f: f[:2])
    for k in range(len(found) - 1, -1, -1):  # too many: effects go first, from the end
        if len(found) > MAX_CHAIN_GUIDES and found[k][2] != "instrument":
            del found[k]
    return [entry for *_, entry in found[:MAX_CHAIN_GUIDES]]


def _read_chains(ctx: Any, unread: list[tuple[int, str, list[int]]], budget: list[int], add: Any) -> None:
    from .tools._common import forward

    for i, path, numbers in unread:
        for j in numbers:
            if budget[0] <= 0:
                return
            budget[0] -= 1
            props = forward(ctx, "lom.get", {"path": f"{path} devices {j}",
                                             "props": ["class_name", "name", "class_display_name"]})
            props = props.get("props") or {}
            row = _row_for(props.get("class_name"), props.get("name"), props.get("class_display_name"))
            if row:
                add(i, j, path, props.get("name"), row)
                if row.group == "instrument":
                    break


def _attach_device(ctx: Any, device: Any, budget: list[int] | None) -> None:
    if not isinstance(device, dict):
        return
    slug = _device_guide(device)
    if slug:
        device["guide"] = slug
    if budget is not None and device.get("class_name") in RACK_CLASSES and isinstance(device.get("chains"), list):
        found = _chain_guides(ctx, device, budget)
        if found:
            device["chain_guides"] = found


def attach(ctx: Any, tool: str, result: Any, budget: list[int] | None = None) -> Any:
    """Add "guide" (and "chain_guides" for the devices in a rack's chains) to a device tool's result, in place.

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
