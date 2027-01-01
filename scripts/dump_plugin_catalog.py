# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Dump the parameters of a third-party plugin into catalog/plugins/<slug>.json (docs/design/phase-7.md 2.5).

    uv run --python 3.11 scripts/dump_plugin_catalog.py --device "live_set tracks 0 devices 0" \
        --slug serum-2 --format au --vendor "Xfer Records" --plugin-version 2.0.18

The plugin must already be on a track with its parameters added to the Configure list: Live shows a
plugin's parameters to the API only after the user adds them there. The device is read with devices.dump
and nothing in the set changes. Run it once per format (au, vst3): the file keeps one entry per format,
and a second run replaces only the entry of its own format.
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

OUT_DIR = Path(__file__).resolve().parent.parent / "catalog" / "plugins"
FORMATS = ("au", "vst3", "vst2")
AU_CLASS = "AuPluginDevice"
FORMAT_KEYS = ("class_name", "class_display_name", "name", "uri", "parameters")


def merge(existing, dump, *, slug, fmt, plugin=None, vendor=None, plugin_version=None, uri=None, live_version=None,
          generated_at=None):
    """The catalog file content after adding one dumped format to what was there (None = no file yet)."""
    out = dict(existing or {})
    out["plugin"] = plugin or out.get("plugin") or dump.get("name")
    out["slug"] = slug
    for key, value in (("vendor", vendor), ("plugin_version", plugin_version), ("live_version", live_version),
                       ("generated_at", generated_at)):
        if value is not None:
            out[key] = value
    entry = {"class_name": dump.get("class_name"), "class_display_name": dump.get("class_display_name"),
             "name": dump.get("name"), "uri": uri, "parameters": dump.get("parameters") or []}
    formats = dict(out.get("formats") or {})
    formats[fmt] = {k: entry[k] for k in FORMAT_KEYS if entry[k] is not None}
    out["formats"] = formats
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--device", required=True, help="LOM path of the loaded, configured plugin device")
    parser.add_argument("--slug", required=True, help="guide name, e.g. serum-2 (instruments/<slug>.md)")
    parser.add_argument("--format", required=True, choices=FORMATS, dest="fmt", help="the format that was loaded")
    parser.add_argument("--plugin", help="plugin name as the browser shows it (default: kept, or the device name)")
    parser.add_argument("--vendor")
    parser.add_argument("--plugin-version")
    parser.add_argument("--uri", help="the browser item's uri from browser_search")
    parser.add_argument("--samples", type=int, default=5, help="str_for_value samples per continuous parameter")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.slug):
        parser.error("--slug takes lowercase letters, digits and '-'")

    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    try:
        dump = client.call("devices.dump", {"device": args.device, "samples": args.samples}, timeout=30.0)
    except BridgeError as e:
        print(f"devices.dump failed for {args.device}: {e.message}", file=sys.stderr)
        return 2
    finally:
        client.close()

    class_name = dump.get("class_name")
    if "note" not in dump:  # devices.dump adds its Configure note only for plugin devices
        print(f"{args.device} is {class_name}, not a plugin: nothing written", file=sys.stderr)
        return 2
    if (class_name == AU_CLASS) != (args.fmt == "au"):
        print(f"warning: --format {args.fmt} but the device class is {class_name}", file=sys.stderr)
    params = [p for p in dump.get("parameters") or [] if p.get("name") != "Device On"]
    if not params:
        print("the Configure list is empty: add the plugin's parameters in Live (Configure), then run again",
              file=sys.stderr)
        return 1

    path = OUT_DIR / f"{args.slug}.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    data = merge(existing, dump, slug=args.slug, fmt=args.fmt, plugin=args.plugin, vendor=args.vendor,
                 plugin_version=args.plugin_version, uri=args.uri, live_version=hello.get("live_version"),
                 generated_at=datetime.datetime.now().isoformat(timespec="seconds"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dump.get('name')} ({class_name}, class_display_name {dump.get('class_display_name')!r}): "
          f"{len(params)} configured parameters -> {path} [{args.fmt}]")
    for p in params:
        print(f"  {p.get('name')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
