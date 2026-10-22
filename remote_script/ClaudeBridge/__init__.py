"""ClaudeBridge: Ableton Live Remote Script that exposes the Live Object Model over local JSON-RPC."""

import importlib
import sys


def create_instance(c_instance):
    # Live never re-imports this package, so this function stays as small as possible: it reloads
    # `loader`, which owns the module list and reloads everything else (see loader.py).
    try:
        loader = sys.modules.get(__name__ + ".loader")
        if loader is not None:
            importlib.reload(loader)
        from . import loader
        return loader.create(c_instance)
    except Exception:
        import traceback
        c_instance.log_message("ClaudeBridge: failed to start\n" + traceback.format_exc())
        raise
