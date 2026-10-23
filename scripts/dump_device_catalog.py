# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Dump the parameters of Live's native devices into catalog/devices.json (bridge >= 0.3.0).

    uv run --python 3.11 scripts/dump_device_catalog.py [--yes] [--samples 5]

Inserts each device on a temporary track (CC_CATALOG_MIDI / CC_CATALOG_AUDIO), reads it with
devices.dump, deletes it again. Use an empty set: the run fills Live's undo history, so close
the set afterwards instead of pressing Cmd+Z.
"""

import argparse
import datetime
import json
import sys
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

OUT = Path(__file__).resolve().parent.parent / "catalog/devices.json"

INSTRUMENTS = ["Analog", "Collision", "Drift", "Drum Rack", "Drum Sampler", "Electric", "External Instrument",
               "Impulse", "Instrument Rack", "Meld", "Operator", "Sampler", "Simpler", "Tension", "Wavetable"]
MIDI_EFFECTS = ["Arpeggiator", "Chord", "MIDI Effect Rack", "Note Length", "Pitch", "Random", "Scale", "Velocity"]
AUDIO_EFFECTS = ["Amp", "Audio Effect Rack", "Auto Filter", "Auto Pan", "Auto Shift", "Beat Repeat", "Cabinet",
                 "Channel EQ", "Chorus-Ensemble", "Compressor", "Corpus", "Delay", "Drum Buss", "Dynamic Tube", "Echo",
                 "EQ Eight", "EQ Three", "Erosion", "External Audio Effect", "Filter Delay", "Frequency Shifter", "Gate",
                 "Glue Compressor", "Grain Delay", "Hybrid Reverb", "Limiter", "Looper", "Multiband Dynamics",
                 "Overdrive", "Pedal", "Phaser-Flanger", "Redux", "Resonators", "Reverb", "Roar", "Saturator",
                 "Shifter", "Spectral Resonator", "Spectral Time", "Spectrum", "Tuner", "Utility", "Vinyl Distortion",
                 "Vocoder"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--yes", action="store_true", help="skip the empty-set confirmation")
    parser.add_argument("--samples", type=int, default=5, help="str_for_value samples per continuous parameter")
    args = parser.parse_args()

    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    call = lambda m, p=None, t=30.0: client.call(m, p or {}, timeout=t)  # noqa: E731
    if not str(hello.get("bridge_version", "")).startswith("0.3"):
        print(f"bridge {hello.get('bridge_version')}: devices.dump needs 0.3.x (restart Live)", file=sys.stderr)
        return 2

    tracks = call("session.overview", {"include_clips": False})["tracks"]
    print(f"set has {len(tracks)} tracks: {[t['name'] for t in tracks]}")
    if not args.yes and input("Run on this set? Temporary tracks are created and deleted. [y/N] ").lower() != "y":
        return 1

    midi = call("tracks.create", {"kind": "midi", "name": "CC_CATALOG_MIDI"})["path"]
    audio = call("tracks.create", {"kind": "audio", "name": "CC_CATALOG_AUDIO"})["path"]
    devices, failed = {}, []
    try:
        for names, track in ((INSTRUMENTS, midi), (MIDI_EFFECTS, midi), (AUDIO_EFFECTS, audio)):
            for name in names:
                try:
                    inserted = call("devices.insert", {"track": track, "name": name, "index": -1})
                    dump = call("devices.dump", {"device": inserted["path"], "samples": args.samples})
                    devices[name] = {k: dump.get(k) for k in ("class_name", "class_display_name", "type", "parameters")}
                    call("devices.delete", {"device": inserted["path"]})
                    print(f"  {name:24} {dump.get('class_name'):24} {len(dump.get('parameters', []))} params")
                except BridgeError as e:
                    failed.append({"name": name, "error": f"{e.code}: {e.message}"})
                    print(f"  {name:24} FAILED {e.message}")
                    # a failed insert of an instrument can leave nothing behind; make sure the track is empty
                    for d in reversed(call("tracks.get", {"track": track})["devices"]):
                        call("devices.delete", {"device": d["path"]})
    finally:
        for path in (audio, midi):
            try:
                call("tracks.delete", {"track": path})
            except BridgeError as e:
                print(f"could not delete {path}: {e.message}", file=sys.stderr)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "live_version": hello.get("live_version"),
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "devices": devices,
        "failed": failed,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{len(devices)} devices, {len(failed)} failed -> {OUT}")
    print("Live's undo history now holds these inserts: close the set instead of pressing Cmd+Z.")
    client.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
