# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Dump the parameters of Live's own devices into catalog/devices.json (bridge >= 0.3.0).

    uv run --python 3.11 scripts/dump_device_catalog.py [--yes] [--samples 5] [--skip NAME ...]

The device names come from Live's browser: the top level of instruments, midi_effects and audio_effects,
plus LEGACY. Each device is put on a temporary track (CC_CATALOG_MIDI / CC_CATALOG_AUDIO) with
devices.insert, or with browser.load when Live refuses that (Max for Live devices), read with
devices.dump and deleted again. Use an empty set: the run fills Live's undo history, so close
the set afterwards instead of pressing Cmd+Z. Exits 1 when a device could not be dumped.

Browser items that do not look like Live's own devices (User Library, packs) are only counted: the repo
is public, so their names go neither into the file nor to the terminal
(docs/design/phase-7-device-guides.md 5).
"""

import argparse
import datetime
import json
import sys
import time
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError
from build_browser_index import is_builtin_device

OUT = Path(__file__).resolve().parent.parent / "catalog/devices.json"

MIDI_TRACK, AUDIO_TRACK = "CC_CATALOG_MIDI", "CC_CATALOG_AUDIO"
ROOT_TRACKS = (("instruments", MIDI_TRACK), ("midi_effects", MIDI_TRACK), ("audio_effects", AUDIO_TRACK))
LEGACY = ["Frequency Shifter"]  # audio effects devices.insert still knows although the browser no longer lists them

TIMEOUT = -32001  # the bridge gave up waiting, but the load may still land
POLL = 0.5  # seconds
LOAD_WAIT = 10.0  # seconds to wait for a device that browser.load reported as pending
M4L_DUMPS = 10  # dumps to wait for an M4L device's parameters to settle


def list_devices(call, skip=()):
    """-> ({root: [browser item, ...]}, number of other top-level items, number of items left out by `skip`)."""
    found, other, skipped = {}, 0, 0
    for root, _ in ROOT_TRACKS:
        # One call returns every top-level item. Its `pending` only lists what is inside the devices (presets).
        result = call("browser.list", {"root": root, "name_path": [], "depth": 1, "max_items": 2000,
                                       "time_budget": 2.0, "loadable_only": True})
        found[root] = []
        for item in result["items"]:
            if len(item["path"]) != 1:
                continue
            if item["name"] in skip:
                skipped += 1
            elif is_builtin_device(item):
                found[root].append(item)
            else:
                other += 1
    return found, other, skipped


class TrackMoved(Exception):
    pass


def devices_on(call, track, track_name):
    """The devices on a temporary track. Paths are indexes: never touch a track that is not ours any more."""
    result = call("tracks.get", {"track": track})
    if result["name"] != track_name:
        raise TrackMoved(f"{track} is no longer {track_name} (was a track added or moved?)")
    return result["devices"]


def load(call, name, item, track, track_name, sleep):
    """Put the device on the (empty) track -> (its path, via)."""
    try:
        return call("devices.insert", {"track": track, "name": name, "index": -1})["path"], "insert_device"
    except BridgeError as e:
        if item is None:  # LEGACY: not in the browser
            raise
        refused = e.message
    loaded = None
    try:
        loaded = call("browser.load", {"uri": item["uri"], "root": item["root"], "name_path": item["path"],
                                       "track": track}).get("loaded")
    except BridgeError as e:
        if e.code != TIMEOUT:
            raise BridgeError(e.code, f"{e.message} (devices.insert: {refused})") from e
    waited = 0.0
    while loaded is None:
        if waited >= LOAD_WAIT:
            raise BridgeError(None, f"browser.load added no device in {LOAD_WAIT:.0f} s (devices.insert: {refused})")
        sleep(POLL)
        waited += POLL
        try:
            loaded = next(iter(devices_on(call, track, track_name)), None)
        except BridgeError as e:
            if e.code != TIMEOUT:  # Live is still busy loading
                raise
    return loaded["path"], "load_browser_item"


def dump(call, path, samples, sleep):
    result = call("devices.dump", {"device": path, "samples": samples})
    if not str(result.get("class_name")).startswith("MxDevice"):
        return result
    for _ in range(M4L_DUMPS - 1):  # an M4L device can show its parameters some time after it was loaded
        sleep(POLL)
        before = len(result["parameters"])
        result = call("devices.dump", {"device": path, "samples": samples})
        if len(result["parameters"]) == before:
            break
    return result


def dump_all(call, found, samples, sleep=time.sleep):
    """Dump every listed device on temporary tracks -> (devices, failed)."""
    jobs = [(item["name"], item, track) for root, track in ROOT_TRACKS for item in found[root]]
    listed = {name for name, _, _ in jobs}
    jobs += [(name, None, AUDIO_TRACK) for name in LEGACY if name not in listed]
    devices, failed, tracks = {}, [], {}
    try:
        for kind, name in (("midi", MIDI_TRACK), ("audio", AUDIO_TRACK)):
            tracks[name] = call("tracks.create", {"kind": kind, "name": name})["path"]
        for name, item, track_name in jobs:
            track = tracks[track_name]
            try:
                # The device before this one, and any load that landed after we stopped waiting for it.
                for device in reversed(devices_on(call, track, track_name)):
                    call("devices.delete", {"device": device["path"]})
                path, via = load(call, name, item, track, track_name, sleep)
                result = dump(call, path, samples, sleep)
                entry = {k: result.get(k) for k in ("name", "class_name", "class_display_name", "type")}
                entry["via"] = via
                if via == "load_browser_item":
                    entry["browser"] = {"uri": item["uri"], "root": item["root"], "name_path": item["path"]}
                entry["parameters"] = result["parameters"]
                devices[name] = entry
                print(f"  {name:24} {entry['class_name']:24} {len(entry['parameters']):4} params"
                      f"{'  via browser.load' if 'browser' in entry else ''}", flush=True)
            except BridgeError as e:
                failed.append({"name": name, "error": f"{e.code}: {e.message}"})
                print(f"  {name:24} FAILED {e.message}", flush=True)
    finally:
        for name, path in reversed(tracks.items()):  # last track first: the paths are indexes
            try:
                devices_on(call, path, name)
                call("tracks.delete", {"track": path})
            except (BridgeError, OSError, TrackMoved) as e:
                print(f"could not delete {name}, delete it by hand: {e}", file=sys.stderr)
    return devices, failed


def main(argv=None, client=None, sleep=time.sleep):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--yes", action="store_true", help="skip the empty-set confirmation")
    parser.add_argument("--samples", type=int, default=5, help="str_for_value samples per continuous parameter")
    parser.add_argument("--skip", nargs="+", default=[], metavar="NAME",
                        help="browser devices to leave out (only their number is printed)")
    args = parser.parse_args(argv)

    client = client or BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    try:
        return run(args, hello, lambda m, p=None: client.call(m, p or {}, timeout=30.0), sleep)
    except (BridgeError, OSError, TrackMoved) as e:
        print(f"stopped, nothing written: {e}", file=sys.stderr)
        return 2
    finally:
        client.close()


def run(args, hello, call, sleep):
    if not str(hello.get("bridge_version", "")).startswith("0.3"):
        print(f"bridge {hello.get('bridge_version')}: devices.dump needs 0.3.x (restart Live)", file=sys.stderr)
        return 2
    tracks = call("session.overview", {"include_clips": False})["tracks"]
    print(f"set has {len(tracks)} tracks: {[t['name'] for t in tracks]}")
    if not args.yes and input("Run on this set? Temporary tracks are created and deleted. [y/N] ").lower() != "y":
        return 1

    found, other, skipped = list_devices(call, set(args.skip))
    counts = {root: len(items) for root, items in found.items()}
    print(f"browser: {counts}; {other} other items ignored, {skipped} left out by --skip")
    if not all(counts.values()):
        print("a browser root lists none of Live's own devices: nothing written", file=sys.stderr)
        return 2
    devices, failed = dump_all(call, found, args.samples, sleep)
    after = len(call("session.overview", {"include_clips": False})["tracks"])
    print(f"tracks before {len(tracks)}, after {after}{'' if after == len(tracks) else '  <- NOT THE SAME, check the set'}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "live_version": hello.get("live_version"),
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "sources": {"browser": counts, "legacy": LEGACY},
        "devices": devices,
        "failed": failed,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    by_load = sum(d["via"] == "load_browser_item" for d in devices.values())
    print(f"\n{len(devices)} devices ({by_load} via browser.load), {len(failed)} failed -> {OUT}")
    print("Live's undo history now holds these inserts: close the set instead of pressing Cmd+Z.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
