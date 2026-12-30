import queue
import threading
import time
import traceback

from . import config

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
UNAUTHORIZED = -32000
TIMEOUT = -32001
SHUTTING_DOWN = -32002
LIVE_ERROR = -32003
BUSY = -32004

# How write jobs are bracketed for Live's undo history. Live keeps a script's undo step open until
# something closes it (escalation 001), so every write job gets begin_undo_step before it and
# end_undo_step at the start of the next tick: ending in the same tick lets parameter changes slip
# into the next step (docs/design/phase-1-undo.md). "none"/"per_job" stay for experiments only.
UNDO_MODES = ("none", "per_job", "deferred_end")


class RpcError(Exception):
    def __init__(self, code, message, data=None):
        Exception.__init__(self, message)
        self.code = code
        self.message = message
        self.data = data


class Job:
    """One request to run on Live's main thread; a reader thread waits on `done`."""

    __slots__ = ("method", "params", "handler", "done", "result", "error", "started", "abandoned", "created_at")

    def __init__(self, method, params, handler):
        self.method = method
        self.params = params
        self.handler = handler
        self.done = threading.Event()
        self.result = None
        self.error = None
        self.started = False    # `started` and `abandoned` are set under Dispatcher._claim_lock,
        self.abandoned = False  # and never both
        self.created_at = time.monotonic()

    def resolve(self, result):
        self.result = result
        self.done.set()

    def reject(self, code, message, data=None):
        self.error = (code, message, data)
        self.done.set()


class Dispatcher:
    """Method table plus the queue that hands jobs from socket threads to the main thread."""

    def __init__(self, logger):
        self._log = logger
        self._methods = {}
        self._meta = {}
        self._queue = queue.Queue(maxsize=config.QUEUE_LIMIT)
        self._claim_lock = threading.Lock()
        self._closed = False
        self.tick_count = 0
        self.song = None            # callable returning the Live Song; set by the surface
        self.undo_mode = "deferred_end"
        self._pending_end = False

    def register(self, name, handler, timeout=None, batchable=True, undo_step=True):
        """Timeouts, batchability and undo bracketing live here (not in config.py) so they hot-reload.

        undo_step=False marks read-only methods and methods that manage undo themselves.
        """
        if any(part.startswith("_") for part in name.split(".")):
            raise ValueError("private method names cannot be registered: %s" % name)
        self._methods[name] = handler
        self._meta[name] = {"timeout": timeout, "batchable": batchable, "undo_step": undo_step}

    def has(self, name):
        return name in self._methods

    def handler(self, name):
        return self._methods[name]

    def is_batchable(self, name):
        return name in self._meta and self._meta[name]["batchable"]

    def timeout_for(self, name):
        if name in config.METHOD_TIMEOUTS:
            return config.METHOD_TIMEOUTS[name]
        timeout = self._meta.get(name, {}).get("timeout")
        return timeout if timeout is not None else config.DEFAULT_TIMEOUT

    def call(self, method, params):
        """Run `method` on the main thread and block the calling (non-main) thread for the result."""
        if self._closed:
            raise RpcError(SHUTTING_DOWN, "bridge is shutting down")
        job = Job(method, params, self._methods[method])
        try:
            self._queue.put_nowait(job)
        except queue.Full:
            raise RpcError(BUSY, "too many pending requests")
        timeout = self.timeout_for(method)
        if not job.done.wait(timeout):
            with self._claim_lock:
                finished = job.done.is_set()  # the result landed just after the wait gave up
                started = job.started
                if not started:
                    job.abandoned = True
            if not finished:
                self._log.warn("job timed out: %s after %.1fs (%s)" % (
                    method, timeout, "still running" if started else "not started"))
                if started:
                    raise RpcError(TIMEOUT, "timed out after %.1fs but the request is still running in Live and "
                                            "its changes may land; read the state again before retrying" % timeout,
                                   {"started": True})
                raise RpcError(TIMEOUT, "timed out after %.1fs waiting for Live's main thread; the request was "
                                        "not run" % timeout)
        if job.error is not None:
            raise RpcError(*job.error)
        return job.result

    def drain(self):
        """Called from update_display on Live's main thread."""
        self.tick_count += 1
        if self._pending_end:
            self._pending_end = False
            self._end_undo_step()
        started = time.monotonic()
        handled = 0
        while handled < config.JOBS_PER_TICK and time.monotonic() - started < config.TICK_BUDGET:
            try:
                job = self._queue.get_nowait()
            except queue.Empty:
                break
            handled += 1
            with self._claim_lock:
                if job.abandoned:
                    continue
                job.started = True
            bracket = self.undo_mode != "none" and self._meta[job.method]["undo_step"] and self.song is not None
            opened = False  # only a step that really began gets an end
            try:
                if bracket:
                    self.song().begin_undo_step()
                    opened = True
                job.resolve(job.handler(job.params))
            except RpcError as e:
                job.reject(e.code, e.message, e.data)
            except Exception as e:
                self._log.exception("handler failed: %s" % job.method)
                job.reject(LIVE_ERROR, str(e), {
                    "type": type(e).__name__,
                    "message": str(e),
                    "traceback": traceback.format_exc(),
                })
            finally:
                if opened:
                    if self.undo_mode == "per_job":
                        self._end_undo_step()
                    else:
                        self._pending_end = True
            if opened and self.undo_mode == "deferred_end":
                # Later jobs (writes, transport undo) run next tick, after the step is closed.
                break

    def _end_undo_step(self):
        try:
            self.song().end_undo_step()
        except Exception:
            self._log.exception("end_undo_step failed")

    def close(self):
        if self._pending_end:
            self._pending_end = False
            self._end_undo_step()
        self._closed = True
        while True:
            try:
                job = self._queue.get_nowait()
            except queue.Empty:
                break
            job.reject(SHUTTING_DOWN, "bridge is shutting down")
