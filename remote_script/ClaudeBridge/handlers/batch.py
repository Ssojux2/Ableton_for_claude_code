"""batch: run several methods in order inside ONE job.

The dispatcher brackets every write job with begin_undo_step / end_undo_step (end on the next tick),
so the whole batch is one undo step. Ops that succeeded before a failure are not rolled back.
"""

import re
import traceback

from ..dispatcher import INVALID_PARAMS, LIVE_ERROR, RpcError
from .common import invalid, opt, require

MAX_OPS = 64
REF_RE = re.compile(r"^\$(\d+)((?:\.[A-Za-z_][A-Za-z0-9_]*)*)$")


class _RefError(Exception):
    pass


def _substitute(value, results):
    if isinstance(value, str):
        match = REF_RE.match(value)
        if not match:
            return value
        index = int(match.group(1))
        if index >= len(results) or results[index] is None or not results[index].get("ok"):
            raise _RefError("$%d is not a successful earlier result" % index)
        current = results[index]["result"]
        for field in filter(None, match.group(2).split(".")):
            if not isinstance(current, dict) or field not in current:
                raise _RefError("%s: no field '%s'" % (value, field))
            current = current[field]
        return current
    if isinstance(value, dict):
        return {k: _substitute(v, results) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute(v, results) for v in value]
    return value


def register(dispatcher, surface, logger):
    def batch(params):
        ops = require(params, "ops", "list")
        stop_on_error = opt(params, "stop_on_error", "bool", True)
        if not 1 <= len(ops) <= MAX_OPS:
            raise invalid("ops: expected 1..%d operations" % MAX_OPS)
        for index, op in enumerate(ops):
            if not isinstance(op, dict) or not isinstance(op.get("method"), str):
                raise invalid("ops[%d]: expected {method, params}" % index)
            method = op["method"]
            if not dispatcher.has(method):
                raise invalid("ops[%d]: unknown method %s" % (index, method))
            if not dispatcher.is_batchable(method):
                raise invalid("ops[%d]: %s cannot run inside batch" % (index, method))
            if op.get("params") is not None and not isinstance(op["params"], dict):
                raise invalid("ops[%d].params must be an object" % index)

        results = []
        failed_at = None
        for index, op in enumerate(ops):
            if failed_at is not None and stop_on_error:
                results.append({"ok": False, "skipped": True})
                continue
            try:
                op_params = _substitute(op.get("params") or {}, results)
                result = dispatcher.handler(op["method"])(op_params)
                results.append({"ok": True, "result": result})
            except _RefError as e:
                results.append({"ok": False, "error": {"code": INVALID_PARAMS, "message": str(e)}})
            except RpcError as e:
                error = {"code": e.code, "message": e.message}
                if e.data is not None:
                    error["data"] = e.data
                results.append({"ok": False, "error": error})
            except Exception as e:
                logger.exception("batch op %d (%s) failed" % (index, op["method"]))
                results.append({"ok": False, "error": {
                    "code": LIVE_ERROR, "message": str(e),
                    "data": {"type": type(e).__name__, "message": str(e), "traceback": traceback.format_exc()},
                }})
            if not results[-1]["ok"] and failed_at is None:
                failed_at = index
        completed = sum(1 for r in results if r.get("ok"))
        return {"results": results, "completed": completed, "failed_at": failed_at}

    dispatcher.register("batch", batch, timeout=30.0, batchable=False)
