"""clips.create_session / create_arrangement / get / set / delete / fire / duplicate_to_arrangement"""

from .. import lom_path
from . import common
from .common import has, in_range, invalid, opt, require


def _positive(params, key):
    value = require(params, key, "float")
    if value <= 0:
        raise invalid("%s must be > 0" % key)
    return value


def _name(clip, params):
    if has(params, "name"):
        clip.name = require(params, "name", "str")


def create_session(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    slot_index = require(params, "slot", "int")
    length = _positive(params, "length_beats")
    if not track.has_midi_input:
        raise invalid("audio session clips need a file; not supported yet")
    slots = track.clip_slots
    if slot_index < 0 or slot_index >= len(slots):
        raise invalid("slot %d out of range (%d slots)" % (slot_index, len(slots)))
    slot = slots[slot_index]
    if slot.has_clip:
        if not opt(params, "replace", "bool", False):
            raise invalid("slot %d already has a clip; pass replace=true to overwrite" % slot_index)
        slot.delete_clip()
    slot.create_clip(length)
    clip = slot.clip
    _name(clip, params)
    return common.clip_summary(clip, song)


def create_arrangement(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    start = in_range("start_beats", require(params, "start_beats", "float"), 0.0)
    length = _positive(params, "length_beats")
    if not track.has_midi_input:
        raise invalid("arrangement MIDI clips need a MIDI track")
    clip = track.create_midi_clip(start, length)
    _name(clip, params)
    return common.clip_summary(clip, song)


def get(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    out = common.clip_summary(clip, song)
    if clip.is_midi_clip:
        out["note_count"] = len(clip.get_all_notes_extended())
    return out


def _set_pair(clip, params, start_key, end_key):
    """Write start/end in an order that never makes end <= start in between."""
    new_start = opt(params, start_key, "float")
    new_end = opt(params, end_key, "float")
    if new_start is None and new_end is None:
        return
    final_start = new_start if new_start is not None else getattr(clip, start_key)
    final_end = new_end if new_end is not None else getattr(clip, end_key)
    if final_end <= final_start:
        raise invalid("%s must be greater than %s" % (end_key, start_key))
    if new_end is not None and new_end > getattr(clip, start_key):
        setattr(clip, end_key, new_end)
        if new_start is not None:
            setattr(clip, start_key, new_start)
    else:
        if new_start is not None:
            setattr(clip, start_key, new_start)
        if new_end is not None:
            setattr(clip, end_key, new_end)


def set_clip(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    _name(clip, params)
    if has(params, "color_index"):
        clip.color_index = in_range("color_index", require(params, "color_index", "int"), 0, 69)
    if has(params, "looping"):
        clip.looping = require(params, "looping", "bool")
    _set_pair(clip, params, "loop_start", "loop_end")
    _set_pair(clip, params, "start_marker", "end_marker")
    if has(params, "muted"):
        clip.muted = require(params, "muted", "bool")
    return common.clip_summary(clip, song)


def delete(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    name = clip.name
    if clip.is_arrangement_clip:
        track = clip.canonical_parent
        if lom_path.type_name(track) != "Track":
            raise invalid("could not find the track of this arrangement clip")
        track.delete_clip(clip)
    else:
        slot = clip.canonical_parent
        if lom_path.type_name(slot) != "ClipSlot":
            slot = common.resolve_slot(song, lom_path.path_of(clip, song) or "")
        slot.delete_clip()
    return {"deleted": name}


def fire(song, params):
    slot = common.resolve_slot(song, require(params, "slot", "str"))
    action = opt(params, "action", "str", "fire")
    if action not in ("fire", "stop"):
        raise invalid("action must be fire or stop")
    if action == "fire":
        slot.fire()
    else:
        slot.stop()
    return {"slot": lom_path.path_of(slot, song), "has_clip": bool(slot.has_clip),
            "is_triggered": bool(slot.is_triggered), "is_playing": bool(slot.is_playing),
            "song_playing": bool(song.is_playing)}


def duplicate_to_arrangement(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    start = in_range("start_beats", require(params, "start_beats", "float"), 0.0)
    if clip.is_arrangement_clip:
        raise invalid("clip is already in the arrangement")
    path = lom_path.path_of(clip, song)
    if not path or path.split()[1:2] != ["tracks"]:
        raise invalid("could not find the track of this clip")
    track = common.resolve_track(song, " ".join(path.split()[:3]))
    result = track.duplicate_clip_to_arrangement(clip, start)
    if result is not None and lom_path.type_name(result) == "Clip":
        return common.clip_summary(result, song)
    for candidate in track.arrangement_clips:
        if abs(candidate.start_time - start) < 1e-6:
            return common.clip_summary(candidate, song)
    raise invalid("duplicated clip not found at %s" % start)


def register(dispatcher, surface, logger):
    dispatcher.register("clips.create_session", lambda p: create_session(surface.song(), p))
    dispatcher.register("clips.create_arrangement", lambda p: create_arrangement(surface.song(), p))
    dispatcher.register("clips.get", lambda p: get(surface.song(), p), undo_step=False)
    dispatcher.register("clips.set", lambda p: set_clip(surface.song(), p))
    dispatcher.register("clips.delete", lambda p: delete(surface.song(), p), batchable=False)
    dispatcher.register("clips.fire", lambda p: fire(surface.song(), p))
    dispatcher.register("clips.duplicate_to_arrangement", lambda p: duplicate_to_arrangement(surface.song(), p))
