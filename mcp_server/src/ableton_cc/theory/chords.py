"""Chord symbols and roman numerals."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .pitch import NOTE_NAMES, pitch_class
from .scales import SCALES, Key

QUALITIES: dict[str, tuple[int, ...]] = {
    "": (0, 4, 7),
    "m": (0, 3, 7),
    "dim": (0, 3, 6),
    "aug": (0, 4, 8),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "5": (0, 7),
    "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
    "7": (0, 4, 7, 10),
    "maj7": (0, 4, 7, 11),
    "m7": (0, 3, 7, 10),
    "mmaj7": (0, 3, 7, 11),
    "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10),
    "7sus4": (0, 5, 7, 10),
    "aug7": (0, 4, 8, 10),
    "9": (0, 4, 7, 10, 14),
    "maj9": (0, 4, 7, 11, 14),
    "m9": (0, 3, 7, 10, 14),
    "add9": (0, 4, 7, 14),
    "madd9": (0, 3, 7, 14),
    "6/9": (0, 4, 7, 9, 14),
    "11": (0, 4, 7, 10, 14, 17),
    "m11": (0, 3, 7, 10, 14, 17),
    "13": (0, 4, 7, 10, 14, 21),
    "7b9": (0, 4, 7, 10, 13),
    "7#9": (0, 4, 7, 10, 15),
    "7#11": (0, 4, 7, 10, 18),
    "maj7#11": (0, 4, 7, 11, 18),
}

# case-sensitive (M7 = maj7, m7 = minor seventh)
QUALITY_ALIASES: dict[str, str] = {
    "M7": "maj7",
    "Δ": "maj7",
    "Δ7": "maj7",
    "-": "m",
    "min": "m",
    "°": "dim",
    "°7": "dim7",
    "ø": "m7b5",
    "ø7": "m7b5",
    "+": "aug",
    "dom7": "7",
    "M9": "maj9",
    "-7": "m7",
}


@dataclass(frozen=True)
class Chord:
    root: int  # pitch class 0..11
    intervals: tuple[int, ...]
    symbol: str
    bass: int | None = None  # slash-bass pitch class

    def pitch_classes(self) -> tuple[int, ...]:
        """Chord-tone pitch classes in interval order (slash bass not included)."""
        out: list[int] = []
        for i in self.intervals:
            pc = (self.root + i) % 12
            if pc not in out:
                out.append(pc)
        return tuple(out)

    def _first(self, *candidates: int) -> int | None:
        for c in candidates:
            if c in self.intervals:
                return c
        return None

    def third(self) -> int | None:
        """Interval (semitones above root) of the third, or None."""
        return self._first(4, 3)

    def fifth(self) -> int | None:
        return self._first(7, 6, 8)

    def seventh(self) -> int | None:
        if 6 in self.intervals and 9 in self.intervals:  # dim7; in 6 / m6 chords the 9 is a sixth
            return 9
        return self._first(10, 11)


def _resolve_quality(suffix: str) -> str | None:
    if suffix in QUALITIES:
        return suffix
    if suffix in QUALITY_ALIASES:
        return QUALITY_ALIASES[suffix]
    # prefix alias: "min7" -> "m7", "-maj7" -> "mmaj7", "+7" -> "aug7"
    for alias in sorted(QUALITY_ALIASES, key=len, reverse=True):
        if suffix.startswith(alias):
            candidate = QUALITY_ALIASES[alias] + suffix[len(alias):]
            if candidate in QUALITIES:
                return candidate
    return None


_CHORD_RE = re.compile(r"^([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?$")


def parse_chord(text: str) -> Chord:
    """'Am7' -> Chord(9, (0,3,7,10)); 'G7/B' has bass 11."""
    symbol = str(text).strip()
    m = _CHORD_RE.match(symbol)
    if not m:
        raise ValueError(f"bad chord symbol {text!r}; expected e.g. 'Am7', 'G7/B', 'F#m7b5'")
    root_s, suffix, bass_s = m.group(1), m.group(2), m.group(3)
    quality = _resolve_quality(suffix)
    if quality is None:
        raise ValueError(f"unknown chord quality '{suffix}' in '{symbol}'")
    bass = pitch_class(bass_s) if bass_s else None
    return Chord(pitch_class(root_s), QUALITIES[quality], symbol, bass)


_ROMAN_RE = re.compile(r"^(b|#)?((?i:vii|vi|iv|v|iii|ii|i))(.*)$")
_ROMAN_DEGREE = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7}
# suffix -> (quality when numeral is upper case, quality when lower case); None = not allowed
_ROMAN_CASED: dict[str, tuple[str | None, str | None]] = {
    "": ("", "m"),
    "7": ("7", "m7"),
    "maj7": ("maj7", "mmaj7"),
    "6": ("6", "m6"),
    "9": ("9", "m9"),
    "add9": ("add9", "madd9"),
    "maj9": ("maj9", None),
}
_ROMAN_FIXED: dict[str, str] = {
    "°": "dim",
    "dim": "dim",
    "°7": "dim7",
    "dim7": "dim7",
    "ø": "m7b5",
    "ø7": "m7b5",
    "m7b5": "m7b5",
    "+": "aug",
    "aug": "aug",
    "sus2": "sus2",
    "sus4": "sus4",
}


_MAJOR = SCALES["Major"]
_MINOR = SCALES["Minor"]


def _roman_interval(key: Key, degree: int, acc: str) -> int:
    """Semitones from the key root to a roman numeral's root; acc is '', 'b' or '#'."""
    d = degree - 1
    s = key.intervals[d]
    if acc == "b" and s >= _MAJOR[d]:
        return s - 1
    if acc == "#" and s <= (_MINOR if key.intervals[2] == 3 else _MAJOR)[d]:
        return s + 1
    return s


def chord_from_roman(text: str, key: Key) -> Chord:
    """'V7' in C Major -> G7. Upper/lower case numeral decides the third.

    b/# shift the key's own degree, unless the scale already has it lowered (vs major) or raised (vs natural minor in minor-third keys, else major).
    """
    raw = str(text).strip()
    m = _ROMAN_RE.match(raw)
    if not m:
        raise ValueError(f"bad roman numeral {text!r}; expected e.g. 'ii7', 'V7', 'bVII', 'vii°'")
    if not key.is_heptatonic:
        raise ValueError("roman numerals need a 7-note scale")
    acc_s, numeral, suffix = m.group(1) or "", m.group(2), m.group(3)
    upper = numeral.isupper()
    if not (upper or numeral.islower()):
        raise ValueError(f"mixed-case roman numeral in {raw!r}")
    if suffix in _ROMAN_FIXED:
        quality: str | None = _ROMAN_FIXED[suffix]
    elif suffix in _ROMAN_CASED:
        quality = _ROMAN_CASED[suffix][0 if upper else 1]
    else:
        quality = None
    if quality is None:
        raise ValueError(f"unknown roman numeral quality '{suffix}' in '{raw}'")
    degree = _ROMAN_DEGREE[numeral.lower()]
    root = (key.root + _roman_interval(key, degree, acc_s)) % 12
    return Chord(root, QUALITIES[quality], NOTE_NAMES[root] + quality)


def parse_chord_or_roman(text: str, key: Key | None) -> Chord:
    """Roman numeral if it starts with b/#/i/I/v/V and matches the numeral grammar, else a symbol."""
    raw = str(text).strip()
    if raw and raw[0] in "b#iIvV" and _ROMAN_RE.match(raw):
        if key is None:
            raise ValueError(f"roman numeral '{raw}' needs a key")
        return chord_from_roman(raw, key)
    return parse_chord(raw)
