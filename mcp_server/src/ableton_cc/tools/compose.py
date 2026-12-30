"""compose_chords / compose_drums / compose_bass / compose_melody / transform_notes.

Generation and transformation happen here (ableton_cc.theory); Live only receives ordinary
notes.add / notes.modify / clips.create_* requests, so undo and batch rules stay as in Phase 1.
"""

from __future__ import annotations

import math
from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from .. import theory
from ._common import Beats, ClipPath, GridStr, KeyStr, Pitch, TrackRef, forward, read_key, tool
from .notes import MAX_NOTES

Voicing = Literal["close", "open", "drop2", "shell", "spread"]
Replace = Literal["none", "all", "range"]
BassPattern = Literal["root", "root_fifth", "octave", "pump"]
StepsPerBeat = Annotated[int, Field(ge=1, le=12, description="grid steps per beat: 4=16ths, 2=8ths, 3=8th triplets")]
Gate = Annotated[float, Field(ge=0.05, le=1.0, description="note length as a fraction of its step(s)")]
Unit = Annotated[float, Field(ge=0.0, le=1.0)]
Velocity = Annotated[int, Field(ge=1, le=127)]
ChordList = Annotated[list[str], Field(min_length=1, max_length=64,
                                       description='symbols ("Am7", "G7/B") or roman numerals ("ii7", "V7", "bVII"; A minor: bVII = VII = G)')]

# ------------------------------------------------------------------ parameter models


class _Compose(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str | None = None
    clip: str | None = None
    track: int | str | None = None
    slot: int | None = Field(None, ge=0)
    arrangement_start: float | None = Field(None, ge=0)
    name: str | None = None
    replace: Replace = "none"
    commit: bool = False
    humanize: float = Field(0.0, ge=0.0, le=1.0)
    seed: int = 0


class _ChordsBase(_Compose):
    chords: list[str] = Field(min_length=1, max_length=64)
    beats_per_chord: float = Field(4.0, gt=0)
    durations: list[float] | None = None
    repeat: int = Field(1, ge=1, le=64)

    @model_validator(mode="after")
    def _durations_match(self):
        if self.durations is not None:
            if len(self.durations) != len(self.chords):
                raise ValueError("durations must have one entry per chord")
            if any(d <= 0 for d in self.durations):
                raise ValueError("durations must be > 0")
        return self


class ChordsParams(_ChordsBase):
    voicing: Voicing = "close"
    inversion: int = Field(0, ge=0, le=6)
    low: int = Field(55, ge=0, le=127)
    high: int = Field(79, ge=0, le=127)
    voice_leading: bool = True
    pattern: str | None = None
    steps_per_beat: int = Field(4, ge=1, le=12)
    gate: float = Field(0.9, ge=0.05, le=1.0)
    velocity: int = Field(90, ge=1, le=127)

    @model_validator(mode="after")
    def _range(self):
        if self.low >= self.high:
            raise ValueError("low must be below high")
        return self


class DrumsParams(_Compose):
    pattern: dict[str, str] = Field(min_length=1, max_length=16)
    steps_per_beat: int = Field(4, ge=1, le=12)
    length_beats: float | None = Field(None, gt=0)
    swing: float = Field(0.0, ge=0.0, le=1.0)
    gate: float = Field(0.5, ge=0.05, le=1.0)
    velocity_scale: float = Field(1.0, gt=0, le=2.0)
    drum_map: Literal["gm"] = "gm"


class BassParams(_ChordsBase):
    pattern: BassPattern = "root"
    rhythm: str | None = None
    steps_per_beat: int = Field(4, ge=1, le=12)
    low: int = Field(36, ge=0, le=115)
    gate: float = Field(0.9, ge=0.05, le=1.0)
    velocity: int = Field(100, ge=1, le=127)
    swing: float = Field(0.0, ge=0.0, le=1.0)


class MelodyParams(_Compose):
    chords: list[str] | None = Field(None, min_length=1, max_length=64)
    beats_per_chord: float = Field(4.0, gt=0)
    durations: list[float] | None = None
    length_beats: float = Field(8.0, gt=0)
    rhythm: str = "x.x.x.x.x.x.x.x."
    steps_per_beat: int = Field(4, ge=1, le=12)
    low: int = Field(60, ge=0, le=127)
    high: int = Field(84, ge=0, le=127)
    max_leap: int = Field(7, ge=1, le=24)
    start_pitch: int | None = Field(None, ge=0, le=127)
    swing: float = Field(0.0, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _check(self):
        if self.low >= self.high:
            raise ValueError("low must be below high")
        if self.durations is not None and (self.chords is None or len(self.durations) != len(self.chords)):
            raise ValueError("durations must have one entry per chord")
        return self


MODELS: dict[str, type[_Compose]] = {
    "compose_chords": ChordsParams,
    "compose_drums": DrumsParams,
    "compose_bass": BassParams,
    "compose_melody": MelodyParams,
}

# ------------------------------------------------------------------ generation (pure)


def _is_roman(text: str) -> bool:
    try:
        theory.parse_chord(text)
        return False
    except ValueError:
        return True


def needs_key(tool_name: str, p: _Compose) -> bool:
    if tool_name == "compose_melody":
        return True
    if tool_name == "compose_drums":
        return False
    if any(_is_roman(c) for c in p.chords):  # type: ignore[attr-defined]
        return True
    rhythm = getattr(p, "rhythm", None)
    return bool(rhythm) and any(ch in "246" for ch in rhythm)


def _chord_timeline(p: _ChordsBase | MelodyParams, key) -> tuple[list[Any], list[float], list[str]]:
    symbols = list(p.chords or [])
    durations = list(p.durations) if p.durations else [p.beats_per_chord] * len(symbols)
    repeat = getattr(p, "repeat", 1)
    symbols, durations = symbols * repeat, durations * repeat
    chords = [theory.parse_chord_or_roman(s, key) for s in symbols]
    return chords, durations, symbols


def _starts(durations: list[float]) -> list[float]:
    out, t = [], 0.0
    for d in durations:
        out.append(t)
        t += d
    return out


def _clean(notes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for n in notes:
        note = {"pitch": int(n["pitch"]), "start": round(float(n["start"]), 4),
                "duration": round(float(n["duration"]), 4), "velocity": int(round(n["velocity"]))}
        if note["duration"] > 0:
            out.append(note)
    out.sort(key=lambda n: (n["start"], n["pitch"]))
    return out


def generate(tool_name: str, p: _Compose, key) -> dict[str, Any]:
    """Notes + summary for one compose tool. Raises ValueError for bad musical input."""
    summary: dict[str, Any] = {}
    if tool_name == "compose_chords":
        assert isinstance(p, ChordsParams)
        chords, durations, symbols = _chord_timeline(p, key)
        voicings = theory.voice_progression(chords, p.voicing, p.inversion, p.low, p.high, p.voice_leading)
        notes = theory.chord_notes(chords, durations, voicings, p.pattern, p.steps_per_beat, p.gate, p.velocity)
        summary["chords"] = [
            {"symbol": s, "pitches": v, "names": [theory.pitch_name(x) for x in v], "start": st, "duration": d}
            for s, v, st, d in zip(symbols, voicings, _starts(durations), durations)]
        length = sum(durations)
    elif tool_name == "compose_drums":
        assert isinstance(p, DrumsParams)
        notes = theory.drum_notes(p.pattern, p.steps_per_beat, p.length_beats, p.swing, p.gate, p.velocity_scale)
        steps = max(len(theory.parse_grid(g)) for g in p.pattern.values())
        length = p.length_beats if p.length_beats is not None else steps / p.steps_per_beat
        summary["parts"] = {part: theory.resolve_drum(part) for part in p.pattern}
        summary["steps"] = steps
    elif tool_name == "compose_bass":
        assert isinstance(p, BassParams)
        chords, durations, symbols = _chord_timeline(p, key)
        rhythm = p.rhythm
        if rhythm is None and p.pattern != "root":
            rhythm = theory.BASS_PRESETS[p.pattern](p.steps_per_beat, max(durations))
        notes = theory.bass_notes(chords, durations, key, rhythm, p.steps_per_beat, p.low, p.gate, p.velocity, p.swing)
        summary["chords"] = [
            {"symbol": s, "root_pitch": p.low + (c.root - p.low) % 12, "start": st, "duration": d}
            for s, c, st, d in zip(symbols, chords, _starts(durations), durations)]
        length = sum(durations)
    elif tool_name == "compose_melody":
        assert isinstance(p, MelodyParams)
        chords, durations = None, None
        if p.chords:
            chords, durations, _ = _chord_timeline(p, key)
        notes = theory.melody_notes(key, chords, durations, p.rhythm, p.steps_per_beat, p.length_beats, p.low,
                                    p.high, p.max_leap, p.seed, p.start_pitch, p.swing)
        length = p.length_beats
    else:
        raise KeyError(tool_name)
    if p.humanize > 0:
        notes = theory.humanize(notes, 0.03 * p.humanize, 15 * p.humanize, p.seed)
    notes = _clean(notes)
    if tool_name == "compose_melody" and notes:
        summary["range"] = [min(n["pitch"] for n in notes), max(n["pitch"] for n in notes)]
    if len(notes) > MAX_NOTES:
        raise ValueError(f"{len(notes)} notes generated; at most {MAX_NOTES} per request")
    return {"notes": notes, "length_beats": float(length), "summary": summary}


# ------------------------------------------------------------------ bridge flows


def _validate(tool_name: str, params: dict[str, Any], where: str = "") -> _Compose:
    try:
        return MODELS[tool_name].model_validate(params)
    except ValidationError as e:
        raise ToolError(f"{where}{tool_name}: invalid params: {e}") from e


def _key_for(ctx: Context, tool_name: str, p: _Compose, cache: dict[str, Any] | None = None):
    if p.key is not None:
        return read_key(ctx, p.key)
    if not needs_key(tool_name, p):
        return None
    if cache is not None:
        if "key" not in cache:
            cache["key"] = read_key(ctx, None)
        return cache["key"]
    return read_key(ctx, None)


def _generate_or_error(tool_name: str, p: _Compose, key, where: str = "") -> dict[str, Any]:
    try:
        return generate(tool_name, p, key)
    except ValueError as e:
        raise ToolError(f"{where}{e}") from e


def _key_summary(key) -> dict[str, str] | None:
    return None if key is None else {"root": theory.NOTE_NAMES[key.root], "scale": key.name}


def commit(ctx: Context, p: _Compose, gen: dict[str, Any]) -> dict[str, Any]:
    if p.clip is not None:
        written = forward(ctx, "notes.add", {"clip": p.clip, "notes": gen["notes"], "replace": p.replace})
        return {"clip": p.clip, "written": written}
    if p.track is None or (p.slot is None) == (p.arrangement_start is None):
        raise ToolError("commit needs clip, or track with exactly one of slot / arrangement_start. Nothing was written.")
    length = max(1.0, float(math.ceil(gen["length_beats"])))
    if p.slot is not None:
        create = {"method": "clips.create_session",
                  "params": {"track": p.track, "slot": p.slot, "length_beats": length, "name": p.name}}
    else:
        create = {"method": "clips.create_arrangement",
                  "params": {"track": p.track, "start_beats": p.arrangement_start, "length_beats": length,
                             "name": p.name}}
    create["params"] = {k: v for k, v in create["params"].items() if v is not None}
    result = forward(ctx, "batch", {"ops": [
        create,
        {"method": "notes.add", "params": {"clip": "$0.path", "notes": gen["notes"], "replace": "none"}},
    ]})
    created, added = result["results"][0], result["results"][1]
    if not created.get("ok"):
        message = created.get("error", {}).get("message", "")
        hint = " Pass clip=<path> with replace='all' to overwrite." if "already has a clip" in message else ""
        raise ToolError(f"could not create the clip: {message}.{hint}")
    if not added.get("ok"):
        message = added.get("error", {}).get("message", "skipped")
        raise ToolError(f"clip {created['result'].get('path')} was created but adding notes failed: {message}. "
                        "One transport undo removes the clip.")
    return {"clip": created["result"].get("path"), "written": added["result"]}


def run(ctx: Context, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    params = {k: v for k, v in args.items() if k != "ctx" and v is not None}
    p = _validate(tool_name, params)
    key = _key_for(ctx, tool_name, p)
    gen = _generate_or_error(tool_name, p, key)
    out: dict[str, Any] = {"key": _key_summary(key), "length_beats": gen["length_beats"],
                           "count": len(gen["notes"]), **gen["summary"]}
    if not p.commit:
        out["notes"] = gen["notes"]
        return out
    out.update(commit(ctx, p, gen))
    return out


def check_for_batch(tool_name: str, params: dict[str, Any], index: int, key_changed_at: int | None) -> _Compose:
    """Validate a compose op inside `batch` without any bridge request."""
    p = _validate(tool_name, {k: v for k, v in params.items() if v is not None}, f"ops[{index}]: ")
    if p.clip is None or p.track is not None or p.slot is not None or p.arrangement_start is not None:
        raise ToolError(f'ops[{index}]: inside batch {tool_name} needs clip (use "$N.path" of a '
                        "create_*_clip op); nothing was run")
    if key_changed_at is not None and p.key is None and needs_key(tool_name, p):
        # Notes are generated before the batch runs, so the set would still have its old key.
        raise ToolError(f"ops[{index}] ({tool_name}): ops[{key_changed_at}] changes the set's key in this batch; "
                        "pass key=... (e.g. 'A minor') here. Nothing was run.")
    return p


def expand_for_batch(ctx: Context, tool_name: str, p: _Compose, index: int,
                     key_cache: dict[str, Any]) -> tuple[dict[str, Any], int]:
    """Replace a compose op inside `batch` by one notes.add op (same position, so $N stays valid)."""
    where = f"ops[{index}] ({tool_name}): "
    key = _key_for(ctx, tool_name, p, key_cache)
    gen = _generate_or_error(tool_name, p, key, where)
    op = {"method": "notes.add", "params": {"clip": p.clip, "notes": gen["notes"], "replace": p.replace}}
    return op, len(gen["notes"])


# ------------------------------------------------------------------ transform


TRANSFORM_FIELDS = ("pitch", "start", "duration", "velocity")


def transform(ctx: Context, args: dict[str, Any]) -> dict[str, Any]:
    a = {k: v for k, v in args.items() if k != "ctx"}
    ops = ("fit_to_scale", "transpose", "quantize", "swing", "humanize_timing", "humanize_velocity",
           "velocity_mul", "velocity_add", "velocity_gamma")
    if all(a.get(name) is None for name in ops):
        raise ToolError("give at least one transform: " + ", ".join(ops))
    try:
        grid = theory.parse_grid_value(a["quantize"]) if a.get("quantize") is not None else None
    except ValueError as e:
        raise ToolError(str(e)) from e
    key = None
    if a.get("fit_to_scale") is not None:
        key = read_key(ctx, None if a["fit_to_scale"] == "set" else a["fit_to_scale"])

    query = {"clip": a["clip"], "pitch_from": a["pitch_from"], "pitch_to": a["pitch_to"], "start": a.get("start"),
             "end": a.get("end"), "limit": MAX_NOTES}
    got = forward(ctx, "notes.get", query)
    if got.get("truncated"):
        raise ToolError(f"more than {MAX_NOTES} notes in range; narrow it with pitch_from/pitch_to/start/end")
    original = [{f: n[f] for f in ("id",) + TRANSFORM_FIELDS} for n in got.get("notes", [])]
    notes = [dict(n) for n in original]
    try:
        if key is not None:
            notes = theory.fit_to_scale(notes, key)
        if a.get("transpose"):
            notes = theory.transpose(notes, a["transpose"])
        if grid is not None:
            notes = theory.quantize(notes, grid, a["quantize_strength"], a["quantize_durations"])
        if a.get("swing") is not None:
            notes = theory.swing(notes, a["swing"], a["swing_unit"])
        if a.get("humanize_timing") is not None or a.get("humanize_velocity") is not None:
            notes = theory.humanize(notes, a.get("humanize_timing") or 0.0, a.get("humanize_velocity") or 0.0,
                                    a["seed"])
        if any(a.get(k) is not None for k in ("velocity_mul", "velocity_add", "velocity_gamma")):
            notes = theory.scale_velocity(notes, a.get("velocity_mul") or 1.0, a.get("velocity_add") or 0.0,
                                          a.get("velocity_gamma") or 1.0)
    except ValueError as e:
        raise ToolError(str(e)) from e

    changes = []
    changed_fields: set[str] = set()
    for before, after in zip(original, notes):
        diff = {}
        for f in TRANSFORM_FIELDS:
            new = after[f]
            if abs(float(new) - float(before[f])) <= 1e-6:
                continue  # untouched by the transforms: keep Live's exact value
            if f in ("pitch", "velocity"):
                new = int(round(new))
            else:
                new = round(max(0.0, float(new)), 4)
            if abs(float(new) - float(before[f])) > 1e-6:
                diff[f] = new
        if diff:
            changed_fields.update(diff)
            changes.append({"id": before["id"], **diff})
    if a["preview"]:
        by_id = {c["id"]: c for c in changes}
        return {"count": len(original), "changed": len(changes),
                "notes": [{**n, **by_id.get(n["id"], {})} for n in original]}
    if not changes:
        return {"modified": 0, "changed_fields": []}
    result = forward(ctx, "notes.modify", {"clip": a["clip"], "notes": changes})
    result["changed_fields"] = sorted(changed_fields)
    return result


# ------------------------------------------------------------------ tools


def register(mcp: MCPServer) -> None:
    @tool(mcp)
    def compose_chords(
        ctx: Context,
        chords: ChordList,
        key: KeyStr | None = None,
        beats_per_chord: Annotated[float, Field(gt=0)] = 4.0,
        durations: list[float] | None = None,
        repeat: Annotated[int, Field(ge=1, le=64)] = 1,
        voicing: Voicing = "close",
        inversion: Annotated[int, Field(ge=0, le=6)] = 0,
        low: Pitch = 55,
        high: Pitch = 79,
        voice_leading: bool = True,
        pattern: GridStr | None = None,
        steps_per_beat: StepsPerBeat = 4,
        gate: Gate = 0.9,
        velocity: Velocity = 90,
        clip: ClipPath | None = None,
        track: TrackRef | None = None,
        slot: Annotated[int | None, Field(ge=0)] = None,
        arrangement_start: Beats | None = None,
        name: str | None = None,
        replace: Replace = "none",
        commit: bool = False,
        humanize: Unit = 0.0,
        seed: int = 0,
    ) -> dict[str, Any]:
        """Generate chord notes from symbols ("Am7", "G7/B") or roman numerals ("ii7", "V7", "bVII"; need key) with voicing and voice leading. Romans: plain numerals are the key's scale degrees; b/# shift a degree one semitone unless the scale already has it lowered/raised (A minor: bVII = VII = G, bVI = VI = F, #vii° = G#).
        key "A minor" (omit = set's key); low/high MIDI (60=C3); pattern grid: x=hit X=accent o=ghost 1-9=velocity .=rest _=tie.
        commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip."""
        return run(ctx, "compose_chords", locals())

    @tool(mcp)
    def compose_drums(
        ctx: Context,
        pattern: Annotated[dict[str, str], Field(min_length=1, max_length=16)],
        steps_per_beat: StepsPerBeat = 4,
        length_beats: Annotated[float | None, Field(gt=0)] = None,
        swing: Unit = 0.0,
        gate: Gate = 0.5,
        velocity_scale: Annotated[float, Field(gt=0, le=2.0)] = 1.0,
        drum_map: Literal["gm"] = "gm",
        key: KeyStr | None = None,
        clip: ClipPath | None = None,
        track: TrackRef | None = None,
        slot: Annotated[int | None, Field(ge=0)] = None,
        arrangement_start: Beats | None = None,
        name: str | None = None,
        replace: Replace = "none",
        commit: bool = False,
        humanize: Unit = 0.0,
        seed: int = 0,
    ) -> dict[str, Any]:
        """Generate drum notes from step grids per part, e.g. {"kick":"x...x...x...x...","snare":"....x.......x...","hh":"x.x.x.x.x.x.x.x."}.
        Parts: GM names (kick snare hh oh clap rim ride crash tom_lo...) or MIDI numbers (36=C1); steps_per_beat 4=16ths; swing 0-1 on odd steps.
        commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip."""
        return run(ctx, "compose_drums", locals())

    @tool(mcp)
    def compose_bass(
        ctx: Context,
        chords: ChordList,
        key: KeyStr | None = None,
        beats_per_chord: Annotated[float, Field(gt=0)] = 4.0,
        durations: list[float] | None = None,
        repeat: Annotated[int, Field(ge=1, le=64)] = 1,
        pattern: BassPattern = "root",
        rhythm: GridStr | None = None,
        steps_per_beat: StepsPerBeat = 4,
        low: Annotated[int, Field(ge=0, le=115)] = 36,
        gate: Gate = 0.9,
        velocity: Velocity = 100,
        swing: Unit = 0.0,
        clip: ClipPath | None = None,
        track: TrackRef | None = None,
        slot: Annotated[int | None, Field(ge=0)] = None,
        arrangement_start: Beats | None = None,
        name: str | None = None,
        replace: Replace = "none",
        commit: bool = False,
        humanize: Unit = 0.0,
        seed: int = 0,
    ) -> dict[str, Any]:
        """Generate a bassline that follows chords: pattern root|root_fifth|octave|pump, or a rhythm grid of chord degrees.
        rhythm tokens: 1/x=root 3 5 7=chord tones 8=octave 2 4 6=scale steps .=rest _=tie; low=36 (C1) sets the register.
        commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip."""
        return run(ctx, "compose_bass", locals())

    @tool(mcp)
    def compose_melody(
        ctx: Context,
        key: KeyStr | None = None,
        chords: Annotated[list[str] | None, Field(min_length=1, max_length=64)] = None,
        beats_per_chord: Annotated[float, Field(gt=0)] = 4.0,
        durations: list[float] | None = None,
        length_beats: Annotated[float, Field(gt=0)] = 8.0,
        rhythm: GridStr = "x.x.x.x.x.x.x.x.",
        steps_per_beat: StepsPerBeat = 4,
        low: Pitch = 60,
        high: Pitch = 84,
        max_leap: Annotated[int, Field(ge=1, le=24)] = 7,
        start_pitch: Pitch | None = None,
        swing: Unit = 0.0,
        clip: ClipPath | None = None,
        track: TrackRef | None = None,
        slot: Annotated[int | None, Field(ge=0)] = None,
        arrangement_start: Beats | None = None,
        name: str | None = None,
        replace: Replace = "none",
        commit: bool = False,
        humanize: Unit = 0.0,
        seed: int = 0,
    ) -> dict[str, Any]:
        """Generate a deterministic scale melody (seed) that lands on chord tones on the beat; rhythm grid sets where notes fall.
        key "A minor" (omit = set's key); low/high MIDI (60=C3); max_leap in semitones; same seed = same melody.
        commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip."""
        return run(ctx, "compose_melody", locals())

    @tool(mcp)
    def transform_notes(
        ctx: Context,
        clip: ClipPath,
        pitch_from: Pitch = 0,
        pitch_to: Pitch = 127,
        start: Beats | None = None,
        end: Beats | None = None,
        fit_to_scale: KeyStr | None = None,
        transpose: Annotated[int | None, Field(ge=-127, le=127)] = None,
        quantize: float | str | None = None,
        quantize_strength: Unit = 1.0,
        quantize_durations: bool = False,
        swing: Unit | None = None,
        swing_unit: Annotated[float, Field(gt=0)] = 0.25,
        humanize_timing: Annotated[float | None, Field(ge=0, le=1)] = None,
        humanize_velocity: Annotated[float | None, Field(ge=0, le=127)] = None,
        seed: int = 0,
        velocity_mul: Annotated[float | None, Field(gt=0, le=4)] = None,
        velocity_add: Annotated[float | None, Field(ge=-127, le=127)] = None,
        velocity_gamma: Annotated[float | None, Field(gt=0, le=8)] = None,
        preview: bool = False,
    ) -> dict[str, Any]:
        """Transform a clip's notes in place: fit_to_scale, transpose, quantize, swing, humanize, velocity (applied in that order; give at least one).
        quantize 0.25 or "1/16" ("1/8T" triplet); humanize_timing in beats; fit_to_scale "A minor" or "set"; pitch/time filters narrow the selection.
        preview=true changes nothing. Otherwise reads then writes once: one undo step; cannot run inside batch."""
        return transform(ctx, locals())
