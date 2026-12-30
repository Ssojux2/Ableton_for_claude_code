"""Note transforms (phase-2.md 2.7). Inputs are never mutated; new note lists are returned."""

from __future__ import annotations

import math
import random
import re

from .scales import Key

_GRID_RE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*([Tt]|\.)?\s*$")


def _copy(notes: list[dict]) -> list[dict]:
    return [dict(n) for n in notes]


def transpose(notes: list[dict], semitones: int) -> list[dict]:
    out = _copy(notes)
    above = sum(1 for n in out if n["pitch"] + semitones > 127)
    below = sum(1 for n in out if n["pitch"] + semitones < 0)
    if above:
        raise ValueError(f"transpose {semitones:+d} would push {above} notes above 127")
    if below:
        raise ValueError(f"transpose {semitones:+d} would push {below} notes below 0")
    for n in out:
        n["pitch"] = int(n["pitch"] + semitones)
    return out


def parse_grid_value(value: float | int | str) -> float:
    """'1/16' -> 0.25 beats, '1/8T' -> 1/3 (T = x2/3), '1/4.' -> 1.5 (dot = x1.5); numbers pass through."""
    if isinstance(value, bool):
        raise ValueError(f"bad grid value {value!r}")
    if isinstance(value, (int, float)):
        result = float(value)
    else:
        text = str(value)
        m = _GRID_RE.match(text)
        if m:
            num, den = int(m.group(1)), int(m.group(2))
            if num == 0 or den == 0:
                raise ValueError(f"bad grid value {value!r}")
            result = 4.0 * num / den
            if m.group(3) in ("T", "t"):
                result *= 2 / 3
            elif m.group(3) == ".":
                result *= 1.5
        else:
            try:
                result = float(text)
            except ValueError:
                raise ValueError(f"bad grid value {value!r}; use beats (0.25) or a note value ('1/16', '1/8T', '1/4.')") from None
    if not result > 0:
        raise ValueError(f"grid must be > 0, got {value!r}")
    return result


def quantize(notes: list[dict], grid: float | str, strength: float = 1.0, durations: bool = False) -> list[dict]:
    g = parse_grid_value(grid)
    out = _copy(notes)
    for n in out:
        start = n["start"]
        target = math.floor(start / g + 0.5) * g
        n["start"] = start + (target - start) * strength
        if durations:
            n["duration"] = max(g, math.floor(n["duration"] / g + 0.5) * g)
    return out


def swing(notes: list[dict], amount: float, unit: float = 0.25) -> list[dict]:
    """Delay notes on odd multiples of unit by amount * unit / 3."""
    if unit <= 0:
        raise ValueError(f"swing unit must be > 0, got {unit}")
    out = _copy(notes)
    for n in out:
        pos = n["start"] / unit
        k = round(pos)
        if abs(pos - k) < 1e-3 and k % 2 == 1:
            n["start"] = n["start"] + amount * unit / 3
    return out


def humanize(notes: list[dict], timing: float = 0.0, velocity: float = 0.0, seed: int = 0) -> list[dict]:
    """Per note, in order: start jitter (clamped at 0) then velocity jitter. Two draws per note.
    A field whose amount is 0 keeps its exact value."""
    rng = random.Random(seed)
    out = _copy(notes)
    for n in out:
        start_jitter, velocity_jitter = rng.uniform(-timing, timing), rng.uniform(-velocity, velocity)
        if timing:
            n["start"] = max(0.0, n["start"] + start_jitter)
        if velocity:
            n["velocity"] = max(1, min(127, round(n["velocity"] + velocity_jitter)))
    return out


def scale_velocity(
    notes: list[dict], mul: float = 1.0, add: float = 0.0, gamma: float = 1.0, low: int = 1, high: int = 127
) -> list[dict]:
    """v' = clamp(round(((v/127) ** gamma) * 127 * mul + add), low, high)."""
    if gamma <= 0:
        raise ValueError(f"gamma must be > 0, got {gamma}")
    out = _copy(notes)
    for n in out:
        v = ((n["velocity"] / 127) ** gamma) * 127 * mul + add
        n["velocity"] = max(low, min(high, round(v)))
    return out


def fit_to_scale(notes: list[dict], key: Key, direction: str = "nearest") -> list[dict]:
    """Snap pitches onto key (nearest ties go down); stays inside 0..127."""
    out = _copy(notes)
    for n in out:
        p = key.snap(n["pitch"], direction)
        if p > 127:
            p = key.snap(n["pitch"], "down")
        elif p < 0:
            p = key.snap(n["pitch"], "up")
        n["pitch"] = p
    return out
