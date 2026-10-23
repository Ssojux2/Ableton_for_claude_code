import importlib
import sys

# Dependency order. Live keeps imported modules for the whole process, so reload them each time
# Live creates the surface (new set, control surface reselected) to pick up code changes without
# restarting Live. `config` is not reloaded: changing it needs a Live restart, and tests patch it.
_MODULES = (
    "log", "dispatcher", "lom_path", "serialize",
    "handlers.common", "handlers.core", "handlers.lom", "handlers.session", "handlers.tracks",
    "handlers.scenes", "handlers.clips", "handlers.notes", "handlers.devices", "handlers.browser",
    "handlers.automation", "handlers.mixer", "handlers.batch", "handlers.probe",
    "handlers", "server", "surface",
)

_PACKAGE = __name__.rsplit(".", 1)[0]


def _reload_submodules():
    for name in _MODULES:
        module = sys.modules.get("%s.%s" % (_PACKAGE, name))
        if module is not None:
            importlib.reload(module)


def create(c_instance):
    _reload_submodules()
    from .surface import ClaudeBridge
    return ClaudeBridge(c_instance)
