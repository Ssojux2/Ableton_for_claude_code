"""Live values -> JSON-safe values. LOM objects become refs ({"path", "type", "name"})."""

from . import lom_path

MAX_ITEMS = 512
MAX_DEPTH = 4

NOTE_DEFAULTS = {"mute": False, "probability": 1.0, "velocity_deviation": 0.0, "release_velocity": 64.0}


def is_enum(value):
    return isinstance(value, int) and type(value) not in (int, bool) and hasattr(value, "name")


def is_lom_object(value):
    # Live's classes report modules like "Track" (not "Live.Track"), so detect them by the
    # canonical_parent attribute every LOM object has.
    return hasattr(value, "canonical_parent") and not lom_path.is_sequence(value)


def is_note(value):
    return hasattr(value, "note_id") and hasattr(value, "pitch")


def note_to_dict(note, omit_defaults=True):
    out = {
        "id": int(note.note_id),
        "pitch": int(note.pitch),
        "start": round(float(note.start_time), 6),
        "duration": round(float(note.duration), 6),
        "velocity": round(float(note.velocity), 3),
    }
    for key, default in NOTE_DEFAULTS.items():
        value = getattr(note, key, default)
        value = bool(value) if key == "mute" else round(float(value), 4)
        if not omit_defaults or value != default:
            out[key] = value
    return out


def to_json(value, song, depth=0):
    if value is None or isinstance(value, (bool, str)):
        return value
    if is_enum(value):
        return str(value.name)
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return round(value, 6)
    if depth > MAX_DEPTH:
        return str(value)
    if is_note(value):
        return note_to_dict(value)
    if lom_path.is_sequence(value):
        total = len(value)
        items = [to_json(value[i], song, depth + 1) for i in range(min(total, MAX_ITEMS))]
        if total > MAX_ITEMS:
            return {"items": items, "truncated": True, "total": total}
        return items
    if isinstance(value, dict):
        return {str(k): to_json(v, song, depth + 1) for k, v in value.items()}
    if is_lom_object(value):
        return lom_path.ref(value, song)
    return str(value)
