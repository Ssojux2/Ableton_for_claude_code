"""notes.get / add / modify / remove (MIDI clips only)."""

from .. import lom_path
from ..serialize import note_to_dict
from . import common
from .common import has, in_range, invalid, opt, require

MODIFIABLE = {"pitch": "int", "start": "float", "duration": "float", "velocity": "float", "mute": "bool",
              "probability": "float", "velocity_deviation": "float", "release_velocity": "float"}
NOTE_ATTR = {"start": "start_time"}


def _midi_clip(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    if not clip.is_midi_clip:
        raise invalid("not a MIDI clip")
    return clip


def _pitch_range(params):
    low = in_range("pitch_from", opt(params, "pitch_from", "int", 0), 0, 127)
    high = in_range("pitch_to", opt(params, "pitch_to", "int", 127), 0, 127)
    if high < low:
        raise invalid("pitch_to must be >= pitch_from")
    return low, high - low + 1


def _time_range(params, required):
    start, end = opt(params, "start", "float"), opt(params, "end", "float")
    if start is None and end is None and not required:
        return None
    if start is None or end is None:
        raise invalid("give both start and end")
    if end <= start:
        raise invalid("end must be greater than start")
    return start, end - start


def get(song, params):
    clip = _midi_clip(song, params)
    limit = in_range("limit", opt(params, "limit", "int", 2000), 1, common.MAX_NOTES)
    window = _time_range(params, required=False)
    pitch_from, pitch_span = _pitch_range(params)
    if window is None:
        notes = [n for n in clip.get_all_notes_extended() if pitch_from <= n.pitch < pitch_from + pitch_span]
    else:
        notes = list(clip.get_notes_extended(pitch_from, pitch_span, window[0], window[1]))
    notes.sort(key=lambda n: (n.start_time, n.pitch))
    return {"clip": lom_path.path_of(clip, song), "count": len(notes),
            "notes": [note_to_dict(n) for n in notes[:limit]], "truncated": len(notes) > limit}


def add(song, params):
    clip = _midi_clip(song, params)
    notes = require(params, "notes", "list")
    specs = common.note_specs(notes)
    replace = opt(params, "replace", "str", "none")
    removed = 0
    if replace == "all":
        ids = tuple(n.note_id for n in clip.get_all_notes_extended())
        if ids:
            clip.remove_notes_by_id(ids)
        removed = len(ids)
    elif replace == "range":
        before = len(clip.get_all_notes_extended())
        start = min(s.start_time for s in specs)
        end = max(s.start_time + s.duration for s in specs)
        low = min(s.pitch for s in specs)
        high = max(s.pitch for s in specs)
        clip.remove_notes_extended(low, high - low + 1, start, end - start)
        removed = before - len(clip.get_all_notes_extended())
    elif replace != "none":
        raise invalid("replace must be none, all or range")
    ids = clip.add_new_notes(specs)
    return {"added": len(specs), "ids": [int(i) for i in ids], "removed": removed,
            "note_count": len(clip.get_all_notes_extended())}


def modify(song, params):
    clip = _midi_clip(song, params)
    changes = require(params, "notes", "list")
    if not changes:
        raise invalid("notes: expected a non-empty list")
    by_id = {}
    for index, change in enumerate(changes):
        if not isinstance(change, dict):
            raise invalid("notes[%d]: expected an object" % index)
        note_id = require(change, "id", "int")
        fields = {}
        for key, value in change.items():
            if key == "id" or value is None:
                continue
            if key not in MODIFIABLE:
                raise invalid("notes[%d].%s cannot be modified" % (index, key))
            fields[key] = common.require(change, key, MODIFIABLE[key])
        if "pitch" in fields:
            in_range("notes[%d].pitch" % index, fields["pitch"], 0, 127)
        if "duration" in fields and fields["duration"] <= 0:
            raise invalid("notes[%d].duration must be > 0" % index)
        by_id[note_id] = fields
    notes = clip.get_notes_by_id(tuple(by_id))
    found = {n.note_id for n in notes}
    missing = [i for i in by_id if i not in found]
    if missing:
        raise invalid("note ids not in clip: %s" % missing)
    for note in notes:
        for key, value in by_id[note.note_id].items():
            setattr(note, NOTE_ATTR.get(key, key), value)
    clip.apply_note_modifications(notes)
    updated = sorted(clip.get_notes_by_id(tuple(by_id)), key=lambda n: (n.start_time, n.pitch))
    return {"modified": len(by_id), "notes": [note_to_dict(n) for n in updated]}


def remove(song, params):
    clip = _midi_clip(song, params)
    before = len(clip.get_all_notes_extended())
    if has(params, "ids"):
        clip.remove_notes_by_id(common.int_tuple("ids", params["ids"]))
    else:
        start, length = _time_range(params, required=True)
        pitch_from, pitch_span = _pitch_range(params)
        clip.remove_notes_extended(pitch_from, pitch_span, start, length)
    after = len(clip.get_all_notes_extended())
    return {"removed": before - after, "note_count": after}


def register(dispatcher, surface, logger):
    dispatcher.register("notes.get", lambda p: get(surface.song(), p), timeout=15.0, undo_step=False)
    dispatcher.register("notes.add", lambda p: add(surface.song(), p), timeout=15.0)
    dispatcher.register("notes.modify", lambda p: modify(surface.song(), p), timeout=15.0)
    dispatcher.register("notes.remove", lambda p: remove(surface.song(), p), timeout=15.0, batchable=False)
