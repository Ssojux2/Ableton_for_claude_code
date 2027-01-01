"""Read-only access to the generated catalogs in `catalog/` (phase-3.md 7.1, 7.2).

`devices.json` comes from scripts/dump_device_catalog.py and `browser_index.json` from
scripts/build_browser_index.py. Both are optional: the loaders return None when a file is missing.
Files are re-read when their mtime or size changes.

The repo's browser_index.json is the public one: it leaves out the user's User Library and plug-ins. The
user's own full index (~/.config/ableton-cc/browser_index.json) is used instead of it when it exists
(phase-7-device-guides.md 5.1).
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
LOCAL_INDEX = Path("~/.config/ableton-cc/browser_index.json")

# Tie-break order for search results (phase-3.md 7.1).
ROOT_ORDER = ("instruments", "drums", "audio_effects", "midi_effects", "sounds", "max_for_live", "plugins",
              "user_library", "samples")

_EXTENSIONS = (".adg", ".adv", ".amxd", ".als", ".alc", ".wav", ".aif", ".aiff", ".mp3", ".flac", ".ogg", ".m4a")


def catalog_dir() -> Path:
    """The catalog folder; the env var is read on every call so tests can point it elsewhere."""
    env = os.environ.get("ABLETON_CC_CATALOG_DIR")
    return Path(env) if env else CATALOG_DIR


def local_index_path() -> Path | None:
    """The user's own index outside the repo; ABLETON_CC_LOCAL_INDEX moves it, empty turns it off (None)."""
    env = os.environ.get("ABLETON_CC_LOCAL_INDEX")
    if env == "":
        return None
    return Path(env or LOCAL_INDEX).expanduser()


@lru_cache(maxsize=8)
def _read_json(path: str, mtime_ns: int, size: int) -> Any:
    # mtime_ns and size are part of the cache key only: a changed file gets a new entry.
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=4)
def _read_index(path: str, mtime_ns: int, size: int, file: str) -> dict[str, Any] | None:
    data = _read_json(path, mtime_ns, size)
    return {**data, "file": file} if isinstance(data, dict) else None


def _load(path: Path, read: Any = _read_json, *args: Any) -> Any | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return read(str(path), st.st_mtime_ns, st.st_size, *args)


def load_devices() -> dict[str, Any] | None:
    """catalog/devices.json: {"live_version","generated_at","devices":{name: {...}},"failed":[...]} or None."""
    data = _load(catalog_dir() / DEVICES_FILE)
    return data if isinstance(data, dict) else None


def load_browser_index() -> dict[str, Any] | None:
    """The local index when it exists and is readable, else catalog/browser_index.json, else None:
    {"live_version","generated_at","roots":{...},"items":[...],"file":"local"|"public"}.

    They are not merged: the local index already holds everything the public one does."""
    local = local_index_path()
    if local is not None:
        try:
            index = _load(local, _read_index, "local")
        except (OSError, ValueError):
            index = None
        if index is not None:
            return index
    return _load_public_index()


def _load_public_index() -> dict[str, Any] | None:
    return _load(catalog_dir() / BROWSER_INDEX_FILE, _read_index, "public")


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
    """{"generated_at","age_days","items","file"} for tool results; age_days is None when the date is unreadable.

    "older_than_public": true is added when the local index predates the public one it hides: the user
    should run scripts/build_browser_index.py again."""
    if index is None:
        return None
    generated = index.get("generated_at")
    info = {"generated_at": generated, "age_days": age_days(generated), "items": len(index.get("items") or []),
            "file": index.get("file", "public")}
    if info["file"] == "local" and _older_than_public(generated):
        info["older_than_public"] = True
    return info


def _older_than_public(generated_at: Any) -> bool:
    try:
        public = _load_public_index()
    except (OSError, ValueError):
        return False
    ours, theirs = _timestamp(generated_at), _timestamp((public or {}).get("generated_at"))
    return ours is not None and theirs is not None and ours < theirs


def age_days(generated_at: Any, now: datetime | None = None) -> float | None:
    then = _timestamp(generated_at)
    if then is None:
        return None
    return round(((now or datetime.now(timezone.utc)) - then).total_seconds() / 86400.0, 1)


def _timestamp(generated_at: Any) -> datetime | None:
    try:
        if isinstance(generated_at, (int, float)):
            return datetime.fromtimestamp(float(generated_at), timezone.utc)
        text = str(generated_at).strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        then = datetime.fromisoformat(text)
        return then if then.tzinfo is not None else then.astimezone()  # naive timestamps are local time
    except (TypeError, ValueError, OverflowError, OSError):
        return None
