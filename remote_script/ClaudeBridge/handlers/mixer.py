"""tracks.routing / tracks.set_routing / tracks.meters / session.mixer (docs/design/phase-3.md 5).

Routing objects are read through display_name / identifier and every member is read with safe():
the master track has no input routing and return/master tracks have no monitoring state.
"""

from . import common
from .common import invalid, opt, require, safe

MONITOR_VALUES = {"in": 0, "auto": 1, "off": 2}
MAX_TRACKS = 64


def routing(song, track):
    out = {}
    for side in ("input", "output"):
        current = safe(track, side + "_routing_type")
        types = safe(track, "available_%s_routing_types" % side)
        if current is None and not types:
            continue
        out[side] = {
            "type": common.routing_json(current),
            "channel": common.routing_json(safe(track, side + "_routing_channel")),
            "types": [common.routing_name(t) for t in (types or [])],
            "channels": [common.routing_name(c) for c in (safe(track, "available_%s_routing_channels" % side) or [])],
        }
    out["monitor"] = common.monitor_name(track)
    out["monitors"] = list(common.MONITOR_NAMES)
    return out


def match_by_name(options, name, label):
    """Case-insensitive exact name, else a unique substring; INVALID_PARAMS lists the names."""
    names = [common.routing_name(o) for o in options]
    lower = name.lower()
    for option, option_name in zip(options, names):
        if option_name == name:
            return option
    for option, option_name in zip(options, names):
        if option_name is not None and option_name.lower() == lower:
            return option
    hits = [i for i, n in enumerate(names) if n is not None and lower in n.lower()]
    if len(hits) == 1:
        return options[hits[0]]
    if hits:
        raise invalid("ambiguous %s '%s': %s" % (label, name, ", ".join(names[i] for i in hits)))
    raise invalid("no %s '%s'; available: %s" % (label, name, ", ".join(str(n) for n in names) or "none"))


def get_routing(song, params):
    return routing(song, common.resolve_track(song, require(params, "track", "ref")))


def set_routing(song, params):
    track = common.resolve_track(song, require(params, "track", "ref"))
    monitor = opt(params, "monitor", "str")
    if monitor is not None:
        if monitor not in MONITOR_VALUES:
            raise invalid("monitor must be one of in, auto, off")
        if safe(track, "current_monitoring_state") is None:
            raise invalid("this track has no monitoring state")
    # Resolve the types before writing anything; channels depend on the type, so they come after.
    types = {}
    for side in ("input", "output"):
        name = opt(params, side + "_type", "str")
        if name is not None:
            available = list(safe(track, "available_%s_routing_types" % side) or [])
            types[side] = match_by_name(available, name, side + " type")
    for side in ("input", "output"):
        if side in types:
            setattr(track, side + "_routing_type", types[side])
        name = opt(params, side + "_channel", "str")
        if name is not None:
            available = list(safe(track, "available_%s_routing_channels" % side) or [])
            setattr(track, side + "_routing_channel", match_by_name(available, name, side + " channel"))
    if monitor is not None:
        track.current_monitoring_state = MONITOR_VALUES[monitor]
    return routing(song, track)


def _meter(track):
    if not safe(track, "has_audio_output", True):
        return {"l": 0.0, "r": 0.0, "level": 0.0}
    out = {}
    for key, attr in (("l", "output_meter_left"), ("r", "output_meter_right"), ("level", "output_meter_level")):
        value = safe(track, attr, 0.0)
        out[key] = round(float(value), 4) if isinstance(value, (int, float)) else 0.0
    return out


def meters(song, params):
    refs = opt(params, "tracks", "list")
    if refs is None:
        tracks = list(song.tracks)
    else:
        tracks = [common.resolve_track(song, common._check("tracks[%d]" % i, r, "ref")) for i, r in enumerate(refs)]
    out = {"tracks": [dict({"i": common.index_in(song.tracks, t), "name": t.name}, **_meter(t)) for t in tracks]}
    if opt(params, "returns", "bool", True):
        out["returns"] = [dict({"i": i, "name": t.name}, **_meter(t)) for i, t in enumerate(song.return_tracks)]
    if opt(params, "master", "bool", True):
        out["master"] = _meter(song.master_track)
    return out


def _strip(track, index=None, kind=None, sends=True, out_routing=True, flags=True):
    mixer = track.mixer_device
    volume, panning = mixer.volume, mixer.panning
    entry = {}
    if index is not None:
        entry.update({"i": index, "name": track.name})
    if kind is not None:
        entry["kind"] = kind
    entry.update({"vol": volume.str_for_value(volume.value), "vol_raw": round(float(volume.value), 4),
                  "pan": panning.str_for_value(panning.value)})
    if sends:
        entry["sends"] = [s.str_for_value(s.value) for s in (safe(mixer, "sends") or [])]
    if flags:
        for flag in ("mute", "solo"):
            if safe(track, flag):
                entry[flag] = True
    if out_routing:
        entry["out"] = common.routing_name(safe(track, "output_routing_type"))
    entry["devices"] = [[d.name, common.device_on(d)] for d in track.devices]
    return entry


def mixer_snapshot(song, params):
    tracks = list(song.tracks)
    out = {
        "return_names": [t.name for t in song.return_tracks],
        "tracks": [_strip(t, i, common.track_kind(t)) for i, t in enumerate(tracks[:MAX_TRACKS])],
        "returns": [_strip(t, i) for i, t in enumerate(song.return_tracks)],
        "master": _strip(song.master_track, sends=False, out_routing=False, flags=False),
    }
    if len(tracks) > MAX_TRACKS:
        out["truncated"] = len(tracks)
    return out


def register(dispatcher, surface, logger):
    def bind(fn):
        return lambda p: fn(surface.song(), p)

    dispatcher.register("tracks.routing", bind(get_routing), undo_step=False)
    dispatcher.register("tracks.set_routing", bind(set_routing))
    dispatcher.register("tracks.meters", bind(meters), undo_step=False)
    dispatcher.register("session.mixer", bind(mixer_snapshot), undo_step=False)
