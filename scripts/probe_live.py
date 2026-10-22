# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the ClaudeBridge Phase 0 probe against a running Live and write docs/api-findings.md.

    uv run --python 3.11 scripts/probe_live.py [--port 9890] [--skip-functional]
"""

import argparse
import array
import datetime
import json
import math
import sys
import time
import wave
from pathlib import Path

from bridge_rpc import BridgeClient, BridgeError

ROOT = Path(__file__).resolve().parent.parent
TOKEN_PATH = Path.home() / ".config/ableton-cc/token"
WAV_PATH = Path.home() / ".config/ableton-cc/probe/probe_tone.wav"
FINDINGS_MD = ROOT / "docs/api-findings.md"
RESULTS_JSON = ROOT / "docs/probe-results.json"
MANUAL_MARKER = "<!-- manual notes -->"

# (label, capability key, functional check name or None)
API_ROWS = [
    ("Song.begin_undo_step / end_undo_step (undo 묶음)", "Song.begin_undo_step", "undo_verify"),
    ("Song.undo (한 tick의 변경 → undo 1회)", "Song.undo", "undo_single_tick"),
    ("Song.create_midi_track", "Song.create_midi_track", "create_midi_track"),
    ("Song.create_audio_track", "Song.create_audio_track", None),
    ("Song.move_device", "Song.move_device", "move_device"),
    ("Song.scale_name / root_note / scale_mode", "Song.root_note", "scale_props"),
    ("Song.scale_intervals", "Song.scale_intervals", None),
    ("Song.tuning_system", "Song.tuning_system", None),
    ("Track.insert_device (Simpler)", "Track.insert_device", "insert_device_simpler"),
    ("Track.insert_device (Utility)", "Track.insert_device", "insert_device_utility"),
    ("Track.create_midi_clip (Arrangement)", "Track.create_midi_clip", "create_midi_clip_arrangement"),
    ("Track.create_audio_clip (Arrangement)", "Track.create_audio_clip", "create_audio_clip"),
    ("Track.take_lanes / create_take_lane", "Track.create_take_lane", "take_lanes"),
    ("Track.duplicate_clip_to_arrangement", "Track.duplicate_clip_to_arrangement", None),
    ("Clip notes API (add_new_notes / get_notes_extended / apply_note_modifications)",
     "Clip.apply_note_modifications", "notes_api"),
    ("Clip.create_automation_envelope / AutomationEnvelope.insert_step",
     "Clip.create_automation_envelope", "clip_envelope"),
    ("DeviceParameter.display_value", "DeviceParameter.display_value", "display_value"),
    ("SimplerDevice.replace_sample", "SimplerDevice.replace_sample", "simpler_replace_sample"),
    ("RackDevice.insert_chain", "RackDevice.insert_chain", "rack_insert_chain"),
    ("Browser.load_item", "Browser.load_item", "browser_load_item"),
    ("Application.browser", "Application.browser", None),
]

WORKS = {"pass": "yes", "fail": "no", "skip": "-", "error": "error"}


def ensure_wav(path):
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    rate, seconds, freq, amp = 44100, 1.0, 440.0, 0.25
    samples = array.array("h", (
        int(amp * 32767 * math.sin(2 * math.pi * freq * i / rate)) for i in range(int(rate * seconds))))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return path


def run_probe(client, audio_file, skip_functional):
    results = {"functional": {}}
    results["auth"] = client.call("auth", {"token": TOKEN_PATH.read_text().strip()})
    start = client.call("ping")
    results["tracks"] = {"start": start["tracks"]}
    results["capabilities"] = client.call("probe.capabilities", timeout=20)
    if skip_functional:
        return results

    def call_stage(name, pause=0.0, **extra):
        params = {"stage": name, "audio_file": str(audio_file), **extra}
        try:
            result = client.call("probe.functional", params, timeout=130)
        except BridgeError as e:
            result = {"stage": name, "error": {"code": e.code, "message": e.message, "data": e.data}, "checks": []}
        if pause:
            time.sleep(pause)
        return result

    def stage(name, pause=0.0, **extra):
        results["functional"][name] = call_stage(name, pause, **extra)

    def undo_experiment(group, max_undos=3):
        """Undo one at a time (separate ticks) until the CC_PROBE_UNDO track is gone."""
        steps = [call_stage("undo_prepare", 0.5, group=group)]
        for attempt in range(1, max_undos + 1):
            steps.append(call_stage("undo_apply", 0.5))
            verify = call_stage("undo_verify", keep=attempt < max_undos)
            steps.append(verify)
            if any(c["status"] == "pass" for c in verify.get("checks", [])):
                break
        steps.append(call_stage("cleanup"))
        return steps

    try:
        # Undo experiments run first, on the fresh set, so extra undos cannot revert probe changes.
        results["undo_experiments"] = {
            "grouped": undo_experiment(True),
            "ungrouped": undo_experiment(False),
        }
        grouped = results["undo_experiments"]["grouped"]
        results["functional"]["undo_prepare"] = grouped[0]
        results["functional"]["undo_verify"] = grouped[2]  # verify after the first undo
        ungrouped_first = results["undo_experiments"]["ungrouped"][2]
        results["functional"]["undo_single_tick"] = {
            "stage": "undo_single_tick",
            "checks": [dict(c, name="undo_single_tick") for c in ungrouped_first.get("checks", [])],
        }
        stage("main", 0.5)
        stage("recheck")
    finally:
        stage("cleanup")
        results["tracks"]["end"] = client.call("ping")["tracks"]
    return results


def collect_checks(results):
    """Map check name -> check dict; a *_recheck result replaces the original check."""
    checks = {}
    for stage_result in results.get("functional", {}).values():
        for c in stage_result.get("checks", []):
            checks[c["name"]] = c
    for name in list(checks):
        if name.endswith("_recheck"):
            checks[name[: -len("_recheck")]] = dict(checks[name], rechecked=True)
    return checks


def summarize(check):
    detail = dict(check.get("detail") or {})
    parts = []
    if check.get("rechecked"):
        parts.append("(다음 tick 재확인)")
    if check.get("exc_type"):
        parts.append(f"`{check['exc_type']}: {check['exc_msg']}`")
    text = json.dumps(detail, ensure_ascii=False, default=str)
    if len(text) > 160:
        text = text[:157] + "..."
    if detail:
        parts.append(text.replace("|", "\\|"))
    return " ".join(parts)


def write_findings(results):
    caps = results.get("capabilities", {}).get("checks", {})
    checks = collect_checks(results)
    auth = results.get("auth", {})
    tracks = results.get("tracks", {})
    lines = [
        "# API 확인 결과 (Phase 0 probe)",
        "",
        f"- Live {auth.get('live_version')}, Python {auth.get('python')}, bridge {auth.get('bridge_version')}",
        f"- 생성: {results['generated_at']} (`scripts/probe_live.py`)",
        "- 자동 생성 파일이다. 표는 손으로 고치지 않는다. 메모는 맨 아래 manual notes 구역에 쓴다.",
        "",
    ]
    if "end" in tracks and tracks["start"] != tracks["end"]:
        lines += [f"> **경고:** probe 전후 트랙 수가 다르다 ({tracks['start']} → {tracks['end']}). "
                  "`CC_PROBE_`로 시작하는 트랙이 남았는지 Live에서 확인할 것.", ""]
    lines += ["| API | exists | works | notes |", "|---|---|---|---|"]
    for label, cap_key, check_name in API_ROWS:
        cap = caps.get(cap_key)
        exists = "?" if cap is None else ("yes" if cap["exists"] else "no")
        if check_name is None:
            works, notes = "-", "기능 확인 안 함 (존재만 확인)"
        elif check_name in checks:
            works = WORKS.get(checks[check_name]["status"], checks[check_name]["status"])
            notes = summarize(checks[check_name])
        else:
            works, notes = "-", "실행 안 됨"
        lines.append(f"| {label} | {exists} | {works} | {notes} |")

    raw = [c for c in checks.values() if c["status"] in ("fail", "error") and not c["name"].endswith("_recheck")]
    stage_errors = {k: v["error"] for k, v in results.get("functional", {}).items() if "error" in v}
    lines += ["", "## Raw errors", ""]
    if not raw and not stage_errors:
        lines.append("없음.")
    for c in raw:
        lines.append(f"- **{c['name']}** ({c['status']}): `{c.get('exc_type')}: {c.get('exc_msg')}`")
        lines.append(f"  - detail: `{json.dumps(c.get('detail'), ensure_ascii=False, default=str)}`")
    for stage_name, err in stage_errors.items():
        lines.append(f"- **stage {stage_name}**: `{err.get('code')}: {err.get('message')}`")

    experiments = results.get("undo_experiments") or {}
    if experiments:
        lines += ["", "## Undo 실험", "",
                  "새 트랙 + 클립 + 볼륨 0.5를 한 tick에 만든 뒤, undo를 한 번씩(각각 다른 tick) 부르며 상태를 본다.",
                  "",
                  "| 실험 | 단계 | 트랙 수 | 상태 | can_undo / can_redo |", "|---|---|---|---|---|"]
        for exp_name, steps in experiments.items():
            undo_no = 0
            for step in steps:
                for c in step.get("checks", []):
                    d = c.get("detail") or {}
                    if c["name"] == "undo_apply":
                        undo_no += 1
                        continue
                    if c["name"] == "undo_prepare":
                        label = "준비 (group=%s)" % d.get("group")
                        count = d.get("n1")
                    elif c["name"] == "undo_verify":
                        label = f"undo {undo_no}회 후 ({c['status']})"
                        count = d.get("n_now")
                    else:
                        continue
                    flags = f"{d.get('can_undo', '-')} / {d.get('can_redo', '-')}"
                    state = json.dumps(d.get("state"), ensure_ascii=False)
                    lines.append(f"| {exp_name} | {label} | {count} | {state} | {flags} |")

    manual = "\n"
    if FINDINGS_MD.exists():
        old = FINDINGS_MD.read_text(encoding="utf-8")
        if MANUAL_MARKER in old:
            manual = old.split(MANUAL_MARKER, 1)[1]
    FINDINGS_MD.write_text("\n".join(lines) + "\n\n" + MANUAL_MARKER + manual, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9890)
    parser.add_argument("--skip-functional", action="store_true")
    args = parser.parse_args()

    if not TOKEN_PATH.exists():
        print(f"token file missing: {TOKEN_PATH} (run scripts/install.sh)", file=sys.stderr)
        return 2
    audio_file = ensure_wav(WAV_PATH)
    client = BridgeClient(port=args.port)
    try:
        client.connect()
        results = run_probe(client, audio_file, args.skip_functional)
    except (OSError, ConnectionError) as e:
        print(f"could not talk to ClaudeBridge on 127.0.0.1:{args.port}: {e}", file=sys.stderr)
        return 2
    except BridgeError as e:
        print(f"bridge error: {e}", file=sys.stderr)
        return 2
    finally:
        client.close()

    results["generated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    RESULTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    write_findings(results)

    checks = collect_checks(results)
    counts = {}
    for c in checks.values():
        if not c["name"].endswith("_recheck"):
            counts[c["status"]] = counts.get(c["status"], 0) + 1
    print(f"tracks {results['tracks']}; checks {counts}")
    print(f"wrote {FINDINGS_MD.relative_to(ROOT)} and {RESULTS_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
