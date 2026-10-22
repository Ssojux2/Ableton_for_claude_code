import sys
import time

from ..dispatcher import UNDO_MODES
from .common import invalid, opt


def register(dispatcher, surface, logger):
    def ping(params):
        return {
            "pong": True,
            "tick": surface.tick_count,
            "tracks": len(surface.song().tracks),
            "python": sys.version,
            "live_version": surface.live_version,
            "time": time.time(),
        }

    def undo_mode(params):
        mode = opt(params, "mode", "str")
        if mode is not None:
            if mode not in UNDO_MODES:
                raise invalid("mode must be one of %s" % ", ".join(UNDO_MODES))
            dispatcher.undo_mode = mode
        return {"mode": dispatcher.undo_mode}

    dispatcher.register("ping", ping, undo_step=False)
    dispatcher.register("bridge.undo_mode", undo_mode, batchable=False, undo_step=False)
