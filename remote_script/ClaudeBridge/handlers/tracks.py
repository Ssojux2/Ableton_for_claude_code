"""tracks.create / get / set / delete / duplicate"""

from . import common
from .common import has, in_range, invalid, opt, require

KINDS = ("midi", "audio", "return")


def _apply_basic(track, params):
    if has(params, "name"):
        track.name = require(params, "name", "str")
    if has(params, "color_index"):
        track.color_index = in_range("color_index", require(params, "color_index", "int"), 0, 69)


def create(song, params):
    kind = require(params, "kind", "str")
    if kind not in KINDS:
        raise invalid("kind must be one of %s" % ", ".join(KINDS))
    index = opt(params, "index", "int", -1)
    if kind == "return":
        before = len(song.return_tracks)
        song.create_return_track()
        if len(song.return_tracks) != before + 1:
            raise invalid("create_return_track did not add a return track")
        track = song.return_tracks[len(song.return_tracks) - 1]
    else:
        count = len(song.tracks)
        if index < -1 or index > count:
            raise invalid("index %d out of range (-1..%d)" % (index, count))
        if kind == "midi":
            song.create_midi_track(index)
        else:
            song.create_audio_track(index)
        track = song.tracks[count if index == -1 else index]
    _apply_basic(track, params)
    return common.track_detail(track, song)


def get(song, params):
    return common.track_detail(common.resolve_track(song, require(params, "track", "ref")), song)


def set_track(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    where, _ = common.track_location(song, track)
    if has(params, "volume") and has(params, "volume_db"):
        raise invalid("give volume or volume_db, not both")
    _apply_basic(track, params)
    for flag in ("mute", "solo"):
        if has(params, flag):
            if where == "master":
                raise invalid("master track has no %s" % flag)
            setattr(track, flag, require(params, flag, "bool"))
    if has(params, "arm"):
        if where != "tracks" or not track.can_be_armed:
            raise invalid("this track cannot be armed")
        track.arm = require(params, "arm", "bool")
    mixer = track.mixer_device
    if has(params, "volume"):
        mixer.volume.value = in_range("volume", require(params, "volume", "float"), mixer.volume.min, mixer.volume.max)
    if has(params, "volume_db"):
        mixer.volume.value = common.db_to_raw(mixer.volume, require(params, "volume_db", "float"))
    if has(params, "pan"):
        mixer.panning.value = in_range("pan", require(params, "pan", "float"), -1.0, 1.0)
    if has(params, "send_index") or has(params, "send_value"):
        send_index = require(params, "send_index", "int")
        sends = mixer.sends
        if send_index < 0 or send_index >= len(sends):
            raise invalid("send_index %d out of range (%d sends)" % (send_index, len(sends)))
        send = sends[send_index]
        send.value = in_range("send_value", require(params, "send_value", "float"), send.min, send.max)
    return common.track_detail(track, song)


def delete(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    where, index = common.track_location(song, track)
    name = track.name
    if where == "master":
        raise invalid("the master track cannot be deleted")
    if where == "return_tracks":
        song.delete_return_track(index)
    else:
        song.delete_track(index)
    return {"deleted": name, "tracks": len(song.tracks), "return_tracks": len(song.return_tracks)}


def duplicate(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    where, index = common.track_location(song, track)
    if where != "tracks":
        raise invalid("only regular tracks can be duplicated")
    count = len(song.tracks)
    song.duplicate_track(index)
    if len(song.tracks) != count + 1:
        raise invalid("duplicate_track did not add a track")
    return common.track_detail(song.tracks[index + 1], song)


def register(dispatcher, surface, logger):
    dispatcher.register("tracks.create", lambda p: create(surface.song(), p))
    dispatcher.register("tracks.get", lambda p: get(surface.song(), p), undo_step=False)
    dispatcher.register("tracks.set", lambda p: set_track(surface.song(), p))
    dispatcher.register("tracks.delete", lambda p: delete(surface.song(), p), batchable=False)
    dispatcher.register("tracks.duplicate", lambda p: duplicate(surface.song(), p))
