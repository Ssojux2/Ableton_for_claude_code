"""session.overview / session.get / session.set / session.transport"""

from .. import lom_path
from . import common
from .common import has, in_range, invalid, opt, require

MAX_TRACKS = 64
MAX_SCENES = 64
# Live applies these setters on the next tick, so a read in the same request still shows the old
# value (verified on 12.4.6). session.set reports them under "pending".
DEFERRED = {"loop": "loop", "record_mode": "record_mode", "position": "current_song_time"}
TRANSPORT_ACTIONS = ("play", "stop", "continue", "stop_all_clips", "undo", "redo", "tap_tempo")
MAIN_VIEWS = {"Session": "session", "Arranger": "arrangement"}


def _main_view():
    try:
        return MAIN_VIEWS.get(str(common.app().view.focused_document_view))
    except Exception:
        return None


def _compact_track(track, index, max_scenes, include_clips):
    mixer = track.mixer_device
    out = {"i": index, "name": track.name, "kind": common.track_kind(track), "color": track.color_index,
           "vol": mixer.volume.str_for_value(mixer.volume.value),
           "pan": mixer.panning.str_for_value(mixer.panning.value),
           "devices": [d.name for d in track.devices]}
    for flag in ("mute", "solo"):
        if common.safe(track, flag):
            out[flag] = True
    if common.safe(track, "can_be_armed") and track.arm:
        out["arm"] = True
    if include_clips:
        clips = []
        slots = track.clip_slots
        for slot_index in range(min(len(slots), max_scenes)):
            slot = slots[slot_index]
            if slot.has_clip:
                clips.append([slot_index, slot.clip.name, round(float(slot.clip.length), 4)])
        out["clips"] = clips
    out["arr"] = len(track.arrangement_clips)
    return out


def _compact_bus(track, index=None):
    mixer = track.mixer_device
    out = {"vol": mixer.volume.str_for_value(mixer.volume.value), "devices": [d.name for d in track.devices]}
    if index is not None:
        out = dict({"i": index, "name": track.name}, **out)
    return out


def overview(song, params):
    include_clips = opt(params, "include_clips", "bool", True)
    max_scenes = in_range("max_scenes", opt(params, "max_scenes", "int", 32), 0, 256)
    view = song.view
    tracks = list(song.tracks)
    scenes = list(song.scenes)
    out = {
        "tempo": round(song.tempo, 3),
        "sig": "%d/%d" % (song.signature_numerator, song.signature_denominator),
        "playing": bool(song.is_playing),
        "time": round(song.current_song_time, 3),
        "scale": {"root": common.root_name(song.root_note), "name": song.scale_name, "on": bool(song.scale_mode)},
        "loop": [song.loop_start, song.loop_length] if song.loop else None,
        "selected": {"track": common.index_in(tracks, view.selected_track),
                     "scene": common.index_in(scenes, view.selected_scene)},
        "tracks": [_compact_track(t, i, max_scenes, include_clips) for i, t in enumerate(tracks[:MAX_TRACKS])],
        "returns": [_compact_bus(t, i) for i, t in enumerate(song.return_tracks)],
        "master": _compact_bus(song.master_track),
    }
    if common.safe(song, "back_to_arranger"):
        out["arrangement_overridden"] = True
    if len(tracks) > MAX_TRACKS:
        out["truncated"] = True
    if len(scenes) <= MAX_SCENES:
        scene_list = []
        for i, scene in enumerate(scenes):
            entry = {"i": i, "name": scene.name}
            if scene.tempo_enabled:
                entry["tempo"] = scene.tempo
            if scene.time_signature_enabled:
                entry["sig"] = "%d/%d" % (scene.time_signature_numerator, scene.time_signature_denominator)
            scene_list.append(entry)
        out["scenes"] = scene_list
    out["counts"] = {"tracks": len(tracks), "returns": len(song.return_tracks), "scenes": len(scenes),
                     "slots_scanned": min(len(scenes), max_scenes)}
    return out


def state(song):
    view = song.view
    detail = view.detail_clip
    overridden = common.safe(song, "back_to_arranger")
    return {
        "tempo": round(song.tempo, 3),
        "signature": [song.signature_numerator, song.signature_denominator],
        "is_playing": bool(song.is_playing),
        "time": round(song.current_song_time, 6),
        "loop": {"on": bool(song.loop), "start": song.loop_start, "length": song.loop_length},
        "metronome": bool(song.metronome),
        "record_mode": bool(song.record_mode),
        "session_record": bool(song.session_record),
        "arrangement_overridden": None if overridden is None else bool(overridden),
        "view": _main_view(),
        "scale": {"root": song.root_note, "root_name": common.root_name(song.root_note),
                  "name": song.scale_name, "mode": bool(song.scale_mode)},
        "can_undo": bool(song.can_undo),
        "can_redo": bool(song.can_redo),
        "selected": {
            "track": lom_path.ref(view.selected_track, song) if view.selected_track is not None else None,
            "scene": lom_path.ref(view.selected_scene, song) if view.selected_scene is not None else None,
            "clip": lom_path.ref(detail, song) if detail is not None else None,
        },
    }


def set_state(song, params):
    writes = []
    if has(params, "tempo"):
        writes.append((song, "tempo", in_range("tempo", require(params, "tempo", "float"), 20.0, 999.0)))
    if has(params, "signature_numerator"):
        writes.append((song, "signature_numerator",
                       in_range("signature_numerator", require(params, "signature_numerator", "int"), 1, 99)))
    if has(params, "signature_denominator"):
        denominator = require(params, "signature_denominator", "int")
        if denominator not in (1, 2, 4, 8, 16):
            raise invalid("signature_denominator must be 1, 2, 4, 8 or 16")
        writes.append((song, "signature_denominator", denominator))
    if has(params, "metronome"):
        writes.append((song, "metronome", require(params, "metronome", "bool")))
    if has(params, "loop_start"):
        writes.append((song, "loop_start", in_range("loop_start", require(params, "loop_start", "float"), 0.0)))
    if has(params, "loop_length"):
        length = require(params, "loop_length", "float")
        if length <= 0:
            raise invalid("loop_length must be > 0")
        writes.append((song, "loop_length", length))
    if has(params, "loop"):
        writes.append((song, "loop", require(params, "loop", "bool")))
    if has(params, "record_mode"):
        writes.append((song, "record_mode", require(params, "record_mode", "bool")))
    if has(params, "root_note"):
        writes.append((song, "root_note", in_range("root_note", require(params, "root_note", "int"), 0, 11)))
    if has(params, "scale_name"):
        writes.append((song, "scale_name", require(params, "scale_name", "str")))
    if has(params, "position"):
        writes.append((song, "current_song_time", in_range("position", require(params, "position", "float"), 0.0)))
    if has(params, "selected_track"):
        writes.append((song.view, "selected_track",
                       common.resolve_track(song, require(params, "selected_track", "ref"))))
    if has(params, "selected_scene"):
        writes.append((song.view, "selected_scene",
                       common.resolve_scene(song, require(params, "selected_scene", "ref"))))
    common.apply_writes(writes)
    out = state(song)
    pending = {key: params[key] for key in DEFERRED if has(params, key)}
    if pending:
        out["pending"] = pending
        out["note"] = "pending values apply on Live's next tick; read again with session.get to confirm"
    return out


def transport(song, params):
    action = require(params, "action", "str")
    if action not in TRANSPORT_ACTIONS:
        raise invalid("action must be one of %s" % ", ".join(TRANSPORT_ACTIONS))
    changed = True
    if action == "play":
        if has(params, "position"):
            song.current_song_time = in_range("position", require(params, "position", "float"), 0.0)
        song.start_playing()
    elif action == "stop":
        song.stop_playing()
    elif action == "continue":
        song.continue_playing()
    elif action == "stop_all_clips":
        song.stop_all_clips()
    elif action == "tap_tempo":
        song.tap_tempo()
    elif action == "undo":
        changed = bool(song.can_undo)
        if changed:
            song.undo()
    elif action == "redo":
        changed = bool(song.can_redo)
        if changed:
            song.redo()
    out = state(song)
    out["changed"] = changed
    return out


def register(dispatcher, surface, logger):
    dispatcher.register("session.overview", lambda p: overview(surface.song(), p), timeout=10.0, undo_step=False)
    dispatcher.register("session.get", lambda p: state(surface.song()), undo_step=False)
    dispatcher.register("session.set", lambda p: set_state(surface.song(), p))
    # Never bracketed: undo/redo revert the most recent closed undo step (the last write request or
    # batch, unless the user edited in Live since); play/stop close steps themselves. Not batchable.
    dispatcher.register("session.transport", lambda p: transport(surface.song(), p), batchable=False, undo_step=False)
