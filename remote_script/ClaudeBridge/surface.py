import os
import sys

import Live
from _Framework.ControlSurface import ControlSurface

from . import config
from .dispatcher import Dispatcher
from .handlers import register
from .log import Logger
from .server import BridgeServer


class ClaudeBridge(ControlSurface):
    def __init__(self, c_instance):
        ControlSurface.__init__(self, c_instance)
        self._logger = Logger(live_log=self.log_message)
        app = Live.Application.get_application()
        self.live_version = "%d.%d.%d" % (
            app.get_major_version(), app.get_minor_version(), app.get_bugfix_version())
        self.python_version = "%d.%d.%d" % sys.version_info[:3]
        self._logger.info("starting v%s (Live %s, Python %s, pid %d)" % (
            config.BRIDGE_VERSION, self.live_version, self.python_version, os.getpid()))

        self._dispatcher = Dispatcher(self._logger)
        self._dispatcher.song = self.song
        register(self._dispatcher, self, self._logger)
        self._server = BridgeServer(self._dispatcher, self._logger, {
            "bridge_version": config.BRIDGE_VERSION,
            "live_version": self.live_version,
            "python": self.python_version,
        })
        self._server.start()

    @property
    def tick_count(self):
        return self._dispatcher.tick_count

    def update_display(self):
        ControlSurface.update_display(self)
        self._dispatcher.drain()

    def disconnect(self):
        self._logger.info("disconnecting")
        # Reject queued jobs first so reader threads stop waiting, then close sockets and join.
        self._dispatcher.close()
        self._server.stop()
        self._logger.info("disconnected")
        self._logger.close()
        ControlSurface.disconnect(self)
