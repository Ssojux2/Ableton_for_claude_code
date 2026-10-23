"""params.json is the single source of the devices' Live parameters (docs/design/av-1.md 6).

Names must resolve with the Remote Script's own resolve_param at the exact-match stage, so
set_device/get_device never hit "ambiguous parameter" on these devices.
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
M4L = ROOT / "m4l"
sys.path.insert(0, str(ROOT / "remote_script" / "tests"))
sys.path.insert(0, str(ROOT / "remote_script"))

import fake_live  # noqa: E402,F401  (installs the Live stub)
from ClaudeBridge.handlers import common  # noqa: E402

PARAM_FILES = sorted(M4L.glob("*/params.json"))


class FakeParam:
    def __init__(self, name):
        self.name = name
        self.original_name = name


class FakeDevice:
    name = "M4L device"

    def __init__(self, names):
        self.parameters = [FakeParam("Device On")] + [FakeParam(n) for n in names]


@pytest.fixture(params=PARAM_FILES, ids=[p.parent.name for p in PARAM_FILES])
def params(request):
    return json.loads(request.param.read_text())["params"]


def test_names_resolve_exactly(params):
    names = [p["name"] for p in params]
    device = FakeDevice(names)
    for i, name in enumerate(names, start=1):
        assert common.resolve_param(device, name)[0] == i
        assert common.resolve_param(device, name.lower())[0] == i
        assert common.resolve_param(device, name.upper().replace(" ", ""))[0] == i


def test_normalized_names_unique(params):
    normed = [common.norm_name(p["name"]) for p in params] + ["deviceon"]
    assert len(normed) == len(set(normed))


def test_specs_are_complete(params):
    for p in params:
        assert p["type"] in ("enum", "toggle", "int", "float")
        if p["type"] == "enum":
            assert p["default"] in p["items"] and len(p["items"]) == len(set(p["items"]))
        if p["type"] in ("int", "float"):
            assert p["min"] <= p["default"] <= p["max"]
        assert "short" not in p, "LOM uses the short name, so params have one name only"
