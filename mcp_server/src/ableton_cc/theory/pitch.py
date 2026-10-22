"""Pitch names <-> MIDI numbers. Live convention: MIDI 60 = C3, C-2 = 0, G8 = 127."""

from __future__ import annotations

import re

NOTE_NAMES: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

_LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL = {"": 0, "#": 1, "b": -1}
_PITCH_RE = re.compile(r"^([A-G])(#|b)?(-?\d+)$")
_PC_RE = re.compile(r"^([A-Ga-g])(#|b)?$")


def parse_pitch(value: int | str) -> int:
    """'C3' -> 60. Ints pass through (0..127 checked)."""
    if isinstance(value, bool):
        raise ValueError(f"bad pitch {value!r}")
    if isinstance(value, int):
        if not 0 <= value <= 127:
            raise ValueError(f"pitch {value} out of range 0..127")
        return value
    text = str(value).strip()
    m = _PITCH_RE.match(text)
    if not m:
        raise ValueError(f"bad pitch name {value!r}; expected e.g. 'C3', 'F#2', 'Bb-1'")
    letter, acc, octave = m.group(1), m.group(2) or "", int(m.group(3))
    pitch = (octave + 2) * 12 + _LETTER_PC[letter] + _ACCIDENTAL[acc]
    if not 0 <= pitch <= 127:
        raise ValueError(f"pitch {value!r} = {pitch} out of range 0..127")
    return pitch


def pitch_name(pitch: int) -> str:
    """60 -> 'C3' (sharps only)."""
    if not 0 <= int(pitch) <= 127:
        raise ValueError(f"pitch {pitch} out of range 0..127")
    pitch = int(pitch)
    return f"{NOTE_NAMES[pitch % 12]}{pitch // 12 - 2}"


def pitch_class(value: int | str) -> int:
    """'Bb' -> 10, 'C#' -> 1; ints are taken mod 12."""
    if isinstance(value, bool):
        raise ValueError(f"bad pitch class {value!r}")
    if isinstance(value, int):
        return value % 12
    m = _PC_RE.match(str(value).strip())
    if not m:
        raise ValueError(f"bad note name {value!r}; expected e.g. 'C', 'F#', 'Bb'")
    return (_LETTER_PC[m.group(1).upper()] + _ACCIDENTAL[m.group(2) or ""]) % 12
