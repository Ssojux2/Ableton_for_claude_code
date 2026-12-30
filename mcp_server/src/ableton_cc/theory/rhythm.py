"""Step-grid strings, drum names and swing (phase-2.md 2.5)."""

from __future__ import annotations

import math

from .pitch import parse_pitch

HIT_CHARS = frozenset("xXo123456789.-_")
BASS_CHARS = frozenset("1x3578246.-_")
_FIXED_VELOCITY = {"x": 100, "X": 120, "o": 60}


def token_velocity(token: str) -> int:
    """Grid velocity of a hit token: x=100, X=120, o=60, 1..9 = round(n*127/9)."""
    if token in _FIXED_VELOCITY:
        return _FIXED_VELOCITY[token]
    if token.isdigit() and token != "0":
        return round(int(token) * 127 / 9)
    raise ValueError(f"token {token!r} has no velocity")


def check_steps_per_beat(steps_per_beat: int) -> None:
    if isinstance(steps_per_beat, bool) or not isinstance(steps_per_beat, int) or not 1 <= steps_per_beat <= 12:
        raise ValueError(f"steps_per_beat must be an int 1..12, got {steps_per_beat!r}")


def step_count(length_beats: float, steps_per_beat: int) -> int:
    """Grid steps that start within length_beats (a partial last step counts)."""
    return math.ceil(length_beats * steps_per_beat - 1e-9)


def parse_grid(text: str, mode: str = "hit") -> list[tuple[int, str]]:
    """Grid string -> [(step index, token)] for every step. Spaces and '|' are ignored; '-' becomes '.'."""
    if mode not in ("hit", "bass"):
        raise ValueError(f"bad grid mode {mode!r}")
    allowed = HIT_CHARS if mode == "hit" else BASS_CHARS
    out: list[tuple[int, str]] = []
    for ch in str(text):
        if ch.isspace() or ch == "|":
            continue
        if ch not in allowed:
            raise ValueError(f"bad grid char '{ch}' at step {len(out)}")
        out.append((len(out), "." if ch == "-" else ch))
    if not out:
        raise ValueError("empty grid")
    return out


def grid_hits(
    tokens: list[tuple[int, str]] | str,
    steps_per_beat: int = 4,
    gate: float = 1.0,
    length_beats: float | None = None,
) -> list[tuple[float, float, str, int]]:
    """Tokens -> [(start, duration, token, velocity)] for each hit.

    duration = gate * step_len * (1 + ties). With length_beats the pattern repeats or is cut to fill it,
    and no hit lasts past length_beats (before swing).
    velocity is the hit-mode grid value (meaningful for drum/chord grids; bass callers ignore it).
    A string is parsed in hit mode.
    """
    check_steps_per_beat(steps_per_beat)
    if isinstance(tokens, str):
        tokens = parse_grid(tokens, "hit")
    seq = [tok for _, tok in tokens]
    if not seq:
        raise ValueError("empty grid")
    step_len = 1.0 / steps_per_beat
    if length_beats is None:
        total = len(seq)
    else:
        if length_beats <= 0:
            raise ValueError(f"length_beats must be > 0, got {length_beats}")
        total = step_count(length_beats, steps_per_beat)
    hits: list[list] = []  # [step, ties, token]
    current: list | None = None
    for step in range(total):
        tok = seq[step % len(seq)]
        if tok == ".":
            current = None
        elif tok == "_":
            if current is not None:
                current[1] += 1
        else:
            current = [step, 0, tok]
            hits.append(current)
    out = []
    for step, ties, tok in hits:
        start, duration = step * step_len, gate * step_len * (1 + ties)
        if length_beats is not None and start + duration > length_beats + 1e-9:
            duration = length_beats - start
        out.append((start, duration, tok, token_velocity(tok)))
    return out


def apply_swing(
    hits: list[tuple[float, float, str, int]], swing: float, steps_per_beat: int
) -> list[tuple[float, float, str, int]]:
    """Delay odd steps by swing * step_len / 3 (even steps_per_beat only; odd is a no-op)."""
    check_steps_per_beat(steps_per_beat)
    if not swing or steps_per_beat % 2:
        return list(hits)
    step_len = 1.0 / steps_per_beat
    shift = swing * step_len / 3
    out = []
    for start, dur, tok, vel in hits:
        idx = round(start / step_len)
        if abs(idx * step_len - start) < 1e-6 and idx % 2 == 1:
            start = start + shift
        out.append((start, dur, tok, vel))
    return out


GM_DRUMS: dict[str, int] = {
    "kick": 36, "bd": 36,
    "kick2": 35,
    "snare": 38, "sd": 38,
    "snare2": 40,
    "rim": 37,
    "clap": 39, "cp": 39,
    "hh": 42, "ch": 42, "hat": 42,
    "ph": 44,
    "oh": 46,
    "tom_lo": 41,
    "tom_mid": 45,
    "tom_hi": 48,
    "crash": 49,
    "crash2": 57,
    "ride": 51,
    "ride_bell": 53,
    "china": 52,
    "splash": 55,
    "cowbell": 56,
    "tamb": 54,
    "shaker": 70,
    "cabasa": 69,
    "clave": 75,
    "conga_hi": 62,
    "conga_lo": 64,
    "bongo_hi": 60,
    "bongo_lo": 61,
}  # fmt: skip


def resolve_drum(key: int | str) -> int:
    """GM drum name (case-insensitive), MIDI int / digit string, or note name ('C1' = 36)."""
    if isinstance(key, bool):
        raise ValueError(f"unknown drum {key!r}")
    if isinstance(key, int):
        return parse_pitch(key)
    text = str(key).strip()
    name = text.lower().replace(" ", "_").replace("-", "_")
    if name in GM_DRUMS:
        return GM_DRUMS[name]
    if text.isdigit():
        return parse_pitch(int(text))
    try:
        return parse_pitch(text)
    except ValueError:
        raise ValueError(f"unknown drum '{key}'; use a MIDI number, a note name, or one of: {', '.join(GM_DRUMS)}") from None
