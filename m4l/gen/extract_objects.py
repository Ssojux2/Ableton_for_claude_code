# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build m4l/gen/objects.json (inlet/outlet counts per Max object) from the Max bundled with Live.

    uv run --python 3.11 m4l/gen/extract_objects.py [--max-app PATH]

Scans every .maxhelp/.maxsnip under the bundled Max.app and records, for each object name in
NAMES, the inlet/outlet layout of its most common bare instance (falling back to the most
common instance with arguments). Objects whose layout depends on arguments (trigger, pack,
route, ...) are handled by rules in maxpat.py instead; their entry here is only the default.
"""

import argparse
import collections
import json
import plistlib
from pathlib import Path

DEFAULT_MAX = Path("/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/Max/Max.app")
OUT = Path(__file__).resolve().parent / "objects.json"

NAMES = [
    # control
    "loadbang", "deferlow", "delay", "pipe", "metro", "qmetro", "speedlim", "t", "trigger", "route", "prepend",
    "unpack", "pack", "sel", "gate", "change", "i", "f", "+", "-", "*", "/", "==", "!=", "scale", "clip", "zl",
    "sprintf", "print", "send", "receive", "s", "r", "dbtoa", "atodb", "message", "comment",
    # live
    "live.thisdevice", "live.path", "live.object", "live.observer", "live.comment", "live.menu", "live.toggle",
    "live.dial", "live.numbox", "live.text",
    # msp
    "plugin~", "plugout~", "delay~", "click~", "*~", "+~", "sig~", "phasor~", "count~", "snapshot~", "line~",
    "average~", "peakamp~", "slide~", "rampsmooth~", "svf~", "plugsync~", "pfft~", "fftin~", "fftout~",
    "cartopol~",
    # jitter
    "jit.world", "jit.displays", "jit.gl.gridshape", "jit.gl.text", "jit.gl.sketch", "jit.gl.graph",
    "jit.gl.mesh", "jit.gl.node", "jit.gl.layer", "jit.gl.camera", "jit.gl.videoplane", "jit.gl.pix",
    "jit.gl.slab", "jit.gl.texture", "jit.matrix", "jit.spill", "jit.fill", "jit.catch~", "jit.poke~",
    "jit.release~", "jit.findbounds", "jit.op", "jit.grab", "jit.pack", "jit.unpack",
    # AV-1 analysis and output (docs/design/av-1.md 2, 3)
    "fft~", "plugphasor~", "mstosamps~", "abs~", "maximum~", "-~", "/~", "cycle~", "metro",
    # js
    "v8", "v8.codebox",
    # Claude Panel (docs/design/phase-5.md 1)
    "jweb", "node.script", "textbutton", "panel", "live.line", "pcontrol", "inlet", "outlet",
    # Claude MIDI (docs/design/phase-7.md 3.2)
    "midiin", "midiout",
]


def walk(patcher, seen):
    for entry in patcher.get("boxes", []):
        box = entry["box"]
        cls = box.get("maxclass")
        text = box.get("text", "") if cls == "newobj" else ""
        name = text.split(" ")[0] if cls == "newobj" else cls
        if name in NAMES:
            key = (text == name or cls != "newobj", box.get("numinlets"), box.get("numoutlets"),
                   tuple(box.get("outlettype", [])))
            seen[name][key] += 1
        if "patcher" in box:
            walk(box["patcher"], seen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-app", type=Path, default=DEFAULT_MAX)
    args = ap.parse_args()
    c74 = args.max_app / "Contents/Resources/C74"
    seen = collections.defaultdict(collections.Counter)
    for path in list(c74.glob("help/**/*.maxhelp")) + list(c74.glob("snippets/**/*.maxsnip")):
        try:
            walk(json.loads(path.read_text(encoding="utf-8", errors="replace")).get("patcher", {}), seen)
        except (json.JSONDecodeError, KeyError):
            continue
    objects, missing = {}, []
    for name in NAMES:
        counts = seen.get(name)
        if not counts:
            missing.append(name)
            continue
        bare = [(n, k) for k, n in counts.items() if k[0]]
        (_, (_, ins, outs, types)) = max(bare or [(n, k) for k, n in counts.items()])
        objects[name] = {"inlets": ins, "outlets": outs, "outlettype": list(types)}
    version = plistlib.loads((args.max_app / "Contents/Info.plist").read_bytes())["CFBundleShortVersionString"]
    OUT.write_text(json.dumps({"max_version": version, "objects": objects}, indent=1, sort_keys=True) + "\n")
    print(f"wrote {OUT} ({len(objects)} objects, Max {version})")
    if missing:
        print("not found in help files (add by hand or a rule in maxpat.py):", ", ".join(missing))


if __name__ == "__main__":
    main()
