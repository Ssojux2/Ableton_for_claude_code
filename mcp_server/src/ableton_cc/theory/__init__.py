"""Pure-Python music theory for Ableton_CC (standard library only; no mcp, no pydantic).

Notes are plain dicts {"pitch": int, "start": float, "duration": float, "velocity": int}, time in beats,
MIDI 60 = C3 (Live convention). Functions never mutate their inputs and are deterministic for a seed.
"""

from .chords import QUALITIES, QUALITY_ALIASES, Chord, chord_from_roman, parse_chord, parse_chord_or_roman
from .generators import BASS_PRESETS, bass_notes, chord_notes, drum_notes, melody_notes
from .pitch import NOTE_NAMES, parse_pitch, pitch_class, pitch_name
from .rhythm import GM_DRUMS, apply_swing, grid_hits, parse_grid, resolve_drum
from .scales import SCALE_ALIASES, SCALES, Key, key_from_intervals, parse_key
from .transform import fit_to_scale, humanize, parse_grid_value, quantize, scale_velocity, swing, transpose
from .voicing import voice, voice_progression

__all__ = [
    "NOTE_NAMES", "parse_pitch", "pitch_name", "pitch_class",
    "SCALES", "SCALE_ALIASES", "Key", "parse_key", "key_from_intervals",
    "QUALITIES", "QUALITY_ALIASES", "Chord", "parse_chord", "chord_from_roman", "parse_chord_or_roman",
    "voice", "voice_progression",
    "parse_grid", "grid_hits", "GM_DRUMS", "resolve_drum", "apply_swing",
    "chord_notes", "drum_notes", "bass_notes", "melody_notes", "BASS_PRESETS",
    "transpose", "quantize", "parse_grid_value", "swing", "humanize", "scale_velocity", "fit_to_scale",
]  # fmt: skip
