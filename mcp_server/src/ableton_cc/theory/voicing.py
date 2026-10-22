"""Chord voicing and voice leading (phase-2.md 2.4)."""

from __future__ import annotations

from dataclasses import replace

from .chords import Chord

STYLES = ("close", "drop2", "open", "shell", "spread")
_SHIFTS = (-24, -12, 0, 12, 24)


def _fit_register(pitches: list[int], low: int, high: int) -> list[int]:
    # smallest |k| that puts every note in [low, high] (ties: negative first)
    for k in sorted(_SHIFTS, key=lambda s: (abs(s), s)):
        if all(low <= p + k <= high for p in pitches):
            return [p + k for p in pitches]
    # else: among shifts with min >= low, the one with the smallest max
    ok = [k for k in _SHIFTS if min(pitches) + k >= low]
    if ok:
        k = min(ok, key=lambda s: max(pitches) + s)
        return [p + k for p in pitches]
    return list(pitches)


def _voice_no_bass(chord: Chord, style: str, inversion: int, low: int, high: int) -> list[int]:
    intervals = chord.intervals
    n = len(intervals)
    root_pitch = low + (chord.root - low) % 12
    if style == "spread":
        # root alone at the bottom, the rest as a close voicing starting >= root + 7 (inversion ignored)
        upper = [root_pitch + i for i in intervals[1:]]
        while upper and min(upper) < root_pitch + 7:
            upper = [p + 12 for p in upper]
        notes = [root_pitch] + upper
    else:
        # (interval, pitch) pairs so shell can pick by chord function after inversion
        pairs = [(i, root_pitch + i) for i in intervals]
        k = inversion % n
        pairs = sorted([(i, p + 12) for i, p in pairs[:k]] + pairs[k:], key=lambda ip: ip[1])
        if style == "close":
            notes = [p for _, p in pairs]
        elif style == "drop2":
            notes = [p for _, p in pairs]
            if len(notes) >= 2:
                notes[-2] -= 12
        elif style == "open":
            notes = [p for _, p in pairs]
            if len(notes) == 3:
                notes[1] += 12
            elif len(notes) >= 4:
                notes[-2] -= 12
                notes[-4] -= 12
        elif style == "shell":
            third = chord.third()
            if third is None:
                third = 5 if 5 in intervals else (2 if 2 in intervals else None)
            top = chord.seventh()
            if top is None:
                top = chord.fifth()
            keep = {0, third, top} - {None}
            notes = [p for i, p in pairs if i in keep]
        else:
            raise ValueError(f"unknown voicing style {style!r}; use {', '.join(STYLES)}")
    return _fit_register(sorted(notes), low, high)


def voice(chord: Chord, style: str = "close", inversion: int = 0, low: int = 55, high: int = 79) -> list[int]:
    """Voice one chord into MIDI pitches (ascending)."""
    if style not in STYLES:
        raise ValueError(f"unknown voicing style {style!r}; use {', '.join(STYLES)}")
    if low >= high:
        raise ValueError(f"low ({low}) must be below high ({high})")
    if chord.bass is not None and style != "shell":
        bass_pitch = low + (chord.bass - low) % 12
        rest = _voice_no_bass(replace(chord, bass=None), style, inversion, bass_pitch + 1, high)
        out = [bass_pitch] + rest
    else:
        out = _voice_no_bass(chord, style, inversion, low, high)
    if any(not 0 <= p <= 127 for p in out):
        raise ValueError(f"voicing of {chord.symbol!r} leaves MIDI range 0..127: {out}")
    return out


def _cost(prev: list[int], cand: list[int]) -> int:
    if len(prev) == len(cand):
        return sum(abs(a - b) for a, b in zip(sorted(prev), sorted(cand)))
    return sum(min(abs(c - p) for p in prev) for c in cand)


def voice_progression(
    chords: list[Chord],
    style: str = "close",
    inversion: int = 0,
    low: int = 55,
    high: int = 79,
    voice_leading: bool = True,
) -> list[list[int]]:
    """Voice a progression; with voice_leading each chord picks the inversion/octave closest to the last."""
    out: list[list[int]] = []
    for idx, chord in enumerate(chords):
        if idx == 0 or not voice_leading:
            out.append(voice(chord, style, inversion, low, high))
            continue
        prev = out[-1]
        best: list[int] | None = None
        best_cost = None
        for inv in range(len(chord.intervals)):
            cand = voice(chord, style, inv, low, high)
            while True:
                cost = _cost(prev, cand)
                if best_cost is None or cost < best_cost:
                    best, best_cost = cand, cost
                up = [p + 12 for p in cand]
                if max(up) > high:
                    break
                cand = up
        out.append(best)  # type: ignore[arg-type]
    return out
