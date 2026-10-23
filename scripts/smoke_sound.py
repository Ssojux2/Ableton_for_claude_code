# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Phase 3 smoke test: devices, browser, mixer, routing, automation (bridge >= 0.3.0, empty set).

    uv run --python 3.11 scripts/smoke_sound.py

Every step is a separate request. [info] lines record behaviour that docs/design/phase-3.md marks
unverified; they do not fail the run. Temporary objects are named CC_SOUND_* and removed at the end.
"""

import sys
import time
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

PREFIX = "CC_SOUND_"
PAUSE = 0.3
WAV = Path.home() / ".config/ableton-cc/probe/probe_tone.wav"


class Smoke:
    def __init__(self, client):
        self.c = client
        self.results = []

    def call(self, method, params=None, timeout=30.0):
        return self.c.call(method, params or {}, timeout=timeout)

    def check(self, name, ok, evidence=""):
        status = "pass" if ok else "fail"
        self.results.append((status, name, evidence))
        print(f"[{status}] {name} — {evidence}", flush=True)
        return ok

    def info(self, name, evidence):
        self.results.append(("info", name, evidence))
        print(f"[info] {name} — {evidence}", flush=True)

    def step(self, name, fn):
        try:
            fn()
        except BridgeError as e:
            detail = e.data.get("message") if isinstance(e.data, dict) else ""
            self.check(name, False, f"BridgeError {e.code}: {e.message} {detail or ''}".strip())
        except Exception as e:  # noqa: BLE001
            self.check(name, False, f"{type(e).__name__}: {e}")

    def expect_invalid(self, name, method, params, fragment=""):
        try:
            self.call(method, params)
        except BridgeError as e:
            return self.check(name, e.code == -32602 and fragment in e.message, f"{e.code}: {e.message}")
        return self.check(name, False, "call succeeded")

    def track_names(self):
        return [t["name"] for t in self.call("session.overview", {"include_clips": False})["tracks"]]


def ensure_wav():
    if WAV.exists():
        return WAV
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from probe_live import ensure_wav as make
    return make(WAV)


def run(s, st):
    def baseline():
        hello = s.call("ping")
        st["tracks0"] = hello["tracks"]
        ov = s.call("session.overview", {"include_clips": False})
        st["returns0"] = ov["counts"]["returns"]
        st["scenes0"] = ov["counts"]["scenes"]
        st["state0"] = s.call("session.get")
        mode = s.call("bridge.undo_mode")["mode"]
        version = st["bridge_version"]
        s.check("1 baseline: bridge 0.3.0, deferred_end", version.startswith("0.3") and mode == "deferred_end",
                f"bridge={version} undo_mode={mode} tracks={st['tracks0']} returns={st['returns0']}")

    def operator():
        t = s.call("tracks.create", {"kind": "midi", "name": PREFIX + "SYN"})
        st["syn"], st["syn_path"] = t["index"], t["path"]
        dev = s.call("devices.insert", {"track": st["syn_path"], "name": "Operator"})
        st["op"] = dev["path"]
        got = s.call("devices.get", {"device": st["op"]})
        s.info("2 Device.type value", repr(got.get("type")))
        s.check("2 insert Operator + devices.get shape", got["params"][0][1] == "Device On" and len(got["params"]) >= 30
                and got["on"] is True, f"class={got.get('class_name')} params={len(got['params'])} on={got['on']}")

    def set_params():
        r = s.call("devices.set", {"device": st["op"], "params": {"volume": {"db": -12}}})
        text = r["set"][0]["text"]
        s.check("3a set Volume by db", "-12" in text, f"text={text}")
        s.call("devices.set", {"device": st["op"], "params": {"VOLUME": {"default": True}}})
        off = s.call("devices.set", {"device": st["op"], "on": False})
        s.call("devices.set", {"device": st["op"], "on": True})
        s.check("3b on=false toggles Device On", off["on"] is False, f"on={off['on']}")
        s.expect_invalid("3c ambiguous key rejected", "devices.set",
                         {"device": st["op"], "params": {"a": 0.5}}, "ambiguous")
        s.expect_invalid("3d unknown key rejected", "devices.set",
                         {"device": st["op"], "params": {"zzzz qqqq": 0.5}}, "no parameter")
        try:
            r = s.call("devices.set", {"device": st["op"], "params": {"volme": {"default": True}}})
            s.info("3e difflib fuzzy match", f"'volme' resolved to {r['set'][0]['name']}")
        except BridgeError as e:
            s.info("3e difflib fuzzy match", f"not resolved ({e.message}) — difflib missing or cutoff")

    def sound():
        clip = s.call("clips.create_session", {"track": st["syn"], "slot": 0, "length_beats": 4})["path"]
        st["syn_clip"] = clip
        s.call("notes.add", {"clip": clip, "notes": [{"pitch": 60, "start": 0, "duration": 4, "velocity": 110}]})
        s.call("clips.fire", {"slot": clip, "action": "fire"})
        time.sleep(0.6)
        levels = []
        for _ in range(5):
            m = s.call("tracks.meters", {"tracks": [st["syn"]], "returns": False, "master": True})
            levels.append(m["tracks"][0])
            time.sleep(0.1)
        s.call("clips.fire", {"slot": clip, "action": "stop"})
        s.call("session.transport", {"action": "stop"})
        keys_ok = all(k in levels[0] for k in ("l", "r", "level"))
        peak = max(x["level"] for x in levels)
        if keys_ok and peak > 0:
            s.check("4 sound: Operator note shows on the track meter", True, f"peak level={peak}")
        elif keys_ok:
            s.info("4 sound", "no signal (level 0): check Live's audio output; meter keys present")
        else:
            s.check("4 sound: meter keys", False, f"meter entry={levels[0]}")

    def auto_filter():
        dev = s.call("devices.insert", {"track": st["syn_path"], "name": "Auto Filter"})
        st["af"] = dev["path"]
        got = s.call("devices.get", {"device": st["af"], "names": ["Filter Type", "Frequency"]})
        detail = {d["name"]: d for d in got["detail"]}
        ftype = next(d for d in got["detail"] if d.get("quantized"))
        items = ftype.get("items") or []
        s.check("5a quantized param has items", len(items) > 1, f"{ftype['name']} items={items[:6]}")
        r = s.call("devices.set", {"device": st["af"], "params": {ftype["name"]: {"item": items[1]}}})
        s.check("5b set by item name", r["set"][0]["text"] == items[1], f"text={r['set'][0]['text']}")
        s.call("devices.set", {"device": st["af"], "params": {ftype["name"]: {"item": 0}}})
        freq = next(d for d in got["detail"] if not d.get("quantized"))
        r = s.call("devices.set", {"device": st["af"], "params": {freq["name"]: {"norm": 0.5}}})
        mid = (freq["min"] + freq["max"]) / 2
        s.check("5c set by norm", abs(r["set"][0]["value"] - mid) < 1e-3, f"value={r['set'][0]['value']} mid={mid}")
        text = r["set"][0]["text"]
        r2 = s.call("devices.set", {"device": st["af"], "params": {freq["name"]: {"text": text}}})
        rel = abs(r2["set"][0]["value"] - r["set"][0]["value"]) / max(1e-9, freq["max"] - freq["min"])
        s.check("5d text round trip", rel < 0.01, f"text={text} -> value {r2['set'][0]['value']}")
        st["af_names"] = list(detail)

    def rack():
        dev = s.call("devices.insert", {"track": st["syn_path"], "name": "Audio Effect Rack"})
        st["rack"] = dev["path"]
        chain = s.call("devices.insert_chain", {"device": st["rack"], "name": PREFIX + "CHAIN"})
        st["chain"] = chain["path"]
        if chain.get("name") != PREFIX + "CHAIN":
            s.info("6a Chain.name write", f"name after insert_chain={chain.get('name')!r}")
        c = s.call("devices.set_chain", {"chain": st["chain"], "volume_db": -3.0, "mute": True})
        s.check("6b set_chain volume_db/mute", (c.get("vol") or {}).get("text") == "-3.0 dB" and c.get("mute") is True,
                f"vol={c.get('vol')} mute={c.get('mute')}")
        try:
            moved = s.call("devices.move", {"device": st["af"], "chain": st["chain"], "index": 0})
            names = [d["name"] for d in moved["devices"]]
            s.check("6c move_device into a chain", names[:1] == ["Auto Filter"], f"chain devices={names}")
            # Moving Auto Filter out of the track shifts the rack's index: re-read the paths.
            st["chain"] = moved["target"]
            st["rack"] = st["chain"].rsplit(" chains ", 1)[0]
            st["af"] = moved["devices"][0]["path"]
        except BridgeError as e:
            s.info("6c move_device into a chain", f"not supported ({e.message})")
        try:
            u = s.call("devices.insert", {"chain": st["chain"], "name": "Utility"})
            st["chain_utility"] = u["path"]
            s.info("6d Chain.insert_device", f"works: {u['path']}")
        except BridgeError as e:
            s.info("6d Chain.insert_device", f"not available ({e.message})")

    def delete():
        if "chain_utility" in st:
            r = s.call("devices.delete", {"device": st["chain_utility"]})
            s.info("7a delete device inside a chain", f"{r}")
        before = len(s.call("tracks.get", {"track": st["syn"]})["devices"])
        s.call("devices.delete", {"device": st["rack"]})
        after = len(s.call("tracks.get", {"track": st["syn"]})["devices"])
        s.check("7b delete rack", after == before - 1, f"devices {before} -> {after}")

    def browser():
        lst = s.call("browser.list", {"root": "audio_effects", "depth": 1})
        names = [i["name"] for i in lst["items"]]
        s.check("8a browser.list audio_effects", "Utility" in names, f"{len(names)} items in {lst.get('ms')} ms")
        found = s.call("browser.find", {"name": "Utility", "roots": ["audio_effects"]})
        util = next((i for i in found["items"] if i["name"] == "Utility"), None)
        s.check("8b browser.find Utility", util is not None and util["uri"] == "query:AudioFx#Utility",
                f"uri={util and util['uri']} visited={found.get('visited')}")
        s.call("session.set", {"selected_track": 0})
        before_sel = s.call("session.get")["selected"]["track"]
        loaded = s.call("browser.load", {"uri": util["uri"], "root": util["root"], "name_path": util["path"],
                                         "track": st["syn_path"], "device_index": 1})
        devices = s.call("tracks.get", {"track": st["syn"]})["devices"]
        selected = s.call("session.get")["selected"]["track"]
        s.check("8c browser.load Utility at index 1 + selection restored",
                (loaded.get("loaded") or {}).get("class_name") == "StereoGain" and devices[1]["class_name"] == "StereoGain"
                and loaded.get("selected_restored") is True and selected == before_sel,
                f"loaded={(loaded.get('loaded') or {}).get('class_name')} devices={[d['class_name'] for d in devices]}")
        el = s.call("browser.find", {"name": "Electric", "roots": ["instruments"]})
        electric = next((i for i in el["items"] if i["name"] == "Electric"), None)
        if electric:
            t0 = time.monotonic()
            r = s.call("browser.load", {"uri": electric["uri"], "root": electric["root"],
                                        "name_path": electric["path"], "track": st["syn_path"]})
            s.info("8d load instrument onto a track with an instrument",
                   f"replaced={r.get('replaced')} devices {r.get('devices_before')}->{r.get('devices_after')} "
                   f"{int((time.monotonic() - t0) * 1000)} ms")
        else:
            s.info("8d load Electric", "not found under instruments")
        drums = s.call("browser.list", {"root": "drums", "depth": 2, "time_budget": 2.0})
        s.info("8e browser.list drums depth 2", f"items={len(drums['items'])} pending={len(drums['pending'])} "
                                                f"ms={drums.get('ms')}")
        st["util_item"] = util

    def undo_join():
        before = s.track_names()
        util = st["util_item"]
        s.call("batch", {"ops": [
            {"method": "tracks.create", "params": {"kind": "midi", "name": PREFIX + "B"}},
            {"method": "browser.load", "params": {"uri": util["uri"], "root": util["root"], "name_path": util["path"],
                                                  "track": "$0.path"}},
        ]})
        time.sleep(PAUSE)
        s.call("session.transport", {"action": "undo"})
        time.sleep(PAUSE)
        after = s.track_names()
        if after == before:
            s.check("9 browser.load joins the batch undo step", True, "one undo removed track + loaded device")
        else:
            s.info("9 browser.load undo", f"load split the step: after undo {after[len(before):]} remain")

    def drums():
        t = s.call("tracks.create", {"kind": "midi", "name": PREFIX + "DR"})
        st["dr"], st["dr_path"] = t["index"], t["path"]
        rack = s.call("devices.insert", {"track": st["dr_path"], "name": "Drum Rack"})
        got = s.call("devices.get", {"device": rack["path"], "pads": True})
        s.check("10a empty Drum Rack has no filled pads", got.get("pads") == [], f"pads={got.get('pads')}")
        try:
            desc = s.call("lom.describe", {"path": rack["path"] + " drum_pads 36"})
            s.info("10b DrumPad members", ", ".join(p["name"] for p in desc["props"]))
        except BridgeError as e:
            s.info("10b DrumPad members", f"lom.describe failed: {e.message}")
        kits = s.call("browser.find", {"name": "Kit", "roots": ["drums"], "limit": 10})
        kit = next((i for i in kits["items"] if i["uri"].endswith(".adg") or i.get("kind") == "rack"), None)
        if kit is None:
            s.info("10c drum kit load", "no .adg kit found under drums")
            return
        s.call("devices.delete", {"device": rack["path"]})
        r = s.call("browser.load", {"uri": kit["uri"], "root": kit["root"], "name_path": kit["path"],
                                    "track": st["dr_path"]})
        loaded = r.get("loaded") or {}
        pads = s.call("devices.get", {"device": loaded["path"], "pads": True}).get("pads") if loaded else None
        s.check("10c load a drum kit (.adg) with filled pads", bool(pads), f"kit={kit['name']} pads={len(pads or [])}")

    def simpler():
        t = s.call("tracks.create", {"kind": "midi", "name": PREFIX + "SMP"})
        dev = s.call("devices.insert", {"track": t["path"], "name": "Simpler", "index": -1})
        r = s.call("devices.simpler_sample", {"device": dev["path"], "path": str(ensure_wav())})
        s.check("11a Simpler sample", str((r.get("sample") or {}).get("file_path", "")).endswith("probe_tone.wav"),
                f"sample={r.get('sample')}")
        try:
            r = s.call("devices.simpler_sample", {"device": dev["path"], "path": str(WAV), "playback_mode": 1})
            s.info("11b playback_mode", f"after setting 1: {r.get('playback_mode')}")
        except BridgeError as e:
            s.info("11b playback_mode", f"not writable ({e.message})")

    def returns():
        ret = s.call("tracks.create", {"kind": "return", "name": PREFIX + "RET"})
        st["ret_path"] = ret["path"]
        rev = s.call("devices.insert", {"track": ret["path"], "name": "Reverb"})
        devices = s.call("tracks.get", {"track": ret["path"]})["devices"]
        s.check("12a Reverb on a return track", len(devices) == 1, f"class={rev.get('class_name')}")
        t = s.call("tracks.set", {"track": st["syn"], "sends_db": {PREFIX + "RET": -12.0}})
        send = next(x for x in t["sends"] if (x["name"] or "").endswith(PREFIX + "RET"))
        s.check("12b sends_db by return name", send["text"] == "-12.0 dB", f"send={send}")
        s.call("tracks.set", {"track": st["syn"], "sends": {str(send["i"]): 0.0}})
        try:
            t = s.call("tracks.set", {"track": st["syn"], "crossfade_assign": "A"})
            s.call("tracks.set", {"track": st["syn"], "crossfade_assign": "none"})
            s.info("12c crossfade_assign", "writable")
        except BridgeError as e:
            s.info("12c crossfade_assign", f"not writable ({e.message})")

    def routing():
        r = s.call("tracks.routing", {"track": st["syn"]})
        types = r["output"]["types"]
        main = r["output"]["type"]["name"]
        s.check("13a routing lists output types + monitor", main in types and r.get("monitor") in ("in", "auto", "off"),
                f"output={main} types={types} monitor={r.get('monitor')}")
        if "Sends Only" in types:
            r2 = s.call("tracks.set_routing", {"track": st["syn"], "output_type": "Sends Only"})
            s.call("tracks.set_routing", {"track": st["syn"], "output_type": main})
            s.check("13b set output type", r2["output"]["type"]["name"] == "Sends Only", f"{r2['output']['type']}")
        else:
            s.info("13b set output type", "no 'Sends Only' option")
        m = s.call("tracks.set_routing", {"track": st["syn"], "monitor": "in"})
        s.call("tracks.set_routing", {"track": st["syn"], "monitor": r.get("monitor") or "auto"})
        s.check("13c monitor", m.get("monitor") == "in", f"monitor={m.get('monitor')}")
        s.expect_invalid("13d unknown routing name rejected", "tracks.set_routing",
                         {"track": st["syn"], "output_type": "zzz-no-such-output"})

    def mixer():
        m = s.call("session.mixer")
        syn = next((t for t in m["tracks"] if t["name"] == PREFIX + "SYN"), None)
        keys = {"vol", "vol_raw", "pan", "sends", "out", "devices"}
        import json
        size = len(json.dumps(m))
        s.check("14 session.mixer shape", syn is not None and keys <= set(syn)
                and any(n.endswith(PREFIX + "RET") for n in m["return_names"])
                and size < 8192, f"keys={sorted(syn or {})} size={size}")

    def automation():
        clip = st["syn_clip"]
        param = "Frequency" if "Frequency" in st.get("af_names", []) else st["af_names"][-1]
        # Step 7 deleted the rack that held the first Auto Filter, so insert a fresh one.
        af = s.call("devices.insert", {"track": st["syn_path"], "name": "Auto Filter"})["path"]
        if True:
            s.call("automation.set", {"clip": clip, "device": af, "param": param, "mode": "steps",
                                      "points": [{"time": 0, "norm": 0.2}, {"time": 2, "norm": 0.8}]})
            got = s.call("automation.get", {"clip": clip, "device": af, "param": param, "times": [1.0, 3.0]})
            lo, hi = got["range"]
            vals = [p[1] for p in got["points"]]
            expect = [lo + 0.2 * (hi - lo), lo + 0.8 * (hi - lo)]
            s.check("15a steps envelope", all(abs(a - b) < 1e-3 for a, b in zip(vals, expect)), f"{vals} vs {expect}")
            s.call("automation.set", {"clip": clip, "device": af, "param": param, "mode": "linear",
                                      "points": [{"time": 0, "norm": 0.2}, {"time": 2, "norm": 0.8}]})
            got = s.call("automation.get", {"clip": clip, "device": af, "param": param, "times": [1.0]})
            mid = lo + 0.5 * (hi - lo)
            s.check("15b linear envelope", abs(got["points"][0][1] - mid) <= 0.1 * (hi - lo),
                    f"value at 1.0={got['points'][0][1]} mid={mid}")
            c = s.call("automation.clear", {"clip": clip, "device": af, "param": param})
            s.check("15c clear one envelope", c.get("exists_after") is False, f"{c}")
        vol = f"{st['syn_path']} mixer_device volume"
        s.call("automation.set", {"clip": clip, "param": vol, "points": [{"time": 0, "db": -12}, {"time": 2, "db": 0}]})
        got = s.call("automation.get", {"clip": clip, "param": vol})
        s.check("15d mixer volume envelope", got.get("exists") is True, f"points={len(got.get('points', []))}")
        s.call("automation.clear", {"clip": clip, "all": True})
        try:
            arr = s.call("clips.create_arrangement", {"track": st["syn"], "start_beats": 0, "length_beats": 4})
            s.call("automation.set", {"clip": arr["path"], "param": vol, "points": [{"time": 0, "db": -6}]})
            s.info("15e arrangement clip envelope", "set works")
        except BridgeError as e:
            s.info("15e arrangement clip envelope", f"failed ({e.message})")

    steps = (("1 baseline", baseline), ("2 operator", operator), ("3 set params", set_params), ("4 sound", sound),
             ("5 auto filter", auto_filter), ("6 rack", rack), ("7 delete", delete), ("8 browser", browser),
             ("9 undo join", undo_join), ("10 drums", drums), ("11 simpler", simpler), ("12 returns", returns),
             ("13 routing", routing), ("14 mixer", mixer), ("15 automation", automation))
    needs = {"3 set params": "op", "4 sound": "syn", "5 auto filter": "syn_path", "6 rack": "af", "7 delete": "rack",
             "9 undo join": "util_item", "11 simpler": "dr_path", "12 returns": "syn", "13 routing": "syn",
             "15 automation": "syn_clip"}
    for name, fn in steps:
        if name != "1 baseline" and "state0" not in st:
            break
        if name in needs and needs[name] not in st:
            s.check(name, False, f"skipped: missing {needs[name]} from an earlier step")
            continue
        s.step(name, fn)


def cleanup(s, st):
    try:
        s.call("session.transport", {"action": "stop"})
        ov = s.call("session.overview", {"include_clips": False})
        for t in reversed(ov["tracks"]):
            if t["name"].startswith(PREFIX):
                s.call("tracks.delete", {"track": t["i"]})
        for r in reversed(ov["returns"]):
            if PREFIX in r["name"]:  # Live prefixes return names with their letter, e.g. "C-CC_SOUND_RET"
                s.call("tracks.delete", {"track": f"live_set return_tracks {r['i']}"})
        state0 = st.get("state0")
        if state0 and state0["selected"]["track"] and state0["selected"]["track"]["path"]:
            s.call("session.set", {"selected_track": state0["selected"]["track"]["path"]})
        if "tracks0" in st:
            ov = s.call("session.overview", {"include_clips": False})
            s.check("16 cleanup: counts unchanged", ov["counts"]["tracks"] == st["tracks0"]
                    and ov["counts"]["returns"] == st["returns0"] and ov["counts"]["scenes"] == st["scenes0"],
                    f"tracks {st['tracks0']}->{ov['counts']['tracks']} returns {st['returns0']}->{ov['counts']['returns']}")
    except Exception as e:  # noqa: BLE001
        s.check("16 cleanup", False, f"{type(e).__name__}: {e}")


def main():
    client = BridgeClient()
    try:
        client.connect()
        hello = client.auth()
    except (OSError, BridgeError) as e:
        print(f"could not connect/auth to ClaudeBridge: {e}", file=sys.stderr)
        return 2
    print(f"bridge {hello.get('bridge_version')} on Live {hello.get('live_version')}")
    s = Smoke(client)
    st = {"bridge_version": str(hello.get("bridge_version"))}
    try:
        run(s, st)
    finally:
        cleanup(s, st)
        client.close()
    failed = [r for r in s.results if r[0] == "fail"]
    passed = [r for r in s.results if r[0] == "pass"]
    infos = [r for r in s.results if r[0] == "info"]
    print(f"\n{len(passed)} passed, {len(failed)} failed, {len(infos)} info")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
