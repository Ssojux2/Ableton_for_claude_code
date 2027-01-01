# /// script
# requires-python = ">=3.11"
# dependencies = ["ableton-cc-mcp"]
#
# [tool.uv.sources]
# ableton-cc-mcp = { path = "../mcp_server", editable = true }
# ///
"""Check the device guides against a running Live (bridge >= 0.3.0, empty set).

    uv run --python 3.11 scripts/smoke_guides.py [--yes] [--only SLUG,...] [--skip-structure]

The MCP server runs inside this process, so a recipe goes the way a model sends it: set_device, batch with "$N.path",
load_browser_item. Steps, for every guide in the index of the ableton-instruments skill (docs/design/phase-7-device-guides.md 7):

  D1 the device loads the way the catalog says, and the result names its guide
  D2 its parameters are the ones in catalog/devices.json, in the same order
  D3 each recipe, on a freshly loaded device, writes the parameter it names and reads back as the value it asked for
     (where the guide gives an index because the name follows another parameter's value, only the index has to match)
  R  each batch under "절차" of a rack or external device guide, moved onto the temporary tracks
  P  [info] only: property names and displays the guides mark as not verified

[info] lines are for docs/api-findings.md and do not fail the run. Nothing is played. The temporary tracks are named
CC_GUIDE_*, procedures that make tracks get the same prefix, and only tracks with that prefix are changed or deleted.
No hardware is needed, and none is checked. Procedures do not choose a routing: its names differ between computers.

A full run writes docs/guide-smoke-results.json (--only and --skip-structure do not). The repo is public: the names of
the set's own tracks, browser hits and paths in the home folder go neither into that file nor to the terminal.
Close the set afterwards without saving: the run fills Live's undo history. Exits 1 when a line is [fail].
"""

import argparse
import copy
import datetime
import json
import math
import re
import sys
import time
from dataclasses import dataclass, field
from fnmatch import fnmatch
from functools import partial
from pathlib import Path

import anyio
from mcp import Client

from ableton_cc import guides
from ableton_cc.server import create_server
from smoke_ext import WAV

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/ableton-instruments"
DEVICES = ROOT / "catalog/devices.json"
OUT = ROOT / "docs/guide-smoke-results.json"

PREFIX = "CC_GUIDE_"
MIDI, AUDIO = PREFIX + "MIDI", PREFIX + "AUDIO"
LOADED_BY_BROWSER = "load_browser_item"
POLL = 0.5  # seconds
LOAD_WAIT = 10.0  # seconds to wait for a device that load_browser_item reported as pending
SETTLE_READS = 10  # an M4L device can show its parameters some time after it was loaded
SECOND_LOOK = 0.3  # seconds before a value that looks wrong is read again
TIMEOUTS = ("[-32001]", "did not answer")  # the request may still finish in Live

BLOCK = re.compile(r"```json\n(.*?)\n```", re.S)
REF = re.compile(r"^\$(\d+)\.(?:loaded\.)?path$")
SET_TRACK = re.compile(r"^live_set tracks 0(?= |$)")
DECIMALS = re.compile(r"\d*\.(\d+)")
SPARE = {"instrument": "Operator", "midi_effect": "Pitch", "audio_effect": "Utility"}  # for a move_device to move
RACKS = ("InstrumentGroupDevice", "DrumGroupDevice", "AudioEffectGroupDevice", "MidiEffectGroupDevice")

# P: properties lom_describe should show, by name or pattern. The line also lists every property of the device.
ROUTING = ("*routing*",)
MACROS = ("*macro*", "*variation*")
DESCRIBE = {
    "EQ Eight": ("global_mode", "oversample"),
    "Looper": ("record_length_index", "loop_length"),
    "Hybrid Reverb": ("ir_category_index",),
    "Roar": ("routing_mode_index", "routing_mode_list", "env_listen"),
    "Spectral Resonator": ("pitch_mode", "mono_poly", "midi_gate", "mod_mode", "frequency_dial_mode"),
    "Shifter": ("pitch_mode_index", "pitch_bend_range"),
    "Drum Sampler": ("gain",),
    "CC Control": ("*cc*", "*control*"),
    "Compressor": ROUTING, "Glue Compressor": ROUTING, "Gate": ROUTING, "Multiband Dynamics": ROUTING,
    "Auto Filter": ROUTING, "Vocoder": ROUTING, "Corpus": ROUTING,
    "External Instrument": ROUTING, "External Audio Effect": ROUTING,
    "Instrument Rack": MACROS, "Audio Effect Rack": MACROS, "MIDI Effect Rack": MACROS, "Drum Rack": MACROS,
}
# P: (device, parameter, values to write one after the other); the line shows what Live displays for each.
VALUES = [
    ("Glue Compressor", "Attack", range(7)),
    ("Glue Compressor", "Release", range(7)),
    ("Hybrid Reverb", "Ti Rate", (13, 16, 19)),
    ("Hybrid Reverb", "Vintage", range(5)),
    ("Spectral Time", "Sync Interval", (9,)),
    ("LFO", "Rate", ({"text": "1/4"},)),  # two parameters have this name; which one is written?
    ("Auto Shift", "Root", ({"item": "C#"}, {"item": "C♯"})),
    ("Arpeggiator", "Synced Rate", ({"text": "1/16"},)),
]
NOTES = ["in_note", "out_note", "choke_group"]  # P: of a Drum Rack chain
# P: parameters whose items are listed.
ITEMS = [("Phaser-Flanger", "LFO Stereo Mode"), ("Shifter", "LFO Stereo Mode")]


class ToolFailed(Exception):
    """An MCP tool answered with an error."""


class Stop(Exception):
    """The set is not what this script left behind: change nothing more."""


@dataclass
class Guide:
    slug: str
    group: str
    name: str
    entry: dict  # of catalog/devices.json
    recipes: list = field(default_factory=list)  # [(label, params)]
    procedures: list = field(default_factory=list)  # [(label, ops)]
    renamed: set = field(default_factory=set)  # indexes of parameters whose name follows another parameter's value

    @property
    def track(self):
        return AUDIO if self.group == "audio_effect" else MIDI


# ------------------------------------------------------------------ the guides


def blocks(text, title):
    """[(label, JSON)] of the json blocks in one `## ` section; the label starts the paragraph before the block."""
    body = text.partition(f"\n## {title}\n")[2].partition("\n## ")[0]
    out = []
    for block in BLOCK.finditer(body):
        paragraph = body[:block.start()].strip().rpartition("\n\n")[2]
        out.append((paragraph.split("\n")[0].split(". ")[0], json.loads(block[1])))
    return out


def table_rows(text, title):
    """The cells of the table rows in one `## ` section, without the header."""
    body = text.partition(f"\n## {title}\n")[2].partition("\n## ")[0]
    rows = [line.strip() for line in body.splitlines() if line.strip().startswith("|")]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows[2:]]  # skip header, separator


def indexes_in(text):
    """Parameter indexes written as `인덱스 36`, `인덱스 29, 36` or `인덱스 1~5`."""
    found = set()
    for group in re.findall(r"인덱스 (\d+(?:(?:~|, )\d+)*)", text):
        for part in group.split(", "):
            low, _, high = part.partition("~")
            found |= set(range(int(low), int(high or low) + 1))
    return found


def renamed_indexes(text, parameters):
    """Indexes the table gives for a name the device has only once: that name changes with another parameter.

    (A name the device has more than once gets indexes as well, but it stays the same.)
    """
    names = [p["name"] for p in parameters]
    return {i for cells in table_rows(text, "기능 → 파라미터") for i in indexes_in(" | ".join(cells))
            if i < len(names) and names.count(names[i]) == 1}


def load_guides():
    devices = json.loads(DEVICES.read_text(encoding="utf-8"))["devices"]
    out = []
    for row in guides.parse_index((SKILL / guides.INDEX_FILE).read_text(encoding="utf-8")):
        if row.kind not in ("live", "m4l"):
            continue
        text = (SKILL / guides.FOLDERS[row.group] / f"{row.slug}.md").read_text(encoding="utf-8")
        entry = devices[row.name]
        out.append(Guide(row.slug, row.group, row.name, entry, blocks(text, "레시피"), blocks(text, "절차"),
                         renamed_indexes(text, entry["parameters"])))
    return out


def on_track(ops, track):
    """A procedure's ops moved from the guide's example track 0 to `track`; tracks it creates get the prefix.

    Anything else that names a place in the set is refused, so no procedure can reach the user's tracks.
    """
    out = copy.deepcopy(ops)
    for op in out:
        params = op["params"]
        if op["tool"] == "set_track_routing":  # a monitored input would also put the microphone on the speakers
            raise ValueError("set_track_routing: the names differ from computer to computer")
        for key in ("track", "device", "chain"):
            value = params.get(key)
            if value is None or isinstance(value, str) and REF.match(value):
                continue
            if key == "track" and type(value) is int and value == 0:
                params[key] = track
            elif isinstance(value, str) and SET_TRACK.match(value):
                params[key] = SET_TRACK.sub(track, value)
            else:
                raise ValueError(f"{op['tool']} {key}={value!r} is not on the example track 0")
        if op["tool"] == "create_track":
            params["name"] = PREFIX + params["name"]
    return out


# ------------------------------------------------------------------ asked and read values


def number(text):
    """The number in a display text: kHz and s count as Hz and ms, 25L as -25, 1/4 as 0.25. None without one."""
    text = text.strip()
    if text.upper() == "C":
        return 0.0
    if "inf" in text.lower():
        return -math.inf if "-" in text else math.inf
    fraction = re.match(r"^(-?[\d.]+)\s*/\s*([\d.]+)", text)
    if fraction and float(fraction[2]):
        return float(fraction[1]) / float(fraction[2])
    match = re.search(r"(-?(?:\d+\.?\d*|\.\d+))\s*([a-z%]*)", text, re.I)
    if not match:
        return None
    return float(match[1]) * scale(match[2]) * (-1 if match[2].lower() == "l" else 1)


def scale(unit):
    unit = unit.lower()
    return 1000.0 if unit.startswith("k") or unit in ("s", "sec") else 1.0


def last_digit(text):
    """What one step of a display's last digit is worth: 1.02 kHz -> 10."""
    unit = re.search(r"[\d.]\s*([a-z%]+)", text, re.I)
    decimals = DECIMALS.search(text)
    return scale(unit[1] if unit else "") * 10.0 ** -(len(decimals[1]) if decimals else 0)


def plain(text):
    return " ".join(str(text).split()).casefold()


def same_display(asked, shown):
    if plain(asked) == plain(shown):
        return True
    a, b = number(asked), number(shown)
    if a is None or b is None:
        return False
    return a == b or abs(a - b) <= max(0.02 * abs(a), 0.51 * last_digit(shown))  # Live rounds what it shows


def problem(spec, got, parameter):
    """Why a value that was read back is not the one that was asked for; "" when it is."""
    low, high, raw = parameter["min"], parameter["max"], got["value"]
    form, arg = next(iter(spec.items())) if isinstance(spec, dict) else ("raw", spec)
    if form == "item":
        ok = raw == low + parameter["items"].index(arg) and plain(arg) == plain(got["text"])
    elif form == "text" and parameter["quantized"]:
        ok = plain(got["text"]).startswith(plain(arg)) or same_display(arg, got["text"])
    elif form in ("text", "db"):
        ok = same_display(arg if form == "text" else f"{arg} dB", got["text"])
    else:
        if form == "norm":
            arg = low + arg * (high - low)
        elif form == "default":
            arg = parameter["default"]
        elif isinstance(arg, bool):
            arg = high if arg else low
        ok = abs(raw - arg) <= 0.005 * (high - low)
        if not ok and high - low > 2 and raw == round(raw):  # Live keeps whole steps of this one
            ok = abs(raw - arg) <= 0.5
    return "" if ok else f"asked {json.dumps(spec, ensure_ascii=False)}, reads {got['value']} ({got['text']})"


def expected_index(names, key):
    return int(key) if key.isdigit() else names.index(key) if key in names else None


def device_name(ops, ref):
    """The catalog name of the device that "$N.path" stands for."""
    params = ops[int(REF.match(ref)[1])]["params"]
    return params["name"]


# ------------------------------------------------------------------ talking to Live


class Smoke:
    def __init__(self, client, catalog, renamed):
        self.client = client
        self.catalog = catalog
        self.renamed = renamed  # {device name: indexes}, Guide.renamed
        self.tracks = {}  # name -> path of the two temporary tracks
        self.results = []

    async def tool(self, tool_name, /, **args):
        result = await self.client.call_tool(tool_name, args)
        if result.is_error:
            raise ToolFailed(" ".join(getattr(c, "text", "") for c in result.content))
        return result.structured_content

    def say(self, status, name, evidence):
        # An error can list what is available: for a routing, the names of the set's tracks and of the audio device.
        evidence = re.sub(r"available: .*", "available: (left out)", str(evidence).replace(str(Path.home()), "~"))
        self.results.append({"status": status, "name": name, "evidence": evidence})
        print(f"[{status}] {name} — {evidence}", flush=True)

    def check(self, name, ok, evidence=""):
        self.say("pass" if ok else "fail", name, evidence)
        return ok

    def info(self, name, evidence):
        self.say("info", name, evidence)

    async def step(self, name, fn, soft=False):
        """Run one step; an error ends this step only. soft: a tool error is a finding ([info]), not a failure."""
        try:
            return await fn()
        except Stop:
            raise
        except ToolFailed as e:
            self.say("info" if soft else "fail", name, f"refused: {e}" if soft else e)
        except Exception as e:  # noqa: BLE001
            self.check(name, False, f"{type(e).__name__}: {e}")

    async def all_tracks(self):
        """[(name, path)] of the tracks, then the return tracks (get_session_overview stops at 64)."""
        out = []
        for prop in ("tracks", "return_tracks"):
            items = (await self.tool("lom_children", path="live_set", prop=prop, limit=512))["items"]
            out += [(item["name"], item["path"]) for item in items]
        return out

    async def devices(self, track_name):
        """The devices on a temporary track. Paths are indexes: never touch a track that is not ours any more."""
        path = self.tracks[track_name]
        track = await self.tool("get_track", track=path)
        if track["name"] != track_name:
            raise Stop(f"{path} is no longer {track_name} (was a track added or moved?)")
        return track["devices"]

    async def clear(self, track_name):
        """Take off everything, also a load that landed after we stopped waiting for it."""
        for device in reversed(await self.devices(track_name)):
            await self.tool("delete_device", device=device["path"])

    async def load(self, name, track_name):
        """A fresh device, alone on its temporary track, as get_device shows it."""
        entry, track = self.catalog[name], self.tracks[track_name]
        await self.clear(track_name)
        if entry["via"] != LOADED_BY_BROWSER:
            return await self.settled(await self.tool("insert_device", track=track, name=name), entry)
        item, device = entry["browser"], None
        try:
            device = (await self.tool("load_browser_item", uri=item["uri"], root=item["root"],
                                      name_path=item["name_path"], track=track))["loaded"]
        except ToolFailed as e:
            if not any(mark in str(e) for mark in TIMEOUTS):
                raise
        waited = 0.0
        while device is None:
            if waited >= LOAD_WAIT:
                raise RuntimeError(f"load_browser_item added no device in {LOAD_WAIT:.0f} s")
            await anyio.sleep(POLL)
            waited += POLL
            found = await self.devices(track_name)
            device = await self.tool("get_device", device=found[0]["path"]) if found else None
        return await self.settled(device, entry)

    async def settled(self, device, entry):
        """The device read again and again until it has all of its parameters or stops changing."""
        for _ in range(SETTLE_READS):
            if len(device["params"]) == len(entry["parameters"]):
                break
            await anyio.sleep(POLL)
            before = len(device["params"])
            device = await self.tool("get_device", device=device["path"])
            if len(device["params"]) == before > 1:
                break
        return device

    async def values(self, path, names):
        """{property: value} of the ones this object has: lom_get refuses the whole call for one it does not have."""
        has = {p["name"] for p in (await self.tool("lom_describe", path=path))["props"]}
        found = [name for name in names if name in has]
        out = (await self.tool("lom_get", path=path, props=found))["props"] if found else {}
        return out | {name: "(no such property)" for name in names if name not in has}

    async def wrong(self, name, device, params, written):
        """Problems of one set_device: the parameter that was written, then its value."""
        parameters = self.catalog[name]["parameters"]
        names = [p["name"] for p in parameters]
        out = []
        if len(written) != len(params):
            return [f"{len(params)} values asked, {len(written)} written"]
        for (key, spec), got in zip(params.items(), written):
            index = expected_index(names, key)
            same_name = got["name"] == names[index] or index in self.renamed.get(name, ())
            if got["i"] != index or not same_name:
                out.append(f"{key!r} went to {got['i']} {got['name']!r}, not {index}")
                continue
            bad = problem(spec, got, parameters[index])
            if bad:  # Live can apply a value, or a limit from another parameter, a moment later
                await anyio.sleep(SECOND_LOOK)
                got = (await self.tool("get_device", device=device, names=[index]))["detail"][0]
                bad = problem(spec, got, parameters[index])
            if bad:
                out.append(f"{key!r} {bad}")
        return out


# ------------------------------------------------------------------ D: one guide


async def document(s, guide):
    async def loads():
        device = await s.load(guide.name, guide.track)
        s.check(f"D1 {guide.slug}", device.get("guide") == guide.slug,
                f"{guide.entry['via']}: name={device['name']!r} class_name={device['class_name']} "
                f"class_display_name={device['class_display_name']!r} guide={device.get('guide')}")
        live, known = [p[1] for p in device["params"]], [p["name"] for p in guide.entry["parameters"]]
        odd = [(i, a, b) for i, (a, b) in enumerate(zip(live, known)) if a != b]
        s.check(f"D2 {guide.slug}", live == known, f"{len(live)} parameters" if live == known else
                f"Live has {len(live)}, the catalog {len(known)}; (index, Live, catalog) {odd[:5]}")
        return device

    first = await s.step(f"D1 {guide.slug}", loads)
    for n, (label, params) in enumerate(guide.recipes, 1):
        name = f"D3 {guide.slug} {n} ({label})"

        async def recipe(device):
            device = device or await s.load(guide.name, guide.track)
            written = (await s.tool("set_device", device=device["path"], params=params))["set"]
            wrong = await s.wrong(guide.name, device["path"], params, written)
            s.check(name, not wrong, "; ".join(wrong) or ", ".join(f"{g['name']}={g['text']}" for g in written))

        await s.step(name, partial(recipe, first if n == 1 else None))


# ------------------------------------------------------------------ R: the procedures of a rack or external device


async def find_kit(s, params):
    """The same item in this Live's browser: a drum kit's uri is not the same on every machine."""
    name = params["name_path"][-1]
    items = (await s.tool("browser_search", query=Path(name).stem, roots=[params["root"]], limit=50))["items"]
    return next((i for i in items if i["name"] == name), None)


async def op_problems(s, ops, op, result):
    params, out = op["params"], []
    if op["tool"] in ("insert_device", "insert_chain"):
        # Live's own name for a device: External Instrument is loaded as "Ext. Instrument".
        name = params["name"] if op["tool"] == "insert_chain" else s.catalog[params["name"]]["name"]
        if result["name"] != name:
            out.append(f"name is {result['name']!r}, not {name!r}")
    elif op["tool"] == "set_device":
        out += await s.wrong(device_name(ops, params["device"]), result["path"], params["params"], result["set"])
    elif op["tool"] == "set_chain":
        if "volume_db" in params and not same_display(f"{params['volume_db']} dB", result["vol"]["text"]):
            out.append(f"volume_db {params['volume_db']} reads {result['vol']['text']}")
        if "pan" in params and abs(params["pan"] - result["pan"]["value"]) > 0.01:
            out.append(f"pan {params['pan']} reads {result['pan']['value']}")
    elif op["tool"] == "load_browser_item" and not result["loaded"]:
        out.append("no device in the result (pending)")
    elif op["tool"] == "move_device" and not result["devices"]:
        out.append("the chain is empty after the move")
    elif op["tool"] == "get_device" and params.get("pads") and not result.get("pads"):
        out.append("no pads")
    return [f"{op['tool']}: {x}" for x in out]


async def show_racks(s, name, tracks, added):
    """What the chains of the racks on these tracks hold; added: the names of the chains the procedure made."""
    for track in tracks:
        for device in (await s.tool("get_track", track=track))["devices"]:
            if device["class_name"] not in RACKS:
                continue
            rack = await s.tool("get_device", device=device["path"], pads=True)
            held = [f"{c['name']}: {c['devices']}" for c in rack["chains"]]
            evidence = (f"{len(held)} chains {held[:4]}; chain_guides "
                        f"{[g['guide'] for g in rack.get('chain_guides', [])]}")
            if rack.get("pads"):
                evidence += f"; notes of the first pads {[p['note'] for p in rack['pads'][:4]]}"
            if added:
                full = {c["name"] for c in rack["chains"] if c["devices"]}
                s.check(f"{name}: read back", set(added) <= full, evidence)
            else:
                s.info(f"{name}: read back", evidence)


async def structure(s, guide):
    base = s.tracks[guide.track]
    kit = True  # the Drum Rack guide loads a kit first and goes on with it
    for n, (label, ops) in enumerate(guide.procedures, 1):
        name = f"R {guide.slug} {n} ({label})"

        async def procedure():
            nonlocal kit
            todo = on_track(ops, base)
            tools = [op["tool"] for op in todo]
            goes_on = guide.slug == "drum-rack" and n > 1
            if not goes_on:
                await s.clear(guide.track)
            elif not (kit and await s.devices(guide.track)):
                s.info(name, "not run: the kit of the first procedure is not there")
                return
            if "move_device" in tools:
                await s.tool("insert_device", track=base, name=SPARE[guide.group])
            for op in todo:
                if op["tool"] == LOADED_BY_BROWSER:
                    item = await find_kit(s, op["params"])
                    if item is None:
                        kit = False
                        s.info(name, f"not run: {op['params']['name_path'][-1]} is not in this Live's browser")
                        return
                    op["params"] |= {"uri": item["uri"], "name_path": item["path"]}
            results = (await s.tool("batch", ops=todo))["results"]
            wrong, made = [], []
            for op, r in zip(todo, results):
                if not r.get("ok"):
                    wrong.append(f"{op['tool']}: {(r.get('error') or {}).get('message', 'skipped')}")
                    continue
                if op["tool"] == "create_track":
                    made.append(r["result"]["path"])
                wrong += await op_problems(s, todo, op, r["result"])
            s.check(name, not wrong, "; ".join(wrong) or f"{len(todo)} ops: {', '.join(tools)}")
            await show_racks(s, name, [base, *made], [op["params"]["name"] for op in todo if op["tool"] == "insert_chain"])

        await s.step(name, procedure)
        await delete_tracks(s, keep=set(s.tracks))


# ------------------------------------------------------------------ P: what only Live can tell


async def probes(s, chosen):
    for guide in chosen:
        if guide.name not in DESCRIBE:
            continue
        name = f"P properties of {guide.slug}"

        async def describe():
            device = await s.load(guide.name, guide.track)
            props = [p["name"] for p in (await s.tool("lom_describe", path=device["path"]))["props"]]
            hits = {w: [p for p in props if fnmatch(p, w)] for w in DESCRIBE[guide.name]}
            s.info(name, f"found {sorted({p for h in hits.values() for p in h})}; not found "
                         f"{[w for w, h in hits.items() if not h]}; all: {' '.join(props)}")

        await s.step(name, describe, soft=True)

    by_name = {guide.name: guide for guide in chosen}
    for device_name_, key, specs in VALUES:
        if device_name_ not in by_name:
            continue
        guide, name = by_name[device_name_], f"P {by_name[device_name_].slug} {key}"

        async def values():
            path, shown = (await s.load(guide.name, guide.track))["path"], []
            for spec in specs:
                asked = json.dumps(spec, ensure_ascii=False)
                try:
                    got = (await s.tool("set_device", device=path, params={key: spec}))["set"][0]
                    shown.append(f"{asked} -> {got['i']} {got['name']} = {got['value']} ({got['text']})")
                except ToolFailed as e:
                    shown.append(f"{asked} -> refused: {e}")
            s.info(name, "; ".join(shown))

        await s.step(name, values, soft=True)

    for device_name_, key in ITEMS:
        if device_name_ not in by_name:
            continue
        guide, name = by_name[device_name_], f"P {by_name[device_name_].slug} {key} items"

        async def items():
            path = (await s.load(guide.name, guide.track))["path"]
            detail = (await s.tool("get_device", device=path, names=[key]))["detail"][0]
            s.info(name, f"{detail.get('items')}, at first {detail['text']!r}")

        await s.step(name, items, soft=True)

    if "Roar" in by_name:
        async def roar_routing():
            path = (await s.load("Roar", AUDIO))["path"]
            s.info("P roar routing when it is loaded", await s.values(path, ["routing_mode_index", "routing_mode_list"]))

        await s.step("P roar routing when it is loaded", roar_routing, soft=True)


async def chain_probes(s, by_name):
    """Racks that start empty. Each line stands for itself, so what one call refuses does not hide the next."""
    async def attempt(name, tool_name, show, /, **args):
        try:
            result = await s.tool(tool_name, **args)
        except ToolFailed as e:
            s.info(name, f"refused: {e}")
            return None
        s.info(name, show(result))
        return result

    if "MIDI Effect Rack" in by_name:
        async def midi_chain():
            rack = (await s.load("MIDI Effect Rack", MIDI))["path"]
            chain = (await s.tool("insert_chain", device=rack, name="A"))["path"]
            await attempt("P MIDI chain volume_db", "set_chain", lambda r: {k: r.get(k) for k in ("vol", "pan", "mute")},
                          chain=chain, volume_db=-6)

        await s.step("P MIDI chain volume_db", midi_chain, soft=True)

    if "Drum Rack" in by_name:
        async def empty_drum_rack():
            rack = (await s.load("Drum Rack", MIDI))["path"]
            chain = await attempt("P empty Drum Rack insert_chain", "insert_chain",
                                  lambda r: {k: r.get(k) for k in ("path", "name", "devices")}, device=rack, name="A")
            if chain is None:
                return
            path = chain["path"]
            await attempt("P Drum Rack chain properties", "lom_describe", lambda r: " ".join(
                f"{p['name']}{'(rw)' if p['settable'] else ''}" for p in r["props"]), path=path)
            s.info("P Drum Rack chain notes", await s.values(path, NOTES))
            simpler = await attempt("P Drum Rack chain: Simpler", "insert_device", lambda r: r["path"],
                                    chain=path, name="Simpler")
            if simpler and WAV.is_file():
                await attempt("P Drum Rack chain: simpler_set_sample", "simpler_set_sample",
                              lambda r: f"sample set: {bool((r.get('sample') or {}).get('file_path'))}",
                              device=simpler["path"], path=str(WAV))
            elif simpler:
                s.info("P Drum Rack chain: simpler_set_sample", "not run: no probe wav (smoke_ext.py makes one)")
            second = await attempt("P Drum Rack second chain", "insert_chain", lambda r: r["path"], device=rack, name="B")
            if second:
                await attempt("P Drum Rack second chain: Drum Sampler", "insert_device", lambda r: r["path"],
                              chain=second["path"], name="Drum Sampler")
                s.info("P Drum Rack second chain notes", await s.values(second["path"], NOTES))
            await attempt("P Drum Rack pads", "get_device", lambda r: [(p["note"], p["name"]) for p in r["pads"]],
                          device=rack, pads=True)

        await s.step("P empty Drum Rack", empty_drum_rack, soft=True)


# ------------------------------------------------------------------ the run


async def delete_tracks(s, keep=()):
    """Delete the tracks this script made, one at a time: the paths are indexes. Live puts a letter before the name
    of a return track, so the prefix can be anywhere in it."""
    tried = set()
    while True:
        ours = [(name, path) for name, path in await s.all_tracks()
                if PREFIX in name and name not in keep and (name, path) not in tried]
        if not ours:
            return
        tried.add(ours[-1])
        try:
            await s.tool("delete_track", track=ours[-1][1])
        except ToolFailed as e:
            s.check(f"delete {ours[-1][0]}", False, f"delete it by hand: {e}")


async def run(s, chosen, with_structure):
    for kind, name in (("midi", MIDI), ("audio", AUDIO)):
        s.tracks[name] = (await s.tool("create_track", kind=kind, name=name))["path"]
    for guide in chosen:
        await document(s, guide)
        if with_structure:
            await structure(s, guide)
    await probes(s, chosen)
    if with_structure:
        await chain_probes(s, {guide.name for guide in chosen})


async def smoke(args, server=None):
    """The exit code. It is returned, not raised: SystemExit inside the client's task group becomes a group."""
    all_guides = load_guides()
    only = {slug.strip() for slug in args.only.split(",")} if args.only else None
    unknown = (only or set()) - {g.slug for g in all_guides}
    if unknown:
        print(f"no guide {sorted(unknown)}", file=sys.stderr)
        return 2
    chosen = [g for g in all_guides if only is None or g.slug in only]
    async with Client(server or create_server()) as client:
        s = Smoke(client, json.loads(DEVICES.read_text(encoding="utf-8"))["devices"],
                  {g.name: g.renamed for g in all_guides})
        try:
            hello = await s.tool("bridge_status")
            before = await s.all_tracks()
        except ToolFailed as e:
            print(f"could not read the set: {e}", file=sys.stderr)
            return 2
        print(f"bridge {hello.get('bridge_version')} on Live {hello.get('live_version')}; the set has {len(before)} "
              f"tracks and returns; {len(chosen)} guides, {sum(len(g.recipes) for g in chosen)} recipes")
        if any(PREFIX in name for name, _ in before):
            print(f"the set already has tracks named {PREFIX}*; delete them first", file=sys.stderr)
            return 2
        question = "Run on this set? Temporary tracks are created and deleted. Use an empty set. [y/N] "
        if not args.yes and input(question).lower() != "y":
            return 1
        started = time.monotonic()
        stopped = None
        try:
            await run(s, chosen, not args.skip_structure)
        except (Stop, ToolFailed) as e:
            stopped = e
            s.check("run", False, f"stopped: {e}")
        finally:
            with anyio.CancelScope(shield=True):  # also after Ctrl-C
                await delete_tracks(s)
                after = await s.all_tracks()
                s.check("the set's tracks are as before", after == before, f"{len(before)} before, {len(after)} after")
    counts = {k: sum(r["status"] == k for r in s.results) for k in ("pass", "fail", "info")}
    if only is None and not args.skip_structure and stopped is None:
        OUT.write_text(json.dumps({
            "live_version": hello.get("live_version"), "bridge_version": hello.get("bridge_version"),
            "run_at": datetime.datetime.now().isoformat(timespec="seconds"), "counts": counts, "results": s.results,
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"\nwritten: {OUT.relative_to(ROOT) if OUT.is_relative_to(ROOT) else OUT}")
    failed = [r["name"] for r in s.results if r["status"] == "fail"]
    if failed:
        print("\nfailed:\n  " + "\n  ".join(failed))
    print(f"\n{counts['pass']} passed, {counts['fail']} failed, {counts['info']} info "
          f"in {time.monotonic() - started:.0f} s")
    print("Close the set without saving: Live's undo history now holds these changes.")
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--yes", action="store_true", help="skip the empty-set confirmation")
    parser.add_argument("--only", metavar="SLUG,...", help="only these guides, e.g. eq-eight,lfo")
    parser.add_argument("--skip-structure", action="store_true", help="leave out the rack and external procedures")
    return anyio.run(partial(smoke, parser.parse_args(argv)))


if __name__ == "__main__":
    sys.exit(main())
