"""Generic LOM access: lom.get / lom.set / lom.call / lom.children / lom.describe.

Safety model: names starting with "_" and listener members are rejected everywhere. Public
properties may be read and written (Live itself refuses invalid writes). Methods can only be
called when they are in CALL_ALLOWLIST, which also says how each argument is converted.

lom.set returns the property as read in the same tick; Live applies some writes a tick later
(back_to_arranger, loop), so clients read again in a later request.
"""

import math

from .. import lom_path
from ..serialize import is_enum, to_json
from . import common
from .common import invalid, opt, require

SUMMARY_PROPS = {
    "Song": ("tempo signature_numerator signature_denominator is_playing current_song_time loop loop_start "
             "loop_length metronome record_mode session_record root_note scale_name scale_mode can_undo can_redo"),
    "Track": ("name color_index mute solo arm has_midi_input has_audio_input is_foldable is_grouped "
              "playing_slot_index fired_slot_index"),
    "Clip": ("name color_index is_midi_clip is_audio_clip is_arrangement_clip length looping loop_start loop_end "
             "start_marker end_marker start_time end_time muted is_playing is_triggered signature_numerator "
             "signature_denominator launch_mode launch_quantization"),
    "ClipSlot": "has_clip is_playing is_triggered is_group_slot has_stop_button",
    "Scene": ("name color_index is_empty is_triggered tempo tempo_enabled time_signature_numerator "
              "time_signature_denominator time_signature_enabled"),
    "Device": "name class_name class_display_name type is_active can_have_chains can_have_drum_pads",
    "DeviceParameter": ("name original_name value min max default_value is_quantized is_enabled display_value "
                        "state automation_state"),
    "SongView": "selected_track selected_scene detail_clip highlighted_clip_slot selected_parameter",
    "AppView": "focused_document_view browse_mode",
    "Chain": "name mute solo color_index is_auto_colored",
    "DrumPad": "note name mute solo",
    "DrumChain": "name mute solo in_note out_note choke_group",
}

# class kind -> method -> argument spec. Spec types: int float bool str obj notes ids
CALL_ALLOWLIST = {
    "Song": {
        "create_midi_track": ("int",), "create_audio_track": ("int",), "create_return_track": (),
        "create_scene": ("int",), "delete_track": ("int",), "delete_return_track": ("int",),
        "delete_scene": ("int",), "duplicate_track": ("int",), "duplicate_scene": ("int",),
        "start_playing": (), "stop_playing": (), "continue_playing": (), "stop_all_clips": (),
        "tap_tempo": (), "jump_by": ("float",), "capture_and_insert_scene": (),
        "move_device": ("obj", "obj", "int"), "get_current_beats_song_time": (),
        "trigger_session_record": (), "re_enable_automation": (),
        "find_device_position": ("obj", "obj", "int"),
    },
    "SongView": {"select_device": ("obj",)},
    "AppView": {"focus_view": ("str",), "show_view": ("str",), "hide_view": ("str",),
                "is_view_visible": ("str",), "available_main_views": ()},
    "Track": {
        "insert_device": ("str", "int"), "delete_device": ("int",), "create_midi_clip": ("float", "float"),
        "create_audio_clip": ("str", "float"), "create_take_lane": (), "delete_clip": ("obj",),
        "duplicate_clip_slot": ("int",), "duplicate_clip_to_arrangement": ("obj", "float"),
        "stop_all_clips": (), "duplicate_device": ("int",),
    },
    "ClipSlot": {"create_clip": ("float",), "delete_clip": (), "fire": (), "stop": (), "duplicate_clip_to": ("obj",)},
    "Clip": {
        "fire": (), "stop": (), "get_all_notes_extended": (), "get_notes_extended": ("int", "int", "float", "float"),
        "get_notes_by_id": ("ids",), "add_new_notes": ("notes",),
        "remove_notes_extended": ("int", "int", "float", "float"), "remove_notes_by_id": ("ids",),
        "duplicate_notes_by_id": ("ids", "float", "int"), "quantize": ("int", "float"),
        "quantize_pitch": ("int", "int", "float"), "duplicate_loop": (),
        "duplicate_region": ("float", "float", "float", "int", "float", "int"), "crop": (),
        "select_all_notes": (), "deselect_all_notes": (), "clear_all_envelopes": (), "clear_envelope": ("obj",),
        "note_number_to_name": ("int",),
    },
    "Scene": {"fire": (), "fire_as_selected": ()},
    "Device": {"store_chosen_bank": ("int", "int")},
    "RackDevice": {"insert_chain": ("int",), "add_macro": (), "remove_macro": (), "copy_pad": ("int", "int")},
    "Chain": {"delete_device": ("int",), "insert_device": ("str", "int")},
    "DrumPad": {"delete_all_chains": ()},
    "SimplerDevice": {"replace_sample": ("str",), "crop": (), "reverse": ()},
    "DeviceParameter": {"str_for_value": ("float",), "re_enable_automation": ()},
    "Application": {"get_version_string": (), "show_message": ("str",)},
}

# Five Live classes are all named "View". Only the two whose members docs/probe-results.json lists get a table
# entry; the others (Track.View, Clip.View, Device.View) fall through to the dir() summary and have no methods.
VIEW_KINDS = (("AppView", "focused_document_view"), ("SongView", "selected_track"))

MAX_DESCRIBE_PROPS = 64


def _view_kind(obj):
    members = dir(obj)
    for kind, marker in VIEW_KINDS:
        if marker in members:
            return kind
    return None


def _kinds(obj):
    name = lom_path.type_name(obj)
    if name == "View":
        kind = _view_kind(obj)
        return [kind] if kind else []
    kinds = [name]
    if name == "DrumChain":
        kinds.append("Chain")
    if lom_path.is_device(obj) and name != "Device":
        kinds.append("Device")
    return kinds


def _summary_props(obj):
    for kind in _kinds(obj):
        if kind in SUMMARY_PROPS:
            return SUMMARY_PROPS[kind].split()
    names = []
    for name in sorted(dir(obj)):
        if lom_path.is_hidden(name):
            continue
        try:
            value = getattr(obj, name)
        except Exception:
            continue
        if not callable(value) and isinstance(value, (bool, int, float, str)):
            names.append(name)
        if len(names) >= MAX_DESCRIBE_PROPS:
            break
    return names


def _allowed_methods(obj):
    methods = {}
    for kind in reversed(_kinds(obj)):
        methods.update(CALL_ALLOWLIST.get(kind, {}))
    return {name: spec for name, spec in methods.items() if hasattr(obj, name)}


def _read_prop(obj, name):
    lom_path.check_name(name)
    if not hasattr(obj, name):
        raise invalid("no property '%s' on %s" % (name, lom_path.type_name(obj)))
    value = getattr(obj, name)
    if callable(value) and not lom_path.is_sequence(value) and not hasattr(value, "canonical_parent"):
        raise invalid("'%s' is a method; use lom.call" % name)
    return value


def _settable(obj, name):
    attr = getattr(type(obj), name, None)
    return isinstance(attr, property) and attr.fset is not None


def _value_kind(value):
    if isinstance(value, bool):
        return "bool"
    if is_enum(value):
        return "enum"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if lom_path.is_sequence(value):
        return "list"
    if value is not None and hasattr(value, "canonical_parent"):
        return "object"
    return "other"


def _children_counts(obj):
    counts = {}
    for attr in lom_path.CONTAINERS.get(lom_path.container_kind(obj), ()):
        try:
            value = getattr(obj, attr)
        except Exception:
            continue
        if lom_path.is_sequence(value):
            counts[attr] = len(value)
    return counts


def _convert_arg(song, spec, value, position):
    label = "args[%d]" % position
    if spec == "obj":
        if not isinstance(value, str):
            raise invalid("%s: expected a LOM path" % label)
        return common.resolve_path(song, value)
    if spec == "notes":
        return common.note_specs(value)
    if spec == "ids":
        return common.int_tuple(label, value)
    return common._check(label, value, spec)


def register(dispatcher, surface, logger):
    def target(params):
        song = surface.song()
        path = require(params, "path", "str")
        return song, path, common.resolve_path(song, path)

    def lom_get(params):
        song, path, obj = target(params)
        if obj is None:
            return {"path": path, "type": None, "value": None}
        if not hasattr(obj, "canonical_parent") and not lom_path.is_sequence(obj):
            return {"path": path, "type": lom_path.type_name(obj), "value": to_json(obj, song)}
        requested = opt(params, "props", "list")
        out = {}
        for name in requested or _summary_props(obj):
            if not isinstance(name, str):
                raise invalid("props: expected strings")
            try:
                value = _read_prop(obj, name)
            except Exception as e:
                # Default summaries skip properties this Live version lacks or this object refuses (the
                # master track raises on `arm`); explicit ones must be readable.
                if not requested:
                    continue
                if isinstance(e, lom_path.PathError):
                    raise invalid(str(e))
                raise
            out[name] = to_json(value, song)
        if lom_path.type_name(obj) == "DeviceParameter":
            out["text"] = obj.str_for_value(obj.value)
            if obj.is_quantized:
                out["value_items"] = list(obj.value_items)
        return {"path": path, "type": lom_path.type_name(obj), "props": out}

    def lom_set(params):
        song, path, obj = target(params)
        prop = require(params, "prop", "str")
        if "value" not in params or params["value"] is None:
            raise invalid("value is required")
        value = params["value"]
        if isinstance(value, float) and not math.isfinite(value):
            raise invalid("value: expected a finite number, got %s" % value)
        try:
            current = _read_prop(obj, prop)
        except lom_path.PathError as e:
            raise invalid(str(e))
        if current is not None and hasattr(current, "canonical_parent"):
            if not isinstance(value, str):
                raise invalid("value: '%s' holds an object; pass its LOM path" % prop)
            value = common.resolve_path(song, value)
        elif isinstance(current, bool) and not isinstance(value, bool):
            if isinstance(value, int) and value in (0, 1):  # Max writes bools as 0 and 1
                value = bool(value)
            else:
                raise invalid("value: '%s' is a bool; pass true or false" % prop)
        setattr(obj, prop, value)
        return {"path": path, "prop": prop, "value": to_json(getattr(obj, prop), song)}

    def lom_call(params):
        song, path, obj = target(params)
        method = require(params, "method", "str")
        args = opt(params, "args", "list", [])
        if method.startswith("_"):
            raise invalid("method not allowed: %s" % method)
        allowed = _allowed_methods(obj)
        if method not in allowed:
            raise invalid("method not allowed: %s.%s" % (lom_path.type_name(obj), method))
        spec = allowed[method]
        if len(args) != len(spec):
            raise invalid("%s takes %d argument(s), got %d" % (method, len(spec), len(args)))
        converted = [_convert_arg(song, s, v, i) for i, (s, v) in enumerate(zip(spec, args))]
        return {"result": to_json(getattr(obj, method)(*converted), song)}

    def lom_children(params):
        song, path, obj = target(params)
        prop = opt(params, "prop", "str")
        if prop is None:
            return {"path": path, "children": _children_counts(obj)}
        offset = max(0, opt(params, "offset", "int", 0))
        limit = common.in_range("limit", opt(params, "limit", "int", 128), 1, 512)
        try:
            items = _read_prop(obj, prop)
        except lom_path.PathError as e:
            raise invalid(str(e))
        if not lom_path.is_sequence(items):
            raise invalid("'%s' is not a list" % prop)
        total = len(items)
        return {"path": path, "prop": prop, "total": total,
                "items": [lom_path.ref(items[i], song) for i in range(offset, min(total, offset + limit))]}

    def lom_describe(params):
        song, path, obj = target(params)
        if obj is None:
            raise invalid("nothing at '%s'" % path)
        props = []
        for name in sorted(dir(obj)):
            if lom_path.is_hidden(name):
                continue
            try:
                value = getattr(obj, name)
            except Exception:
                continue
            if callable(value) and not lom_path.is_sequence(value) and not hasattr(value, "canonical_parent"):
                continue
            entry = {"name": name, "kind": _value_kind(value), "settable": _settable(obj, name)}
            if entry["kind"] in ("bool", "int", "float", "str", "enum"):
                entry["value"] = to_json(value, song)
            elif entry["kind"] == "list":
                entry["count"] = len(value)
            props.append(entry)
        return {"path": path, "type": lom_path.type_name(obj), "props": props,
                "methods": sorted(_allowed_methods(obj)), "children": _children_counts(obj)}

    dispatcher.register("lom.get", lom_get, undo_step=False)
    dispatcher.register("lom.set", lom_set, batchable=False)
    dispatcher.register("lom.call", lom_call, batchable=False)
    dispatcher.register("lom.children", lom_children, undo_step=False)
    dispatcher.register("lom.describe", lom_describe, undo_step=False)
