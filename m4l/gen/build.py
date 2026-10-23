# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build the AV track's Max for Live devices from m4l/spec/*.py (docs/design/av-1.md 5).

    uv run --python 3.11 m4l/gen/build.py           write m4l/<Dir>/<Name>.amxd and .maxpat
    uv run --python 3.11 m4l/gen/build.py --check   exit 1 if a written file is out of date

Each spec module defines DEVICE = {"name", "dir", "type", "width"} and build(patcher, params, js):
`params` is the "params" list of m4l/<Dir>/params.json and `js` maps file name -> source of
every m4l/<Dir>/js/*.js (embedded in v8.codebox boxes, so the device has no file dependencies).
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M4L = HERE.parent
sys.path.insert(0, str(HERE))

from maxpat import Patcher, amxd_bytes  # noqa: E402


def load_spec(path):
    spec = importlib.util.spec_from_file_location(f"spec_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_device(spec_path):
    """-> (device dict, {output path: bytes})."""
    module = load_spec(spec_path)
    device = module.DEVICE
    folder = M4L / device["dir"]
    params_file = folder / "params.json"
    params = json.loads(params_file.read_text())["params"] if params_file.exists() else []
    js = {f.name: f.read_text() for f in sorted((folder / "js").glob("*.js")) if not f.name.endswith(".test.js")}
    patcher = Patcher(width=1000.0, device_width=device.get("width"))
    module.build(patcher, params, js)
    declared = {p["name"] for p in params}
    built = {entry[0] for entry in patcher.params.values()}
    if declared != built:
        raise SystemExit(f"{device['name']}: params.json and patch differ: missing {sorted(declared - built)}, "
                         f"extra {sorted(built - declared)}")
    patch = patcher.to_dict(device["type"])
    outputs = {
        folder / f"{device['name']}.amxd": amxd_bytes(patch, device["type"]),
        folder / f"{device['name']}.maxpat": (json.dumps(patch, indent="\t") + "\n").encode("utf-8"),
    }
    return device, outputs


def specs():
    return sorted((M4L / "spec").glob("*.py"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="compare with the files on disk instead of writing")
    args = ap.parse_args()
    stale = []
    for path in specs():
        device, outputs = build_device(path)
        for out, data in outputs.items():
            rel = out.relative_to(M4L.parent)
            if args.check:
                if not out.exists() or out.read_bytes() != data:
                    stale.append(str(rel))
                continue
            out.write_bytes(data)
            print(f"wrote {rel} ({len(data)} bytes)")
    if stale:
        print("out of date (run m4l/gen/build.py):", ", ".join(stale))
        sys.exit(1)


if __name__ == "__main__":
    main()
