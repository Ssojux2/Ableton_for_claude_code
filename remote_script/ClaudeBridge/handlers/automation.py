"""automation.get / set / clear: clip envelopes (Session clips; Live refuses Arrangement clips).

`param` is a DeviceParameter path ("live_set tracks 0 devices 1 parameters 2",
"live_set tracks 0 mixer_device volume") or, with `device`, a parameter name/index resolved like
devices.set. Times are beats from the clip start. See docs/design/phase-3.md 6.
"""

import math

from .. import lom_path
from ..dispatcher import LIVE_ERROR, RpcError
from . import common
from .common import has, invalid, opt, require

MAX_GET_POINTS = 256
DEFAULT_GET_DIVISIONS = 32
MAX_SET_POINTS = 512
MAX_STEPS = 2048
LINEAR_GRID = 0.25
VALUE_KEYS = ("value", "text", "db", "norm", "item")
TRACK_HINT = " (the parameter must belong to the clip's track)"
ARRANGEMENT_REFUSED = ("Arrangement clips cannot take envelopes (Live refuses). Write the envelope on a Session clip, "
                       "then copy it with duplicate_clip_to_arrangement or arrange_sections. Nothing was changed.")


def _resolve(song, params):
    """-> (clip, DeviceParameter, ref path)."""
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    key = require(params, "param", "ref")
    if has(params, "device"):
        device = common.resolve_device(song, require(params, "device", "str"))
        _, param = common.resolve_param(device, key)
    else:
        if not isinstance(key, str):
            raise invalid("param: expected a DeviceParameter path (or pass device with a name/index)")
        param = common.resolve_path(song, key)
        if param is None or lom_path.type_name(param) != "DeviceParameter":
            raise invalid("expected a DeviceParameter at '%s', got %s" % (
                key, lom_path.type_name(param) if param is not None else "nothing"))
    ref = lom_path.path_of(param, song) or (key if isinstance(key, str) else None)
    return clip, param, ref


def _live(fn, *args):
    try:
        return fn(*args)
    except RpcError:
        raise
    except Exception as e:
        raise RpcError(LIVE_ERROR, "%s%s" % (e, TRACK_HINT), {"type": type(e).__name__, "message": str(e)})


def _read(env, param, t):
    value = float(env.value_at_time(t))
    return [round(t, 6), round(value, 6), param.str_for_value(value)]


def get(song, params):
    clip, param, ref = _resolve(song, params)
    env = _live(clip.automation_envelope, param)
    if env is None:
        return {"param": ref, "exists": False}
    length = float(clip.length)
    if has(params, "times"):
        times = require(params, "times", "list")
        if not 1 <= len(times) <= MAX_GET_POINTS:
            raise invalid("times: expected 1..%d values" % MAX_GET_POINTS)
        times = [common._check("times[%d]" % i, t, "float") for i, t in enumerate(times)]
    else:
        step = opt(params, "step", "float", length / DEFAULT_GET_DIVISIONS)
        if step <= 0:
            raise invalid("step must be > 0")
        count = int(math.floor(length / step + 1e-9)) + 1
        if count > MAX_GET_POINTS:
            raise invalid("step %.4g gives %d points (max %d)" % (step, count, MAX_GET_POINTS))
        times = [k * step for k in range(count)]
    return {"param": ref, "exists": True, "range": [float(param.min), float(param.max)],
            "points": [_read(env, param, t) for t in times]}


def _points(param, points):
    if not isinstance(points, list) or not 1 <= len(points) <= MAX_SET_POINTS:
        raise invalid("points: expected 1..%d points" % MAX_SET_POINTS)
    out = []
    for index, point in enumerate(points):
        label = "points[%d]" % index
        if not isinstance(point, dict):
            raise invalid("%s: expected {time, value|text|db|norm|item}" % label)
        t = common.in_range(label + ".time", require(point, "time", "float"), 0.0)
        keys = [k for k in VALUE_KEYS if point.get(k) is not None]
        if len(keys) != 1:
            raise invalid("%s: give exactly one of %s" % (label, ", ".join(VALUE_KEYS)))
        spec = point[keys[0]] if keys[0] == "value" else {keys[0]: point[keys[0]]}
        out.append((t, common.value_from_spec(param, spec, label)))
    out.sort(key=lambda p: p[0])
    for (a, _), (b, _) in zip(out, out[1:]):
        if a == b:
            raise invalid("points: duplicate time %s" % a)
    return out


def _steps(points, end, mode, quantized):
    """[(time, duration, value)] for insert_step."""
    steps = []
    for index, (t, v) in enumerate(points):
        nxt = points[index + 1] if index + 1 < len(points) else None
        if nxt is None:
            steps.append((t, end - t, v))
        elif mode == "steps":
            steps.append((t, nxt[0] - t, v))
        else:
            n = max(1, int(math.ceil((nxt[0] - t) / LINEAR_GRID - 1e-9)))
            # Check the cap before expanding, so a huge time span cannot stall Live's main thread.
            if len(steps) + n > MAX_STEPS:
                raise invalid("too many steps (max %d); use fewer points or mode=steps" % MAX_STEPS)
            width = (nxt[0] - t) / n
            for k in range(n):
                value = v + (nxt[1] - v) * k / n
                steps.append((t + k * width, width, float(round(value)) if quantized else value))
        if len(steps) > MAX_STEPS:
            raise invalid("too many steps (max %d); use fewer points or mode=steps" % MAX_STEPS)
    return steps


def set_envelope(song, params):
    clip, param, ref = _resolve(song, params)
    # Live refuses only when the envelope is created, and align_start has written the parameter by then.
    if clip.is_arrangement_clip:
        raise invalid(ARRANGEMENT_REFUSED)
    mode = opt(params, "mode", "str", "steps")
    if mode not in ("steps", "linear"):
        raise invalid("mode must be steps or linear")
    replace = opt(params, "replace", "bool", True)
    align_start = opt(params, "align_start", "bool", True)
    points = _points(param, params.get("points"))
    length = float(clip.length)
    end = opt(params, "end", "float", length)
    if end > length + 1e-6 or points[-1][0] > length + 1e-6:
        raise invalid("point times and end must be within the clip length (%s beats)" % length)
    warnings = []
    # `end` is exclusive: a last point placed at the end is pulled one grid step earlier.
    if len(points) >= 2 and points[-1][0] >= end - 1e-6:
        moved = end - LINEAR_GRID
        if moved <= points[-2][0]:
            raise invalid("last point (%s) is at end (%s); put it before end" % (points[-1][0], end))
        warnings.append("last point moved from %s to %s (end is exclusive)" % (points[-1][0], moved))
        points[-1] = (moved, points[-1][1])
    if end <= points[-1][0]:
        raise invalid("end (%s) must be after the last point time (%s)" % (end, points[-1][0]))
    steps = _steps(points, end, mode, bool(common.safe(param, "is_quantized", False)))
    env = _live(clip.automation_envelope, param)
    if replace and env is not None:
        _live(clip.clear_envelope, param)
        env = None
    # [unverified] whether clear_envelope leaves an envelope object behind; `or` covers both cases.
    env = env or _live(clip.automation_envelope, param)
    aligned = False
    if env is None:
        # Live reads t=0 of a new envelope as the parameter's value at creation time, so set the
        # parameter to the first point first (api-findings, working session 2026-10-23).
        if align_start and points[0][0] <= 1e-6:
            try:
                param.value = points[0][1]
                aligned = True
            except Exception as e:
                warnings.append("could not set the start value: %s" % e)
        env = _live(clip.create_automation_envelope, param)
    if env is None:
        raise invalid("could not create an automation envelope for this parameter")
    for t, duration, value in steps:
        _live(env.insert_step, t, duration, value)
    return {"param": ref, "mode": mode, "steps_written": len(steps),
            "points": [_read(env, param, t) for t, _ in points], "aligned_start": aligned, "warnings": warnings}


def clear(song, params):
    clip = common.resolve_clip(song, require(params, "clip", "str"))
    if has(params, "param"):
        clip, param, ref = _resolve(song, params)
        _live(clip.clear_envelope, param)
        return {"cleared": "param", "param": ref,
                "exists_after": _live(clip.automation_envelope, param) is not None}
    if not opt(params, "all", "bool", False):
        raise invalid("pass param, or all=true to clear every envelope of the clip")
    clip.clear_all_envelopes()
    return {"cleared": "all", "exists_after": False}


def register(dispatcher, surface, logger):
    dispatcher.register("automation.get", lambda p: get(surface.song(), p), undo_step=False)
    dispatcher.register("automation.set", lambda p: set_envelope(surface.song(), p))
    dispatcher.register("automation.clear", lambda p: clear(surface.song(), p))
