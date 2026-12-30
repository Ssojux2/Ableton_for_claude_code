"""Note generators (phase-2.md 2.6). All return lists of plain note dicts."""

from __future__ import annotations

import random

from .chords import Chord
from .rhythm import apply_swing, check_steps_per_beat, grid_hits, parse_grid, resolve_drum, step_count
from .scales import Key

DEFAULT_MELODY_RHYTHM = "x.x.x.x.x.x.x.x."


def _note(pitch: int, start: float, duration: float, velocity: int) -> dict:
    return {"pitch": int(pitch), "start": float(start), "duration": float(duration), "velocity": int(velocity)}


def _clamp_velocity(v: float) -> int:
    return max(1, min(127, round(v)))


def _check_midi(pitch: int, what: str) -> int:
    if not 0 <= pitch <= 127:
        raise ValueError(f"{what} pitch {pitch} out of MIDI range 0..127")
    return pitch


def _spans(chords: list[Chord], durations: list[float]) -> list[tuple[float, float, Chord]]:
    if len(chords) != len(durations):
        raise ValueError(f"{len(chords)} chords but {len(durations)} durations")
    out = []
    t = 0.0
    for chord, dur in zip(chords, durations):
        if dur <= 0:
            raise ValueError(f"chord duration must be > 0, got {dur}")
        out.append((t, t + dur, chord))
        t += dur
    return out


def chord_notes(
    chords: list[Chord],
    durations: list[float],
    voicings: list[list[int]],
    pattern: str | None = None,
    steps_per_beat: int = 4,
    gate: float = 0.9,
    velocity: int = 90,
) -> list[dict]:
    """Without pattern: one note per voice per chord (duration * gate). With pattern: the whole voicing on each grid hit."""
    spans = _spans(chords, durations)
    if len(voicings) != len(chords):
        raise ValueError(f"{len(chords)} chords but {len(voicings)} voicings")
    check_steps_per_beat(steps_per_beat)
    tokens = parse_grid(pattern, "hit") if pattern is not None else None
    notes: list[dict] = []
    for (start, end, _), pitches in zip(spans, voicings):
        if tokens is None:
            for p in pitches:
                notes.append(_note(p, start, (end - start) * gate, _clamp_velocity(velocity)))
            continue
        for hs, hd, _, hv in grid_hits(tokens, steps_per_beat, gate, length_beats=end - start):
            vel = _clamp_velocity(hv * velocity / 100)
            for p in pitches:
                notes.append(_note(p, start + hs, hd, vel))
    notes.sort(key=lambda n: (n["start"], n["pitch"]))
    return notes


def drum_notes(
    parts: dict[str, str],
    steps_per_beat: int = 4,
    length_beats: float | None = None,
    swing: float = 0.0,
    gate: float = 0.5,
    velocity_scale: float = 1.0,
) -> list[dict]:
    """One grid per drum part. Shorter parts repeat to the longest part; length_beats repeats/cuts the whole."""
    if not parts:
        raise ValueError("no drum parts")
    check_steps_per_beat(steps_per_beat)
    parsed = {}
    for name, grid in parts.items():
        try:
            parsed[name] = (resolve_drum(name), parse_grid(grid, "hit"))
        except ValueError as e:
            raise ValueError(f"part '{name}': {e}") from None
    longest = max(len(toks) for _, toks in parsed.values())
    total = length_beats if length_beats is not None else longest / steps_per_beat
    notes: list[dict] = []
    for name, (pitch, toks) in parsed.items():
        if longest % len(toks):
            raise ValueError(
                f"part '{name}' has {len(toks)} steps, which does not divide the longest part ({longest} steps)"
            )
        seq = [(i, tok) for i, (_, tok) in enumerate(toks * (longest // len(toks)))]
        hits = apply_swing(grid_hits(seq, steps_per_beat, gate, length_beats=total), swing, steps_per_beat)
        for start, dur, _, vel in hits:
            notes.append(_note(pitch, start, dur, _clamp_velocity(vel * velocity_scale)))
    notes.sort(key=lambda n: (n["start"], n["pitch"]))
    return notes


def _steps(steps_per_beat: int, duration: float) -> int:
    check_steps_per_beat(steps_per_beat)
    n = step_count(duration, steps_per_beat)
    if n < 1:
        raise ValueError(f"duration {duration} is shorter than one step")
    return n


def _preset_root(steps_per_beat: int, duration: float) -> str:
    return "1" + "_" * (_steps(steps_per_beat, duration) - 1)


def _preset_root_fifth(steps_per_beat: int, duration: float) -> str:
    n = _steps(steps_per_beat, duration)
    return "".join(("1" if (s // steps_per_beat) % 2 == 0 else "5") if s % steps_per_beat == 0 else "_" for s in range(n))


def _eighth_unit(steps_per_beat: int) -> int:
    # steps per 8th note; with odd steps_per_beat an 8th is not on the grid, so fall back to beats
    return steps_per_beat // 2 if steps_per_beat % 2 == 0 else steps_per_beat


def _preset_octave(steps_per_beat: int, duration: float) -> str:
    n, unit = _steps(steps_per_beat, duration), _eighth_unit(steps_per_beat)
    return "".join(("1" if (s // unit) % 2 == 0 else "8") if s % unit == 0 else "." for s in range(n))


def _preset_pump(steps_per_beat: int, duration: float) -> str:
    n, unit = _steps(steps_per_beat, duration), _eighth_unit(steps_per_beat)
    return "".join("1" if s % unit == 0 else "." for s in range(n))


# name -> f(steps_per_beat, chord duration in beats) -> bass rhythm grid for one chord
BASS_PRESETS = {
    "root": _preset_root,
    "root_fifth": _preset_root_fifth,
    "octave": _preset_octave,
    "pump": _preset_pump,
}


def _bass_pitch(token: str, chord: Chord, root_pitch: int, key: Key | None) -> int:
    if token in ("1", "x"):
        return root_pitch
    if token == "8":
        return root_pitch + 12
    if token == "3":
        third = chord.third()
        if third is None:  # sus / power chord: use the suspended tone, else a major third
            third = 5 if 5 in chord.intervals else (2 if 2 in chord.intervals else 4)
        return root_pitch + third
    if token == "5":
        fifth = chord.fifth()
        return root_pitch + (7 if fifth is None else fifth)
    if token == "7":
        seventh = chord.seventh()
        return root_pitch + (10 if seventh is None else seventh)
    if token in ("2", "4", "6"):
        if key is None:
            raise ValueError(f"bass token '{token}' needs a key")
        base = key.snap(root_pitch, "down")
        tones = key.pitches(base, base + 36)
        return tones[int(token) - 1]
    raise ValueError(f"bad bass token {token!r}")


def bass_notes(
    chords: list[Chord],
    durations: list[float],
    key: Key | None = None,
    rhythm: str | None = None,
    steps_per_beat: int = 4,
    low: int = 36,
    gate: float = 0.9,
    velocity: int = 100,
    swing: float = 0.0,
) -> list[dict]:
    """Bassline: the rhythm grid (bass tokens) restarts at every chord. rhythm=None uses the 'root' preset."""
    spans = _spans(chords, durations)
    check_steps_per_beat(steps_per_beat)
    tokens = parse_grid(rhythm, "bass") if rhythm is not None else None
    notes: list[dict] = []
    for start, end, chord in spans:
        toks = tokens if tokens is not None else parse_grid(BASS_PRESETS["root"](steps_per_beat, end - start), "bass")
        root_pitch = low + (chord.root - low) % 12
        hits = apply_swing(grid_hits(toks, steps_per_beat, gate, length_beats=end - start), swing, steps_per_beat)
        for hs, hd, tok, _ in hits:
            pitch = _check_midi(_bass_pitch(tok, chord, root_pitch, key), "bass")
            notes.append(_note(pitch, start + hs, hd, _clamp_velocity(velocity)))
    notes.sort(key=lambda n: (n["start"], n["pitch"]))
    return notes


def _nearest_with_pc(pc: int, target: float, low: int, high: int) -> int | None:
    cands = [p for p in range(low, high + 1) if p % 12 == pc]
    if not cands:
        return None
    return min(cands, key=lambda p: (abs(p - target), p))


def melody_notes(
    key: Key,
    chords: list[Chord] | None = None,
    durations: list[float] | None = None,
    rhythm: str = DEFAULT_MELODY_RHYTHM,
    steps_per_beat: int = 4,
    length_beats: float = 8.0,
    low: int = 60,
    high: int = 84,
    max_leap: int = 7,
    seed: int = 0,
    start_pitch: int | None = None,
    swing: float = 0.0,
    gate: float = 0.9,
) -> list[dict]:
    """Deterministic melody: chord tones on the beat, scale tones elsewhere, weighted toward small steps."""
    rng = random.Random(seed)
    if low >= high:
        raise ValueError(f"low ({low}) must be below high ({high})")
    if chords:
        if durations is None:
            raise ValueError("melody chords need durations")
        spans = _spans(chords, durations)
    else:
        spans = []
    check_steps_per_beat(steps_per_beat)
    hits = grid_hits(parse_grid(rhythm, "hit"), steps_per_beat, gate, length_beats=length_beats)
    scale = key.pitches(low, high)
    if not scale:
        raise ValueError(f"no scale notes between {low} and {high}")

    def chord_at(t: float) -> Chord | None:
        for s, e, c in spans:
            if s - 1e-9 <= t < e - 1e-9:
                return c
        return None

    if start_pitch is not None:
        prev = int(start_pitch)
    else:
        first = (chord_at(hits[0][0]) if hits else None) or (spans[0][2] if spans else None)
        pc = first.root if first is not None else key.root
        center = (low + high) / 2
        found = _nearest_with_pc(pc, center, low, high)
        prev = found if found is not None else min(scale, key=lambda p: (abs(p - center), p))

    pitches: list[int] = []
    last_leap = 0
    for idx, (start, _, _, _) in enumerate(hits):
        chord = chord_at(start)
        on_beat = abs(start - round(start)) < 1e-9
        p: int | None = None
        if idx == len(hits) - 1:
            if chord is not None:
                p = _nearest_with_pc(chord.root, prev, low, high)
                if p is None and chord.fifth() is not None:
                    p = _nearest_with_pc((chord.root + chord.fifth()) % 12, prev, low, high)
            else:
                p = _nearest_with_pc(key.root, prev, low, high)
        if p is None:
            cands: list[int] = []
            if chord is not None and on_beat:
                pcs = set(chord.pitch_classes())
                cands = [q for q in range(low, high + 1) if q % 12 in pcs]
            if not cands:
                cands = scale
            near = [q for q in cands if abs(q - prev) <= max_leap]
            if near:
                weights = []
                for q in near:
                    w = 1.0 / (1 + abs(q - prev))
                    if q == prev:
                        w *= 0.5
                    if abs(last_leap) > 4 and q != prev and (q - prev) * last_leap < 0 and abs(q - prev) <= 2:
                        w *= 3
                    weights.append(w)
                p = rng.choices(near, weights)[0]
            else:
                p = min(cands, key=lambda q: (abs(q - prev), q))
        pitches.append(p)
        last_leap = p - prev
        prev = p

    swung = apply_swing(hits, swing, steps_per_beat)
    notes = []
    for (orig_start, _, _, _), (start, dur, _, _), p in zip(hits, swung, pitches):
        on_beat = abs(orig_start - round(orig_start)) < 1e-9
        notes.append(_note(p, start, dur, 100 if on_beat else 85))
    return notes
