"""tracks.create / get / set / delete / duplicate"""

import re

from . import common
from .common import has, in_range, invalid, opt, require

KINDS = ("midi", "audio", "return")
CROSSFADE = {"A": 0, "none": 1, "B": 2}  # [unverified] MixerDevice.crossfade_assign values


def _basic(params):
    """Validated [(attribute, value)] for name / color_index."""
    out = []
    if has(params, "name"):
        out.append(("name", require(params, "name", "str")))
    if has(params, "color_index"):
        out.append(("color_index", in_range("color_index", require(params, "color_index", "int"), 0, 69)))
    return out


def create(song, params):
    kind = require(params, "kind", "str")
    if kind not in KINDS:
        raise invalid("kind must be one of %s" % ", ".join(KINDS))
    index = opt(params, "index", "int", -1)
    basic = _basic(params)  # checked before the track exists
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
    common.apply_writes([(track, attr, value) for attr, value in basic])
    return common.track_detail(track, song)


def get(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    out = common.track_detail(track, song)
    out["routing"] = common.routing_summary(track)
    return out


def send_index(song, key, count):
    """Send key -> index: "0" (index), "A-Reverb" (return name), "A" (letter), or a unique part of a name."""
    if not isinstance(key, str) or not key.strip():
        raise invalid("send key must be a return index, name or letter")
    key = key.strip()
    names = [t.name for t in song.return_tracks]
    if re.match(r"^\d+$", key):
        index = int(key)
    else:
        lower = key.lower()
        exact = [i for i, n in enumerate(names) if n.lower() == lower]
        if exact:
            index = exact[0]
        elif len(key) == 1 and key.isalpha():
            index = ord(key.upper()) - ord("A")
        else:
            hits = [i for i, n in enumerate(names) if lower in n.lower()]
            if len(hits) > 1:
                raise invalid("ambiguous send '%s': %s" % (key, ", ".join(names[i] for i in hits)))
            if not hits:
                raise invalid("no return track '%s'; returns: %s" % (key, ", ".join(names) or "none"))
            index = hits[0]
    if index < 0 or index >= count:
        raise invalid("send '%s' out of range (%d sends)" % (key, count))
    return index


def _send_writes(song, mixer, params):
    """Validate sends / sends_db -> [(send parameter, "value", raw value)]."""
    writes = []
    sends = list(common.safe(mixer, "sends", None) or [])
    for key, as_db in (("sends", False), ("sends_db", True)):
        values = opt(params, key, "dict")
        if values is None:
            continue
        for send_key, value in values.items():
            send = sends[send_index(song, send_key, len(sends))]
            number = common._check("%s.%s" % (key, send_key), value, "float")
            if as_db:
                raw = common.db_to_raw(send, number)
            else:
                raw = in_range("%s.%s" % (key, send_key), number, send.min, send.max)
            writes.append((send, "value", raw))
    return writes


def set_track(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    where, _ = common.track_location(song, track)
    if has(params, "volume") and has(params, "volume_db"):
        raise invalid("give volume or volume_db, not both")
    mixer = track.mixer_device
    send_writes = _send_writes(song, mixer, params)
    crossfade = opt(params, "crossfade_assign", "str")
    if crossfade is not None:
        if crossfade not in CROSSFADE:
            raise invalid("crossfade_assign must be A, none or B")
        if where == "master":
            raise invalid("master track has no crossfade assign")
    writes = [(track, attr, value) for attr, value in _basic(params)]
    for flag in ("mute", "solo"):
        if has(params, flag):
            if where == "master":
                raise invalid("master track has no %s" % flag)
            writes.append((track, flag, require(params, flag, "bool")))
    if has(params, "arm"):
        if where != "tracks" or not track.can_be_armed:
            raise invalid("this track cannot be armed")
        writes.append((track, "arm", require(params, "arm", "bool")))
    if has(params, "volume"):
        writes.append((mixer.volume, "value", in_range("volume", require(params, "volume", "float"),
                                                       mixer.volume.min, mixer.volume.max)))
    if has(params, "volume_db"):
        writes.append((mixer.volume, "value",
                       common.db_to_raw(mixer.volume, require(params, "volume_db", "float"))))
    if has(params, "pan"):
        writes.append((mixer.panning, "value", in_range("pan", require(params, "pan", "float"), -1.0, 1.0)))
    if has(params, "send_index") or has(params, "send_value"):
        send_index = require(params, "send_index", "int")
        sends = mixer.sends
        if send_index < 0 or send_index >= len(sends):
            raise invalid("send_index %d out of range (%d sends)" % (send_index, len(sends)))
        send = sends[send_index]
        writes.append((send, "value", in_range("send_value", require(params, "send_value", "float"),
                                               send.min, send.max)))
    writes += send_writes
    if crossfade is not None:
        writes.append((mixer, "crossfade_assign", CROSSFADE[crossfade]))
    common.apply_writes(writes)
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
    # Duplicating a group also adds its children, and the copy then follows the original's last child,
    # so it sits `added` places on (1 for a normal track). [unverified] The group case was not run in Live.
    added = len(song.tracks) - count
    if added < 1:
        raise invalid("duplicate_track did not add a track")
    return common.track_detail(song.tracks[index + added], song)


def register(dispatcher, surface, logger):
    dispatcher.register("tracks.create", lambda p: create(surface.song(), p))
    dispatcher.register("tracks.get", lambda p: get(surface.song(), p), undo_step=False)
    dispatcher.register("tracks.set", lambda p: set_track(surface.song(), p))
    dispatcher.register("tracks.delete", lambda p: delete(surface.song(), p), batchable=False)
    dispatcher.register("tracks.duplicate", lambda p: duplicate(surface.song(), p))
