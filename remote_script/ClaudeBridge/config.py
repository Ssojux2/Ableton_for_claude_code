import os

BRIDGE_VERSION = "0.2.1"

HOST = "127.0.0.1"
PORT = 9890
TOKEN_PATH = os.path.expanduser("~/.config/ableton-cc/token")

LOG_DIR = os.path.expanduser("~/Library/Logs/ableton-cc")
LOG_FILE = os.path.join(LOG_DIR, "bridge.log")
LOG_MAX_BYTES = 5 * 1024 * 1024

AUTH_DEADLINE = 5.0           # seconds a new connection has to send `auth`
MAX_LINE_BYTES = 1024 * 1024  # one JSON-RPC message per line
ACCEPT_POLL = 0.5
READ_POLL = 1.0
JOIN_TIMEOUT = 2.0

QUEUE_LIMIT = 64
JOBS_PER_TICK = 32
TICK_BUDGET = 0.040           # seconds of job work per update_display tick

DEFAULT_TIMEOUT = 10.0
METHOD_TIMEOUTS = {}  # per-method overrides (tests); defaults come from dispatcher.register
