"""Max-LOM-style paths ("live_set tracks 0 devices 1 parameters 3") <-> Live objects."""

import re

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
INDEX_RE = re.compile(r"^-?\d+$")
MAX_TOKENS = 16
MAX_DEPTH = 12
ROOTS = ("live_set", "live_app")
# live_app control_surfaces holds the Python control surface objects, this bridge included.
DENIED_NAMES = ("control_surfaces",)

# Parent kind -> attributes that may hold the child, in lookup order.
CONTAINERS = {
    "Song": ("tracks", "return_tracks", "master_track", "scenes", "view"),
    "Track": ("devices", "clip_slots", "arrangement_clips", "take_lanes", "mixer_device", "view"),
    "ClipSlot": ("clip",),
    "Scene": ("clip_slots",),
    "Device": ("parameters", "chains", "return_chains", "drum_pads", "view"),
    "Chain": ("devices", "mixer_device"),
    "DrumPad": ("chains",),
    "MixerDevice": ("volume", "panning", "sends", "track_activator", "crossfader", "cue_volume"),
}


class PathError(ValueError):
    pass


def check_name(name):
    if not NAME_RE.match(name) or name.endswith("_listener"):
        raise PathError("invalid name %r" % name)
    if name in DENIED_NAMES:
        raise PathError("'%s' is not accessible" % name)
    return name


def is_hidden(name):
    """Members that lom.describe and default summaries never read or list."""
    return (name.startswith("_") or name.endswith("_listener") or name == "canonical_parent"
            or name in DENIED_NAMES)


def is_sequence(value):
    return (hasattr(value, "__len__") and hasattr(value, "__getitem__")
            and not isinstance(value, (str, bytes, dict)))


def is_device(obj):
    return hasattr(obj, "class_name") and hasattr(obj, "parameters")


def type_name(obj):
    return type(obj).__name__


def same(a, b):
    """Boost.Python hands out a new wrapper per access, so compare the underlying Live object."""
    if a is None or b is None:
        return False
    pa, pb = getattr(a, "_live_ptr", None), getattr(b, "_live_ptr", None)
    if pa is not None and pb is not None:
        return pa == pb
    return a == b


def parse(path):
    """'live_set tracks 0' -> [("root", "live_set"), ("attr", "tracks"), ("index", 0)]"""
    if not isinstance(path, str):
        raise PathError("path must be a string")
    tokens = path.split()
    if not tokens:
        raise PathError("empty path")
    if len(tokens) > MAX_TOKENS:
        raise PathError("path has more than %d tokens" % MAX_TOKENS)
    if tokens[0] not in ROOTS:
        raise PathError("path must start with live_set or live_app")
    segments = [("root", tokens[0])]
    for token in tokens[1:]:
        if INDEX_RE.match(token):
            if segments[-1][0] != "attr":
                raise PathError("index %s must follow a name" % token)
            segments.append(("index", int(token)))
        else:
            segments.append(("attr", check_name(token)))
    return segments


def format(segments):
    return " ".join(str(value) for _, value in segments)


def resolve(song, app, path):
    segments = parse(path)
    obj = song if segments[0][1] == "live_set" else app
    walked = [segments[0][1]]
    last = len(segments) - 1
    for position, (kind, value) in enumerate(segments[1:], start=1):
        if kind == "attr":
            if not hasattr(obj, value):
                raise PathError("no attribute '%s' on %s" % (value, type_name(obj)))
            nxt = getattr(obj, value)
            if callable(nxt) and not is_sequence(nxt) and not hasattr(nxt, "canonical_parent"):
                raise PathError("'%s' is a method on %s; use lom.call" % (value, type_name(obj)))
        else:
            if not is_sequence(obj):
                raise PathError("'%s' is not indexable" % walked[-1])
            count = len(obj)
            if value < -count or value >= count:
                raise PathError("index %d out of range (%s has %d)" % (value, walked[-1], count))
            nxt = obj[value % count]
        walked.append(str(value))
        if nxt is None and position < last:
            raise PathError("'%s' is empty at %s" % (walked[-1], " ".join(walked[:-1])))
        obj = nxt
    return obj


def container_kind(obj):
    name = type_name(obj)
    if name in CONTAINERS:
        return name
    if name in ("DrumChain", "Chain"):
        return "Chain"
    if name in ("ChainMixerDevice", "MixerDevice"):
        return "MixerDevice"
    if is_device(obj):
        return "Device"
    return name


def _locate(parent, child):
    kind = container_kind(parent)
    for attr in CONTAINERS.get(kind, ()):
        if not hasattr(parent, attr):
            continue
        value = getattr(parent, attr)
        if value is None:
            continue
        if is_sequence(value):
            for index, item in enumerate(value):
                if same(item, child):
                    return [attr, str(index)]
        elif same(value, child):
            return [attr]
    # A session clip may report its track (not its slot) as canonical_parent.
    if kind == "Track" and type_name(child) == "Clip" and hasattr(parent, "clip_slots"):
        for index, slot in enumerate(parent.clip_slots):
            if slot.has_clip and same(slot.clip, child):
                return ["clip_slots", str(index), "clip"]
    return None


def path_of(obj, song):
    """Canonical path of a Live object, found by climbing canonical_parent; None if unknown."""
    parts = []
    current = obj
    for _ in range(MAX_DEPTH):
        name = type_name(current)
        if name == "Song" or same(current, song):
            return " ".join(["live_set"] + parts)
        if name == "Application":
            return " ".join(["live_app"] + parts)
        parent = getattr(current, "canonical_parent", None)
        if parent is None:
            return None
        found = _locate(parent, current)
        if found is None:
            return None
        parts = found + parts
        current = parent
    return None


def ref(obj, song):
    out = {"path": path_of(obj, song), "type": type_name(obj)}
    name = getattr(obj, "name", None)
    if isinstance(name, str):
        out["name"] = name
    return out
