import os
import threading
import time
import traceback

from . import config


class Logger:
    """Writes to Live's Log.txt (main thread only) and to ~/Library/Logs/ableton-cc/bridge.log."""

    def __init__(self, live_log=None):
        self._live_log = live_log
        self._main_thread = threading.current_thread()
        self._lock = threading.Lock()
        self._file = None
        try:
            os.makedirs(config.LOG_DIR, exist_ok=True)
            self._rotate_if_needed()
            self._file = open(config.LOG_FILE, "a", encoding="utf-8")
        except OSError:
            self._file = None

    def _rotate_if_needed(self):
        try:
            if os.path.getsize(config.LOG_FILE) > config.LOG_MAX_BYTES:
                os.replace(config.LOG_FILE, config.LOG_FILE + ".1")
        except OSError:
            pass

    def _write(self, level, message):
        line = "ClaudeBridge: [%s] %s" % (level, message)
        if self._live_log is not None and threading.current_thread() is self._main_thread:
            try:
                self._live_log(line)
            except Exception:
                pass
        with self._lock:
            if self._file is None:
                return
            try:
                stamp = time.strftime("%Y-%m-%d %H:%M:%S")
                self._file.write("%s %s [%s] %s\n" % (stamp, threading.current_thread().name, level, message))
                self._file.flush()
                if self._file.tell() > config.LOG_MAX_BYTES:
                    self._file.close()
                    self._rotate_if_needed()
                    self._file = open(config.LOG_FILE, "a", encoding="utf-8")
            except (OSError, ValueError):
                pass

    def info(self, message):
        self._write("info", message)

    def warn(self, message):
        self._write("warn", message)

    def error(self, message):
        self._write("error", message)

    def exception(self, message):
        self._write("error", message + "\n" + traceback.format_exc())

    def close(self):
        with self._lock:
            if self._file is not None:
                try:
                    self._file.close()
                except OSError:
                    pass
                self._file = None
