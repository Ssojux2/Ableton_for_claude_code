"""Shared helpers for domain handlers: param validation, reference resolution, summaries."""

import math
import re

import Live

from .. import lom_path
from ..dispatcher import INVALID_PARAMS, RpcError
from ..serialize import to_json

try:  # [unverified] Live's bundled Python ships difflib; resolve_param skips stage 6 without it.
    import difflib
except ImportError:  # pragma: no cover
    difflib = None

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
    if isinstance(value, float) and not math.isfinite(value):  # json.loads accepts NaN and Infinity
        raise invalid("%s: expected a finite number, got %s" % (key, value))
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


def apply_writes(writes):
    """Set [(object, attribute, value)] in order; build the whole list (validating) before calling this."""
    for obj, attr, value in writes:
        setattr(obj, attr, value)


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
    # Models sometimes send an index as a string ("4"); treat it as the index, not a path.
    if isinstance(ref, str) and sequence is not None and re.fullmatch(r"-?[0-9]+", ref.strip()):
        ref = int(ref.strip())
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


_DISPLAY_RE = re.compile(r"(-?(?:\d+(?:\.\d+)?|\.\d+))\s*([A-Za-z%]*)")
_FRACTION_RE = re.compile(r"^(-?\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)")


def display_number(text):
    """Number shown in a parameter's display text, in a unit-consistent scale.

    "1.02 kHz" -> 1020, "1.20 s" -> 1200 (ms scale, so "999 ms" < "1.00 s"), "25L" -> -25, "C" -> 0,
    "-inf dB" -> -inf, "1/4" -> 0.25 (sync rates), ".1" -> 0.1. None when the text has no number.
    """
    if not isinstance(text, str):
        return None
    stripped = text.strip()
    if stripped.upper() == "C":
        return 0.0
    if "inf" in stripped.lower():
        return -math.inf if "-" in stripped else math.inf
    fraction = _FRACTION_RE.match(stripped)
    if fraction and float(fraction.group(2)) != 0:
        return float(fraction.group(1)) / float(fraction.group(2))
    match = _DISPLAY_RE.search(stripped)
    if not match:
        return None
    number = float(match.group(1))
    unit = match.group(2).lower()
    if unit.startswith("k") or unit in ("s", "sec"):
        number *= 1000.0
    elif unit == "l":
        number = -number
    return number


def display_to_raw(param, number):
    """Raw value whose display reads closest to `number` (Live has no official conversion).

    Reads both ends to learn whether the display rises or falls with the raw value, then bisects.
    """
    low, high = float(param.min), float(param.max)
    low_shown = display_number(param.str_for_value(low))
    high_shown = display_number(param.str_for_value(high))
    if low_shown is None and high_shown is None:
        mid_shown = display_number(param.str_for_value((low + high) / 2.0))
        if mid_shown is None:
            raise invalid("parameter '%s' has no numeric display" % param.name)
    rising = not (low_shown is not None and high_shown is not None and low_shown > high_shown)
    if low_shown is not None and (number <= low_shown if rising else number >= low_shown):
        return low
    if high_shown is not None and (number >= high_shown if rising else number <= high_shown):
        return high
    a, b = low, high
    for _ in range(24):
        mid = (a + b) / 2.0
        value = display_number(param.str_for_value(mid))
        if value is None:
            break
        if (value < number) == rising:
            a = mid
        else:
            b = mid

    def shown(raw):
        return display_number(param.str_for_value(raw))

    def distance(raw):
        value = shown(raw)
        return math.inf if value is None else abs(value - number)

    best = min((a, b), key=distance)
    target = shown(best)
    if target is None or math.isinf(target):
        return best

    # Many raw values show the same rounded text; return the middle of that band so a value read
    # back as text and written again lands on the same raw value.
    def edge(inside, outside):
        if shown(outside) == target:
            return outside
        for _ in range(16):
            mid = (inside + outside) / 2.0
            if shown(mid) == target:
                inside = mid
            else:
                outside = mid
        return inside

    return (edge(best, low) + edge(best, high)) / 2.0


def db_to_raw(param, db):
    """Find the raw value whose display text is closest to `db` (no official conversion exists)."""
    return display_to_raw(param, db)


# ---- devices, chains, parameters (Phase 3) -------------------------------------------------

PLUGIN_CLASSES = ("PluginDevice", "AuPluginDevice")
PLUGIN_NOTE = "third-party plugin: only parameters listed in Configure are exposed"
# Live.Device.DeviceType values, used when `type` is a plain int instead of an enum.
DEVICE_TYPES = {0: "undefined", 1: "instrument", 2: "audio_effect", 4: "midi_effect"}
SPEC_KEYS = ("text", "db", "norm", "item", "default")


def norm_name(text):
    return re.sub(r"[^0-9a-z]", "", str(text).lower())


def resolve_device(song, ref):
    if not isinstance(ref, str):
        raise invalid("device: expected a LOM path")
    obj = resolve_path(song, ref)
    if obj is None or not lom_path.is_device(obj):
        raise invalid("expected a Device at '%s', got %s" % (
            ref, lom_path.type_name(obj) if obj is not None else "nothing"))
    return obj


def resolve_chain(song, ref):
    return _resolve_typed(song, ref, ("Chain", "DrumChain"), "chain")


def device_container(song, device):
    """(parent, "track" | "chain", index of the device in parent.devices)."""
    parent = safe(device, "canonical_parent")
    name = lom_path.type_name(parent) if parent is not None else None
    if name == "Track":
        kind = "track"
    elif name in ("Chain", "DrumChain"):
        kind = "chain"
    else:
        raise invalid("could not find the track or chain holding this device")
    index = index_in(safe(parent, "devices") or [], device)
    if index is None:
        raise invalid("device not found in its %s" % kind)
    return parent, kind, index


def is_simpler(device):
    return lom_path.type_name(device) == "SimplerDevice" or safe(device, "class_name") == "OriginalSimpler"


def is_plugin(device):
    return lom_path.type_name(device) in PLUGIN_CLASSES or safe(device, "class_name") in PLUGIN_CLASSES


def device_type(device):
    value = safe(device, "type")
    if value is None:
        return None
    if hasattr(value, "name") and not isinstance(value, bool):
        return str(value.name)
    if isinstance(value, int):
        return DEVICE_TYPES.get(int(value), int(value))
    return str(value)


def device_on(device):
    params = safe(device, "parameters") or []
    if not len(params):
        return None
    return bool(float(params[0].value) > 0)


def _param_list(device):
    return list(safe(device, "parameters") or [])


def resolve_param(device, key):
    """-> (index, DeviceParameter). key: index, or a name matched in 6 stages (see phase-3.md 2)."""
    params = _param_list(device)
    if isinstance(key, str) and re.match(r"^\d+$", key.strip()):
        key = int(key.strip())
    if isinstance(key, int) and not isinstance(key, bool):
        if key < 0 or key >= len(params):
            raise invalid("parameter index %d out of range (%d parameters)" % (key, len(params)))
        return key, params[key]
    if not isinstance(key, str) or not key.strip():
        raise invalid("parameter: expected a name or index")
    names = [str(p.name) for p in params]
    lower = key.strip().lower()
    for i, name in enumerate(names):
        if name == key:
            return i, params[i]
    for i, name in enumerate(names):
        if name.lower() == lower:
            return i, params[i]
    for i, p in enumerate(params):
        original = safe(p, "original_name")
        if isinstance(original, str) and original.lower() == lower:
            return i, p
    norm_key = norm_name(key)
    normed = [norm_name(n) for n in names]
    if norm_key:
        for i, n in enumerate(normed):
            if n == norm_key:
                return i, params[i]
        stages = [
            [i for i, n in enumerate(normed) if n.startswith(norm_key)],
            [i for i, n in enumerate(normed) if norm_key in n],
        ]
        if difflib is not None:
            close = set(difflib.get_close_matches(norm_key, normed, n=3, cutoff=0.75))
            stages.append([i for i, n in enumerate(normed) if n in close])
        for hits in stages:
            if len(hits) == 1:
                return hits[0], params[hits[0]]
            if len(hits) > 1:
                raise invalid("ambiguous parameter '%s': %s" % (key, ", ".join(names[i] for i in hits[:8])))
    raise invalid("no parameter '%s' on %s; names: %s" % (key, safe(device, "name"), ", ".join(names[:12])))


def value_items(param):
    if not safe(param, "is_quantized"):
        return []
    items = safe(param, "value_items")
    return [str(i) for i in items] if items is not None else []


def param_full(param, index=None):
    out = {
        "i": index,
        "name": param.name,
        "original_name": safe(param, "original_name"),
        "value": round(float(param.value), 6),
        "text": param.str_for_value(param.value),
        "min": float(param.min),
        "max": float(param.max),
        "default": to_json(safe(param, "default_value"), None),
        "quantized": bool(safe(param, "is_quantized", False)),
        "enabled": bool(safe(param, "is_enabled", True)),
        "state": to_json(safe(param, "state"), None),
        "automation_state": to_json(safe(param, "automation_state"), None),
    }
    if out["quantized"]:
        out["items"] = value_items(param)
    return out


def param_short(param, index):
    return [index, param.name, round(float(param.value), 6), param.str_for_value(param.value)]


def _item_index(param, item, label):
    items = value_items(param)
    span = int(round(float(param.max) - float(param.min)))
    if isinstance(item, int) and not isinstance(item, bool):
        if item < 0 or item > span:
            raise invalid("%s: item index %d out of range (0..%d)" % (label, item, span))
        return item
    if not isinstance(item, str):
        raise invalid("%s: item must be a name or index" % label)
    key = norm_name(item)
    for i, name in enumerate(items):
        if name.lower() == item.lower():
            return i
    hits = [i for i, name in enumerate(items) if norm_name(name) == key]
    if not hits and key:
        hits = [i for i, name in enumerate(items) if norm_name(name).startswith(key)]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        raise invalid("%s: ambiguous item '%s': %s" % (label, item, ", ".join(items[i] for i in hits[:8])))
    return None


def _text_raw(param, text):
    """Raw step of a quantized parameter whose display text is `text` (case and spaces ignored).

    Some quantized parameters (sync rates) have no value_items, so their texts are only reachable
    through str_for_value.
    """
    low, high = int(round(float(param.min))), int(round(float(param.max)))
    if high - low > 1024:
        return None
    key = re.sub(r"\s+", "", text).lower()
    for raw in range(low, high + 1):
        if re.sub(r"\s+", "", param.str_for_value(float(raw))).lower() == key:
            return float(raw)
    return None


def value_from_spec(param, spec, label=None):
    """number | bool | {"text"|"db"|"norm"|"item"|"default": ...} -> raw float for `param`."""
    label = label or "'%s'" % param.name
    low, high = float(param.min), float(param.max)
    quantized = bool(safe(param, "is_quantized", False))
    if isinstance(spec, bool):
        return high if spec else low
    if isinstance(spec, (int, float)):
        value = float(spec)
        if not low <= value <= high:  # also catches NaN
            raise invalid("%s = %s out of range [%s, %s] (use {\"text\": \"...\"} for display units)" % (
                label, spec, low, high))
        return value
    if not isinstance(spec, dict) or len(spec) != 1 or next(iter(spec)) not in SPEC_KEYS:
        raise invalid("%s: expected a number, a bool or one of {text|db|norm|item|default: ...}" % label)
    kind, arg = next(iter(spec.items()))
    if kind == "default":
        if arg is not True:
            raise invalid("%s: use {\"default\": true}" % label)
        default = safe(param, "default_value")
        if not isinstance(default, (int, float)) or isinstance(default, bool):
            raise invalid("%s has no default value" % label)
        return float(default)
    if kind == "norm":
        norm = _check(label + ".norm", arg, "float")
        in_range(label + ".norm", norm, 0.0, 1.0)
        value = low + norm * (high - low)
        return float(round(value)) if quantized else value
    if kind == "item":
        if not quantized:
            raise invalid("%s is not quantized; use text, db, norm or a raw number" % label)
        index = _item_index(param, arg, label)
        if index is None:
            raise invalid("%s: no item '%s'; items: %s" % (label, arg, ", ".join(value_items(param))))
        return low + index
    if kind == "db":
        number = _check(label + ".db", arg, "float")
        value = display_to_raw(param, number)
        return float(round(value)) if quantized else value
    text = _check(label + ".text", arg, "str")
    if quantized and value_items(param):
        index = _item_index(param, text, label)
        if index is not None:
            return low + index
    if quantized:
        raw = _text_raw(param, text)
        if raw is not None:
            return raw
    number = display_number(text)
    if number is None:
        if quantized:
            raise invalid("%s: no item '%s'; items: %s" % (label, text, ", ".join(value_items(param))))
        raise invalid("%s: could not read a number from text '%s'" % (label, text))
    value = display_to_raw(param, number)
    return float(round(value)) if quantized else value


def parent_ref(song, device):
    parent = safe(device, "canonical_parent")
    name = lom_path.type_name(parent) if parent is not None else None
    kind = "track" if name == "Track" else ("chain" if name in ("Chain", "DrumChain") else None)
    return {"kind": kind, "path": lom_path.path_of(parent, song) if parent is not None else None}


def _compact_chain(chain, index, song):
    out = {"i": index, "path": lom_path.path_of(chain, song), "name": safe(chain, "name"),
           "devices": [d.name for d in (safe(chain, "devices") or [])]}
    volume = safe(safe(chain, "mixer_device"), "volume")
    if volume is not None:
        out["vol"] = volume.str_for_value(volume.value)
    mute = safe(chain, "mute")
    if mute is not None:
        out["mute"] = bool(mute)
    return out


def device_summary(device, song, names=None, pads=False):
    params = _param_list(device)
    out = {
        "path": lom_path.path_of(device, song),
        "name": device.name,
        "class_name": device.class_name,
        "class_display_name": safe(device, "class_display_name"),
        "type": device_type(device),
        "on": device_on(device),
        "parent": parent_ref(song, device),
        "index": None,
        "params": [param_short(p, i) for i, p in enumerate(params)],
    }
    parent = safe(device, "canonical_parent")
    if parent is not None:
        out["index"] = index_in(safe(parent, "devices") or [], device)
    if names:
        detail = []
        for key in names:
            index, param = resolve_param(device, key)
            detail.append(param_full(param, index))
        out["detail"] = detail
    if safe(device, "can_have_chains"):
        out["chains"] = [_compact_chain(c, i, song) for i, c in enumerate(safe(device, "chains") or [])]
    if pads and safe(device, "can_have_drum_pads"):
        pad_list = []
        for pad in safe(device, "drum_pads") or []:
            chains = safe(pad, "chains") or []
            if not len(chains):
                continue
            entry = {"note": safe(pad, "note"), "name": safe(pad, "name"), "path": lom_path.path_of(pad, song),
                     "chains": len(chains)}
            for flag in ("mute", "solo"):
                value = safe(pad, flag)
                if value is not None:
                    entry[flag] = bool(value)
            pad_list.append(entry)
        out["pads"] = pad_list
    if is_simpler(device):
        sample = safe(device, "sample")
        if sample is not None:
            info = {"file_path": safe(sample, "file_path")}
            length = safe(sample, "length")
            if isinstance(length, (int, float)) and not isinstance(length, bool):
                info["length"] = length
            out["sample"] = info
    if is_plugin(device):
        out["note"] = PLUGIN_NOTE
    return out


def chain_summary(chain, song):
    parent = safe(chain, "canonical_parent")
    index = index_in(safe(parent, "chains") or [], chain) if parent is not None else None
    if index is None and parent is not None:
        index = index_in(safe(parent, "return_chains") or [], chain)
    out = {
        "path": lom_path.path_of(chain, song),
        "i": index,
        "name": safe(chain, "name"),
        "devices": [{"path": lom_path.path_of(d, song), "name": d.name, "class_name": d.class_name,
                     "on": device_on(d)} for d in (safe(chain, "devices") or [])],
    }
    mixer = safe(chain, "mixer_device")  # ChainMixerDevice [unverified members]
    for key, attr in (("vol", "volume"), ("pan", "panning")):
        param = safe(mixer, attr) if mixer is not None else None
        if param is not None:
            out[key] = param_payload(param)
    for flag in ("mute", "solo"):
        value = safe(chain, flag)
        if value is not None:
            out[flag] = bool(value)
    sends = safe(mixer, "sends") if mixer is not None else None
    if sends is not None:
        out["sends"] = [param_payload(s) for s in sends]
    return out


# ---- routing (Phase 3) ----------------------------------------------------------------------

MONITOR_NAMES = ("in", "auto", "off")


def routing_name(obj):
    if obj is None:
        return None
    name = safe(obj, "display_name")
    return str(name) if name is not None else str(obj)


def routing_json(obj):
    if obj is None:
        return None
    ident = safe(obj, "identifier")
    if ident is not None and not isinstance(ident, (str, int, float)):
        ident = str(ident)
    return {"name": routing_name(obj), "id": ident}


def monitor_name(track):
    state = safe(track, "current_monitoring_state")
    if state is None:
        return None
    try:
        index = int(state)
    except (TypeError, ValueError):
        return None
    return MONITOR_NAMES[index] if 0 <= index < len(MONITOR_NAMES) else None


def routing_summary(track):
    out = {}
    for side in ("input", "output"):
        out[side] = routing_name(safe(track, side + "_routing_type"))
        out[side + "_channel"] = routing_name(safe(track, side + "_routing_channel"))
    out["monitor"] = monitor_name(track)
    return out


MAX_NOTES = 4096
# Note field -> (low, high), for notes.add and notes.modify; duration is checked separately (> 0).
NOTE_RANGES = {"pitch": (0, 127), "start": (0.0, None), "velocity": (1.0, 127.0), "probability": (0.0, 1.0),
               "velocity_deviation": (-127.0, 127.0), "release_velocity": (0.0, 127.0)}


def check_note_field(label, key, value):
    if key == "duration" and value <= 0:
        raise invalid(label + "duration must be > 0")
    if key in NOTE_RANGES:
        in_range(label + key, value, *NOTE_RANGES[key])
    return value


def note_spec(note, index=0):
    """Validated note dict -> Live.Clip.MidiNoteSpecification."""
    if not isinstance(note, dict):
        raise invalid("notes[%d]: expected an object" % index)
    label = "notes[%d]." % index
    kwargs = {
        "pitch": check_note_field(label, "pitch", require(note, "pitch", "int")),
        "start_time": check_note_field(label, "start", require(note, "start", "float")),
        "duration": check_note_field(label, "duration", require(note, "duration", "float")),
        "velocity": check_note_field(label, "velocity", opt(note, "velocity", "float", 100.0)),
        "mute": opt(note, "mute", "bool", False),
    }
    for key in ("probability", "velocity_deviation", "release_velocity"):
        if has(note, key):
            kwargs[key] = check_note_field(label, key, opt(note, key, "float"))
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
        crossfade = safe(mixer, "crossfade_assign")
        if crossfade is not None:
            try:
                out["crossfade_assign"] = {0: "A", 1: "none", 2: "B"}.get(int(crossfade))
            except (TypeError, ValueError):
                pass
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
        overridden = safe(track, "back_to_arranger")
        if overridden is not None:
            out["arrangement_overridden"] = bool(overridden)
    return out
