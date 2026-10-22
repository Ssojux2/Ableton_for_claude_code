"""Shared helpers for domain handlers: param validation, reference resolution, summaries."""

import math
import re

import Live

from .. import lom_path
from ..dispatcher import INVALID_PARAMS, RpcError

NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
MAX_ARRANGEMENT_CLIPS = 64

_KIND_CHECKS = {
    "int": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "float": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "bool": lambda v: isinstance(v, bool),
    "str": lambda v: isinstance(v, str),
    "list": lambda v: isinstance(v, list),
    "dict": lambda v: isinstance(v, dict),
    "ref": lambda v: isinstance(v, str) or (isinstance(v, int) and not isinstance(v, bool)),
}

_MISSING = object()


def invalid(message):
    return RpcError(INVALID_PARAMS, message)


def _check(key, value, kind):
    if not _KIND_CHECKS[kind](value):
        raise invalid("%s: expected %s, got %s" % (key, kind, type(value).__name__))
    return float(value) if kind == "float" else value


def require(params, key, kind):
    if key not in params or params[key] is None:
        raise invalid("%s is required" % key)
    return _check(key, params[key], kind)


def opt(params, key, kind, default=None):
    value = params.get(key, None)
    if value is None:
        return default
    return _check(key, value, kind)


def has(params, key):
    return params.get(key) is not None


def in_range(key, value, low=None, high=None):
    if (low is not None and value < low) or (high is not None and value > high):
        raise invalid("%s: %s out of range [%s, %s]" % (key, value, low, high))
    return value


def app():
    return Live.Application.get_application()


def resolve_path(song, path):
    try:
        return lom_path.resolve(song, app(), path)
    except lom_path.PathError as e:
        raise invalid(str(e))


def _resolve_typed(song, ref, type_names, label, sequence=None):
    if isinstance(ref, int) and not isinstance(ref, bool) and sequence is not None:
        items = sequence(song)
        if ref < -len(items) or ref >= len(items):
            raise invalid("%s index %d out of range (%d)" % (label, ref, len(items)))
        return items[ref % len(items)]
    if not isinstance(ref, str):
        raise invalid("%s: expected index or path" % label)
    obj = resolve_path(song, ref)
    if obj is None or lom_path.type_name(obj) not in type_names:
        raise invalid("expected %s at '%s', got %s" % (
            "/".join(type_names), ref, lom_path.type_name(obj) if obj is not None else "nothing"))
    return obj


def resolve_track(song, ref):
    return _resolve_typed(song, ref, ("Track",), "track", lambda s: s.tracks)


def resolve_scene(song, ref):
    return _resolve_typed(song, ref, ("Scene",), "scene", lambda s: s.scenes)


def resolve_clip(song, ref):
    return _resolve_typed(song, ref, ("Clip",), "clip")


def resolve_slot(song, ref):
    if isinstance(ref, str) and ref.split()[-1:] == ["clip"]:
        ref = " ".join(ref.split()[:-1])
    return _resolve_typed(song, ref, ("ClipSlot",), "slot")


def track_location(song, track):
    """('tracks' | 'return_tracks' | 'master', index)."""
    for index, t in enumerate(song.tracks):
        if lom_path.same(t, track):
            return "tracks", index
    for index, t in enumerate(song.return_tracks):
        if lom_path.same(t, track):
            return "return_tracks", index
    if lom_path.same(song.master_track, track):
        return "master", 0
    raise invalid("track not found in set")


def index_in(sequence, obj):
    for index, item in enumerate(sequence):
        if lom_path.same(item, obj):
            return index
    return None


def safe(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def param_payload(param, full=False):
    out = {"value": round(float(param.value), 6), "text": param.str_for_value(param.value)}
    if full:
        out.update({
            "name": param.name,
            "min": param.min,
            "max": param.max,
            "default_value": safe(param, "default_value"),
            "is_quantized": bool(param.is_quantized),
        })
    return out


_NUMBER_RE = re.compile(r"-?\d+(?:\.\d+)?")


def _text_to_number(text):
    if "inf" in text:
        return -math.inf if "-" in text else math.inf
    match = _NUMBER_RE.search(text)
    return float(match.group(0)) if match else None


def db_to_raw(param, db):
    """Find the raw value whose display text is closest to `db` (no official conversion exists)."""
    low, high = float(param.min), float(param.max)
    low_db = _text_to_number(param.str_for_value(low))
    high_db = _text_to_number(param.str_for_value(high))
    if low_db is not None and db <= low_db:
        return low
    if high_db is not None and db >= high_db:
        return high
    for _ in range(24):
        mid = (low + high) / 2.0
        value = _text_to_number(param.str_for_value(mid))
        if value is None:
            break
        if value < db:
            low = mid
        else:
            high = mid
    def distance(raw):
        value = _text_to_number(param.str_for_value(raw))
        return math.inf if value is None else abs(value - db)

    return min((low, high), key=distance)


MAX_NOTES = 4096


def note_spec(note, index=0):
    """Validated note dict -> Live.Clip.MidiNoteSpecification."""
    if not isinstance(note, dict):
        raise invalid("notes[%d]: expected an object" % index)
    label = "notes[%d]." % index
    pitch = in_range(label + "pitch", require(note, "pitch", "int"), 0, 127)
    start = in_range(label + "start", require(note, "start", "float"), 0.0)
    duration = require(note, "duration", "float")
    if duration <= 0:
        raise invalid(label + "duration must be > 0")
    kwargs = {
        "pitch": pitch,
        "start_time": start,
        "duration": duration,
        "velocity": in_range(label + "velocity", opt(note, "velocity", "float", 100.0), 1.0, 127.0),
        "mute": opt(note, "mute", "bool", False),
    }
    for key, low, high in (("probability", 0.0, 1.0), ("velocity_deviation", -127.0, 127.0),
                           ("release_velocity", 0.0, 127.0)):
        if has(note, key):
            kwargs[key] = in_range(label + key, opt(note, key, "float"), low, high)
    return Live.Clip.MidiNoteSpecification(**kwargs)


def note_specs(notes):
    if not isinstance(notes, list) or not notes:
        raise invalid("notes: expected a non-empty list")
    if len(notes) > MAX_NOTES:
        raise invalid("notes: at most %d per request" % MAX_NOTES)
    return tuple(note_spec(n, i) for i, n in enumerate(notes))


def int_tuple(key, values):
    if not isinstance(values, list) or not all(_KIND_CHECKS["int"](v) for v in values):
        raise invalid("%s: expected a list of integers" % key)
    return tuple(values)


def color_hex(obj):
    color = safe(obj, "color")
    return "#%06X" % color if isinstance(color, int) else None


def track_kind(track):
    if safe(track, "is_foldable"):
        return "group"
    if safe(track, "has_midi_input"):
        return "midi"
    return "audio"


def root_name(root_note):
    return NOTE_NAMES[int(root_note) % 12]


def clip_summary(clip, song):
    out = {
        "path": lom_path.path_of(clip, song),
        "name": clip.name,
        "length": round(float(clip.length), 6),
        "is_midi": bool(clip.is_midi_clip),
        "is_arrangement": bool(clip.is_arrangement_clip),
        "looping": bool(clip.looping),
        "loop": [round(float(clip.loop_start), 6), round(float(clip.loop_end), 6)],
        "markers": [round(float(clip.start_marker), 6), round(float(clip.end_marker), 6)],
        "muted": bool(clip.muted),
        "color_index": clip.color_index,
        "is_playing": bool(clip.is_playing),
        "is_triggered": bool(clip.is_triggered),
        "signature": "%d/%d" % (clip.signature_numerator, clip.signature_denominator),
    }
    if clip.is_arrangement_clip:
        out["start_time"] = round(float(clip.start_time), 6)
    return out


def scene_summary(scene, song):
    index = index_in(song.scenes, scene)
    out = {
        "path": lom_path.path_of(scene, song),
        "index": index,
        "name": scene.name,
        "color_index": scene.color_index,
        "is_empty": bool(scene.is_empty),
    }
    if safe(scene, "tempo_enabled"):
        out["tempo"] = scene.tempo
    if safe(scene, "time_signature_enabled"):
        out["signature"] = "%d/%d" % (scene.time_signature_numerator, scene.time_signature_denominator)
    clips = []
    if index is not None:
        for track_index, track in enumerate(song.tracks):
            slots = track.clip_slots
            if index < len(slots) and slots[index].has_clip:
                clip = slots[index].clip
                clips.append([track_index, clip.name, round(float(clip.length), 6)])
    out["clips"] = clips
    return out


def track_detail(track, song):
    where, index = track_location(song, track)
    mixer = track.mixer_device
    out = {
        "path": lom_path.path_of(track, song),
        "name": track.name,
        "kind": "master" if where == "master" else ("return" if where == "return_tracks" else track_kind(track)),
        "index": index,
        "color_index": safe(track, "color_index"),
        "color": color_hex(track),
        "volume": param_payload(mixer.volume),
        "pan": param_payload(mixer.panning),
        "devices": [{"path": lom_path.path_of(d, song), "name": d.name, "class_name": d.class_name,
                     "is_active": bool(d.is_active)} for d in track.devices],
        "has_midi_input": bool(safe(track, "has_midi_input", False)),
        "has_audio_input": bool(safe(track, "has_audio_input", False)),
    }
    returns = song.return_tracks
    sends = []
    for send_index, send in enumerate(safe(mixer, "sends", None) or []):
        sends.append({"i": send_index, "name": returns[send_index].name if send_index < len(returns) else None,
                      "value": round(float(send.value), 6), "text": send.str_for_value(send.value)})
    out["sends"] = sends
    if where != "master":
        out["mute"] = bool(safe(track, "mute", False))
        out["solo"] = bool(safe(track, "solo", False))
        out["is_foldable"] = bool(safe(track, "is_foldable", False))
        group = safe(track, "group_track")
        out["group"] = lom_path.ref(group, song) if group is not None else None
    if where == "tracks":
        out["can_be_armed"] = bool(safe(track, "can_be_armed", False))
        if out["can_be_armed"]:
            out["arm"] = bool(track.arm)
        out["clips"] = [
            {"slot": slot_index, "path": lom_path.path_of(slot.clip, song), "name": slot.clip.name,
             "length": round(float(slot.clip.length), 6), "is_playing": bool(slot.clip.is_playing)}
            for slot_index, slot in enumerate(track.clip_slots) if slot.has_clip
        ]
        arrangement = list(track.arrangement_clips)
        out["arrangement_clips"] = [clip_summary(c, song) for c in arrangement[:MAX_ARRANGEMENT_CLIPS]]
        if len(arrangement) > MAX_ARRANGEMENT_CLIPS:
            out["arrangement_truncated"] = len(arrangement)
        out["playing_slot_index"] = track.playing_slot_index
        out["fired_slot_index"] = track.fired_slot_index
    return out
