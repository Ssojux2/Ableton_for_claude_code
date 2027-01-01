import socket
import sys
from pathlib import Path

import pytest
from mcp import Client

sys.path.insert(0, str(Path(__file__).parent))

from fake_bridge import FakeBridge  # noqa: E402

from ableton_cc.bridge_client import BridgeClient  # noqa: E402
from ableton_cc.server import create_server  # noqa: E402

TOKEN = "test-token-123"
ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def catalog_dir(tmp_path: Path, monkeypatch) -> Path:
    """An empty catalog folder per test, so the repo's catalog/*.json never leaks into tests."""
    path = tmp_path / "catalog"
    path.mkdir()
    monkeypatch.setenv("ABLETON_CC_CATALOG_DIR", str(path))
    return path


@pytest.fixture(autouse=True)
def local_index(tmp_path: Path, monkeypatch) -> Path:
    """Where the user's own browser index would be (no file yet), so tests never read the developer's real one."""
    path = tmp_path / "local" / "browser_index.json"
    monkeypatch.setenv("ABLETON_CC_LOCAL_INDEX", str(path))
    return path


@pytest.fixture(autouse=True)
def skills_dir(tmp_path: Path, monkeypatch) -> Path:
    """An empty skills folder per test, so the repo's device guides never leak into tool results."""
    path = tmp_path / "skills"
    path.mkdir()
    monkeypatch.setenv("ABLETON_CC_SKILLS_DIR", str(path))
    return path


@pytest.fixture
def token_file(tmp_path: Path) -> Path:
    path = tmp_path / "token"
    path.write_text(TOKEN + "\n", encoding="utf-8")  # the client must strip the newline
    return path


@pytest.fixture
def free_port() -> int:
    """A port nothing listens on (never the real bridge's 9890)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    assert port != 9890
    return port


@pytest.fixture
def fake_bridge():
    bridge = FakeBridge(TOKEN).start()
    assert bridge.port != 9890
    yield bridge
    bridge.stop()


@pytest.fixture
def bridge_client(fake_bridge, token_file):
    client = BridgeClient(port=fake_bridge.port, token_path=token_file, connect_timeout=1.0)
    yield client
    client.close()


@pytest.fixture
def server(fake_bridge, token_file):
    return create_server(port=fake_bridge.port, token_path=token_file)


@pytest.fixture
async def client(server):
    async with Client(server) as c:
        yield c


@pytest.fixture(scope="session")
def bridge():
    """ClaudeBridge.handlers.common: the code that reads a recipe's values in Live."""
    before, path = set(sys.modules), list(sys.path)
    sys.path[:0] = [str(ROOT / "remote_script"), str(ROOT / "remote_script" / "tests")]
    try:
        import fake_live  # noqa: F401  (installs the Live / _Framework stubs)
        from ClaudeBridge.handlers import common

        return common
    finally:
        sys.path[:] = path
        for name in set(sys.modules) - before:
            if name.split(".")[0] in ("fake_live", "ClaudeBridge", "Live", "_Framework"):
                del sys.modules[name]
