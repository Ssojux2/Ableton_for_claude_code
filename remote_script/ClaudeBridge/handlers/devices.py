"""devices.get / set / insert / delete / move / insert_chain / set_chain / simpler_sample / dump

`device` and `chain` are LOM paths (from tracks.get devices[].path or devices.get chains[].path);
`track` is an index or a path (return and master tracks included). See docs/design/phase-3.md 3.
"""

import os

from .. import lom_path
from ..dispatcher import LIVE_ERROR, RpcError
from ..serialize import to_json
from . import common
from .common import has, in_range, invalid, opt, require, safe

MAX_SET_PARAMS = 64
MAX_DUMP_SAMPLES = 64
MAX_QUANTIZED_ITEMS = 512
CATALOG_HINT = " (device names: see catalog/devices.json)"


def _live_error(e, suffix=""):
    return RpcError(LIVE_ERROR, "%s%s" % (e, suffix), {"type": type(e).__name__, "message": str(e)})


def _names(params):
    names = opt(params, "names", "list")
    if names is None:
        return None
    for key in names:
        if not (isinstance(key, str) or (isinstance(key, int) and not isinstance(key, bool))):
            raise invalid("names: expected parameter names or indexes")
    return names


def get(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    return common.device_summary(device, song, names=_names(params), pads=opt(params, "pads", "bool", False))


def set_device(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    specs = opt(params, "params", "dict")
    on = opt(params, "on", "bool")
    name = opt(params, "name", "str")
    if specs is None and on is None and name is None:
        raise invalid("give params, on or name")
    if specs is not None and not 1 <= len(specs) <= MAX_SET_PARAMS:
        raise invalid("params: expected 1..%d entries" % MAX_SET_PARAMS)
    # Convert every key and value first: nothing is written when any of them is invalid.
    writes = []
    for key, spec in (specs or {}).items():
        index, param = common.resolve_param(device, key)
        writes.append((index, param, common.value_from_spec(param, spec, "'%s'" % param.name)))
    all_params = list(device.parameters)
    if on is not None and not all_params:
        raise invalid("device has no parameters to switch on/off")
    for _, param, raw in writes:
        param.value = raw
    if on is not None:
        switch = all_params[0]
        switch.value = switch.max if on else switch.min
    warnings = []
    if name is not None:
        try:  # [unverified] Device.name may be read-only
            device.name = name
            if device.name != name:
                warnings.append("device name did not change (Live kept '%s')" % device.name)
        except Exception as e:
            warnings.append("device name is not writable: %s" % e)
    return {
        "path": lom_path.path_of(device, song),
        "on": common.device_on(device),
        "set": [{"i": i, "name": p.name, "value": round(float(p.value), 6), "text": p.str_for_value(p.value)}
                for i, p, _ in writes],
        "warnings": warnings,
    }


def _container(song, params):
    if has(params, "track") == has(params, "chain"):
        raise invalid("give track or chain (exactly one)")
    if has(params, "track"):
        return common.resolve_track(song, require(params, "track", "ref")), "track"
    return common.resolve_chain(song, require(params, "chain", "str")), "chain"


def _target_index(key, index, count):
    if index == -1:
        return count
    if index < 0 or index > count:
        raise invalid("%s %d out of range (-1..%d)" % (key, index, count))
    return index


def insert(song, params):
    container, kind = _container(song, params)
    name = require(params, "name", "str")
    if kind == "chain" and not hasattr(container, "insert_device"):
        raise invalid("Chain.insert_device is not available; load into the chain with load_browser_item "
                      "or move_device")
    count = len(container.devices)
    index = _target_index("index", opt(params, "index", "int", -1), count)
    try:
        created = container.insert_device(name, index)
    except Exception as e:
        raise _live_error(e, CATALOG_HINT)
    devices = list(container.devices)
    if created is None or not lom_path.is_device(created):
        if len(devices) != count + 1:
            raise invalid("insert_device did not add a device")
        created = devices[min(index, len(devices) - 1)]
    return common.device_summary(created, song)


def delete(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    parent, kind, index = common.device_container(song, device)
    if not hasattr(parent, "delete_device"):
        raise invalid("%s.delete_device is not available" % lom_path.type_name(parent))
    name = device.name
    parent.delete_device(index)
    return {"deleted": name, "devices": len(parent.devices)}


def move(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    index = require(params, "index", "int")
    if has(params, "track") or has(params, "chain"):
        target, _ = _container(song, params)
    else:
        target, _, _ = common.device_container(song, device)
    target_index = _target_index("index", index, len(target.devices))
    song.move_device(device, target, target_index)
    return {"target": lom_path.path_of(target, song),
            "devices": [{"path": lom_path.path_of(d, song), "name": d.name, "class_name": d.class_name}
                        for d in target.devices]}


def insert_chain(song, params):
    rack = common.resolve_device(song, require(params, "device", "str"))
    if not safe(rack, "can_have_chains") or not hasattr(rack, "insert_chain"):
        raise invalid("%s cannot hold chains" % rack.name)
    count = len(rack.chains)
    index = _target_index("index", opt(params, "index", "int", -1), count)
    name = opt(params, "name", "str")
    chain = rack.insert_chain(index)
    if chain is None or lom_path.type_name(chain) not in ("Chain", "DrumChain"):
        chain = rack.chains[min(index, len(rack.chains) - 1)]
    warnings = []
    if name is not None:
        try:  # [unverified] Chain.name write
            chain.name = name
        except Exception as e:
            warnings.append("chain name is not writable: %s" % e)
    out = common.chain_summary(chain, song)
    if warnings:
        out["warnings"] = warnings
    return out


def set_chain(song, params):
    chain = common.resolve_chain(song, require(params, "chain", "str"))
    if has(params, "volume") and has(params, "volume_db"):
        raise invalid("give volume or volume_db, not both")
    mixer = safe(chain, "mixer_device")
    writes = []
    if has(params, "name"):
        writes.append((chain, "name", require(params, "name", "str")))
    for flag in ("mute", "solo"):
        if has(params, flag):
            if not hasattr(chain, flag):
                raise invalid("chain has no %s" % flag)
            writes.append((chain, flag, require(params, flag, "bool")))
    mixer_keys = [k for k in ("volume", "volume_db", "pan", "send_index", "send_value") if has(params, k)]
    if mixer_keys and mixer is None:
        raise invalid("chain has no mixer_device")
    for key in ("volume", "volume_db"):
        if has(params, key):
            volume = safe(mixer, "volume")
            if volume is None:
                raise invalid("chain mixer has no volume")
            if key == "volume":
                raw = in_range("volume", require(params, key, "float"), volume.min, volume.max)
            else:
                raw = common.db_to_raw(volume, require(params, key, "float"))
            writes.append((volume, "value", raw))
    if has(params, "pan"):
        panning = safe(mixer, "panning")
        if panning is None:
            raise invalid("chain mixer has no panning")
        writes.append((panning, "value", in_range("pan", require(params, "pan", "float"), -1.0, 1.0)))
    if has(params, "send_index") or has(params, "send_value"):
        send_index = require(params, "send_index", "int")
        sends = list(safe(mixer, "sends") or [])
        if send_index < 0 or send_index >= len(sends):
            raise invalid("send_index %d out of range (%d sends)" % (send_index, len(sends)))
        send = sends[send_index]
        writes.append((send, "value", in_range("send_value", require(params, "send_value", "float"),
                                               send.min, send.max)))
    for obj, attr, value in writes:
        setattr(obj, attr, value)
    return common.chain_summary(chain, song)


def simpler_sample(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    if not common.is_simpler(device) or not hasattr(device, "replace_sample"):
        raise invalid("%s is not a Simpler" % device.name)
    path = require(params, "path", "str")
    if not os.path.isfile(path):
        raise invalid("no such file: %s" % path)
    mode = opt(params, "playback_mode", "int")
    if mode is not None:
        in_range("playback_mode", mode, 0, 2)
    device.replace_sample(path)
    warnings = []
    if mode is not None:
        try:  # [unverified] SimplerDevice.playback_mode write
            device.playback_mode = mode
        except Exception as e:
            warnings.append("playback_mode is not writable: %s" % e)
    sample = safe(device, "sample")
    out = {"path": lom_path.path_of(device, song),
           "sample": {"file_path": safe(sample, "file_path")} if sample is not None else None,
           "playback_mode": to_json(safe(device, "playback_mode"), song)}
    if warnings:
        out["warnings"] = warnings
    return out


def _samples(param, count):
    low, high = float(param.min), float(param.max)
    if safe(param, "is_quantized"):
        steps = min(int(round(high - low)) + 1, MAX_QUANTIZED_ITEMS)
        raws = [low + k for k in range(steps)]
    elif count == 1 or high == low:
        raws = [low]
    else:
        raws = [low + (high - low) * k / (count - 1) for k in range(count)]
    return [[round(raw, 6), param.str_for_value(raw)] for raw in raws]


def dump(song, params):
    device = common.resolve_device(song, require(params, "device", "str"))
    count = in_range("samples", opt(params, "samples", "int", 5), 1, MAX_DUMP_SAMPLES)
    parameters = []
    for index, param in enumerate(device.parameters):
        entry = common.param_full(param, index)
        entry["samples"] = _samples(param, count)
        parameters.append(entry)
    out = {"name": device.name, "class_name": device.class_name,
           "class_display_name": safe(device, "class_display_name"), "type": common.device_type(device),
           "parameters": parameters}
    if common.is_plugin(device):
        out["note"] = common.PLUGIN_NOTE
    return out


def register(dispatcher, surface, logger):
    def bind(fn):
        return lambda p: fn(surface.song(), p)

    dispatcher.register("devices.get", bind(get), undo_step=False)
    dispatcher.register("devices.set", bind(set_device))
    dispatcher.register("devices.insert", bind(insert))
    dispatcher.register("devices.delete", bind(delete), batchable=False)
    dispatcher.register("devices.move", bind(move))
    dispatcher.register("devices.insert_chain", bind(insert_chain))
    dispatcher.register("devices.set_chain", bind(set_chain))
    dispatcher.register("devices.simpler_sample", bind(simpler_sample))
    dispatcher.register("devices.dump", bind(dump), timeout=20.0, batchable=False, undo_step=False)
