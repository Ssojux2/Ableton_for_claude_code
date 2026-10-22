"""Scales and keys. SCALES keys are Live 12 scale-name strings."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .pitch import pitch_class

SCALES: dict[str, tuple[int, ...]] = {
    "Major": (0, 2, 4, 5, 7, 9, 11),
    "Minor": (0, 2, 3, 5, 7, 8, 10),
    "Dorian": (0, 2, 3, 5, 7, 9, 10),
    "Mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "Lydian": (0, 2, 4, 6, 7, 9, 11),
    "Phrygian": (0, 1, 3, 5, 7, 8, 10),
    "Locrian": (0, 1, 3, 5, 6, 8, 10),
    "Whole Tone": (0, 2, 4, 6, 8, 10),
    "Half-whole Dim.": (0, 1, 3, 4, 6, 7, 9, 10),
    "Whole-half Dim.": (0, 2, 3, 5, 6, 8, 9, 11),
    "Minor Blues": (0, 3, 5, 6, 7, 10),
    "Minor Pentatonic": (0, 3, 5, 7, 10),
    "Major Pentatonic": (0, 2, 4, 7, 9),
    "Harmonic Minor": (0, 2, 3, 5, 7, 8, 11),
    "Harmonic Major": (0, 2, 4, 5, 7, 8, 11),
    "Dorian #4": (0, 2, 3, 6, 7, 9, 10),
    "Phrygian Dominant": (0, 1, 4, 5, 7, 8, 10),
    "Melodic Minor": (0, 2, 3, 5, 7, 9, 11),
    "Lydian Augmented": (0, 2, 4, 6, 8, 9, 11),
    "Lydian Dominant": (0, 2, 4, 6, 7, 9, 10),
    "Super Locrian": (0, 1, 3, 4, 6, 8, 10),
    "Hungarian Minor": (0, 2, 3, 6, 7, 8, 11),
    "Hirajoshi": (0, 2, 3, 7, 8),
    "In-Sen": (0, 1, 5, 7, 10),
    "Iwato": (0, 1, 5, 6, 10),
    "Kumoi": (0, 2, 3, 7, 9),
}

# normalized alias -> SCALES name
SCALE_ALIASES: dict[str, str] = {
    "ionian": "Major",
    "maj": "Major",
    "aeolian": "Minor",
    "natural minor": "Minor",
    "min": "Minor",
    "m": "Minor",
    "blues": "Minor Blues",
    "pentatonic": "Major Pentatonic",
    "minor pentatonic": "Minor Pentatonic",
    "major pentatonic": "Major Pentatonic",
}


def _norm(text: str) -> str:
    return " ".join(text.lower().replace("-", " ").replace("_", " ").split())


_NORMALIZED: dict[str, str] = {_norm(name): name for name in SCALES}
_NORMALIZED.update({_norm(alias): name for alias, name in SCALE_ALIASES.items()})


@dataclass(frozen=True)
class Key:
    root: int  # pitch class 0..11
    intervals: tuple[int, ...]
    name: str  # scale name (display)

    def pitch_classes(self) -> tuple[int, ...]:
        """Pitch classes in degree order (root first)."""
        return tuple((self.root + i) % 12 for i in self.intervals)

    def contains(self, pitch: int) -> bool:
        return pitch % 12 in self.pitch_classes()

    def pitches(self, low: int, high: int) -> list[int]:
        """Scale pitches in [low, high], ascending."""
        pcs = set(self.pitch_classes())
        return [p for p in range(low, high + 1) if p % 12 in pcs]

    def degree_pitch_class(self, degree: int) -> int:
        """Pitch class of scale degree 1..n."""
        if not 1 <= degree <= len(self.intervals):
            raise ValueError(f"degree {degree} out of range 1..{len(self.intervals)}")
        return (self.root + self.intervals[degree - 1]) % 12

    def snap(self, pitch: int, direction: str = "nearest") -> int:
        """Move pitch onto the scale. 'nearest' breaks ties downward."""
        if direction not in ("nearest", "up", "down"):
            raise ValueError(f"bad snap direction {direction!r}; use nearest, up or down")
        if self.contains(pitch):
            return pitch
        down = pitch - 1
        while not self.contains(down):
            down -= 1
        up = pitch + 1
        while not self.contains(up):
            up += 1
        if direction == "down":
            return down
        if direction == "up":
            return up
        return down if pitch - down <= up - pitch else up

    @property
    def is_heptatonic(self) -> bool:
        return len(self.intervals) == 7


def _lookup_scale(words: str) -> str | None:
    if words.strip() == "M":  # "CM" means C major, not the lowercase alias "m"
        return "Major"
    norm = _norm(words)
    if not norm:
        return "Major"
    return _NORMALIZED.get(norm)


_KEY_RE = re.compile(r"^([A-Ga-g])([#b]?)(.*)$", re.DOTALL)


def parse_key(text: str) -> Key:
    """'C' -> C Major, 'Am' / 'A minor' -> A Minor, 'F# Dorian', 'Bb minor pentatonic'."""
    raw = str(text).strip()
    m = _KEY_RE.match(raw)
    if not m:
        raise ValueError(f"bad key {text!r}; expected e.g. 'A minor', 'F# Dorian', 'C'")
    letter, acc, rest = m.group(1), m.group(2), m.group(3)
    scale = _lookup_scale(rest)
    if scale is None and acc == "b":
        # "Cblues": the 'b' starts the scale words, not a flat
        alt = _lookup_scale("b" + rest)
        if alt is not None:
            acc, rest, scale = "", "b" + rest, alt
    if scale is None:
        known = ", ".join(SCALES)
        raise ValueError(f"unknown scale '{rest.strip()}'; known: {known}")
    return Key(pitch_class(letter.upper() + acc), SCALES[scale], scale)


def key_from_intervals(root: int, intervals, name: str = "Custom") -> Key:
    """Build a Key from Live's root_note / scale_intervals (name is display only)."""
    if isinstance(root, bool) or not isinstance(root, int):
        raise ValueError(f"bad root {root!r}")
    ivs = tuple(int(i) for i in intervals)
    if not ivs:
        raise ValueError("scale intervals are empty")
    if any(not 0 <= i < 12 for i in ivs) or list(ivs) != sorted(set(ivs)):
        raise ValueError(f"bad scale intervals {list(ivs)}")
    return Key(root % 12, ivs, str(name))
