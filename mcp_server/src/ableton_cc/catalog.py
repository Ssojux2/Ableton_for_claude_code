"""Read-only access to the generated catalogs in `catalog/` (phase-3.md 7.1, 7.2).

`devices.json` comes from scripts/dump_device_catalog.py and `browser_index.json` from
scripts/build_browser_index.py. Both are optional: the loaders return None when a file is missing.
Files are re-read when their mtime or size changes.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

CATALOG_DIR = Path(os.environ.get("ABLETON_CC_CATALOG_DIR") or Path(__file__).resolve().parents[3] / "catalog")

DEVICES_FILE = "devices.json"
BROWSER_INDEX_FILE = "browser_index.json"

# Tie-break order for search results (phase-3.md 7.1).
ROOT_ORDER = ("instruments", "drums", "audio_effects", "midi_effects", "sounds", "max_for_live", "plugins",
              "user_library", "samples")

_EXTENSIONS = (".adg", ".adv", ".amxd", ".als", ".alc", ".wav", ".aif", ".aiff", ".mp3", ".flac", ".ogg", ".m4a")


def catalog_dir() -> Path:
    """The catalog folder; the env var is read on every call so tests can point it elsewhere."""
    env = os.environ.get("ABLETON_CC_CATALOG_DIR")
    return Path(env) if env else CATALOG_DIR


@lru_cache(maxsize=8)
def _read_json(path: str, mtime_ns: int, size: int) -> Any:
    # mtime_ns and size are part of the cache key only: a changed file gets a new entry.
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _load(name: str) -> Any | None:
    path = catalog_dir() / name
    try:
        st = path.stat()
    except OSError:
        return None
    return _read_json(str(path), st.st_mtime_ns, st.st_size)


def load_devices() -> dict[str, Any] | None:
    """catalog/devices.json: {"live_version","generated_at","devices":{name: {...}},"failed":[...]} or None."""
    data = _load(DEVICES_FILE)
    return data if isinstance(data, dict) else None


def load_browser_index() -> dict[str, Any] | None:
    """catalog/browser_index.json: {"live_version","generated_at","roots":{...},"items":[...]} or None."""
    data = _load(BROWSER_INDEX_FILE)
    return data if isinstance(data, dict) else None


# ------------------------------------------------------------------ search


def _tokens(text: str) -> list[str]:
    return [t for t in text.lower().split() if t]


def _stem(name: str) -> str:
    lower = name.lower()
    for ext in _EXTENSIONS:
        if lower.endswith(ext):
            return lower[: -len(ext)]
    return lower


def score_item(item: dict[str, Any], query: str, tokens: list[str] | None = None) -> int:
    """100 exact name, 80 name starts with the query, 60 all tokens in the name, 30 all tokens in the path, else 0."""
    q = query.strip().lower()
    tokens = tokens if tokens is not None else _tokens(q)
    if not q or not tokens:
        return 0
    name = str(item.get("name") or "").lower()
    if name == q or _stem(name) == q:
        return 100
    if name.startswith(q):
        return 80
    if all(t in name for t in tokens):
        return 60
    path = " / ".join(str(p) for p in item.get("path") or []).lower()
    if all(t in path for t in tokens):
        return 30
    return 0


def _root_rank(root: Any) -> int:
    try:
        return ROOT_ORDER.index(root)
    except ValueError:
        return len(ROOT_ORDER)


def search_index(
    index: dict[str, Any],
    query: str,
    roots: list[str] | None = None,
    kinds: list[str] | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Matching index items, best first: score, then shorter path, then root order (phase-3.md 7.1)."""
    tokens = _tokens(query)
    root_set = set(roots) if roots else None
    kind_set = set(kinds) if kinds else None
    scored = []
    for item in index.get("items") or []:
        if not isinstance(item, dict):
            continue
        if root_set is not None and item.get("root") not in root_set:
            continue
        if kind_set is not None and item.get("kind") not in kind_set:
            continue
        score = score_item(item, query, tokens)
        if score:
            scored.append((-score, len(item.get("path") or []), _root_rank(item.get("root")),
                           str(item.get("name") or "").lower(), item))
    scored.sort(key=lambda s: s[:4])
    items = [s[4] for s in scored]
    return items if limit is None else items[:limit]


def index_info(index: dict[str, Any] | None) -> dict[str, Any] | None:
    """{"generated_at","age_days","items"} for tool results; age_days is None when the date is unreadable."""
    if index is None:
        return None
    generated = index.get("generated_at")
    return {"generated_at": generated, "age_days": age_days(generated), "items": len(index.get("items") or [])}


def age_days(generated_at: Any, now: datetime | None = None) -> float | None:
    now = now or datetime.now(timezone.utc)
    try:
        if isinstance(generated_at, (int, float)):
            then = datetime.fromtimestamp(float(generated_at), timezone.utc)
        else:
            text = str(generated_at).strip()
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            then = datetime.fromisoformat(text)
            if then.tzinfo is None:
                then = then.astimezone()  # naive timestamps are local time
    except (TypeError, ValueError, OverflowError, OSError):
        return None
    return round((now - then).total_seconds() / 86400.0, 1)
