"""compose_* / transform_notes / batch expansion against the fake bridge (phase-2.md 8.2)."""

import pytest

from ableton_cc import theory

pytestmark = pytest.mark.anyio

CLIP = "live_set tracks 0 clip_slots 0 clip"
A_MINOR = {"props": {"root_note": 9, "scale_name": "Minor", "scale_intervals": [0, 2, 3, 5, 7, 8, 10]}}
DRUMS = {"kick": "x...x...x...x...", "snare": "....x.......x...", "hh": "x.x.x.x.x.x.x.x."}


def recording_handler(extra=None):
    """Answer the bridge methods compose tools use; record nothing beyond FakeBridge.requests."""
    extra = extra or {}

    def handler(method, params):
        if method in extra:
            value = extra[method]
            return value(params) if callable(value) else value
        if method == "lom.get":
            return {"path": "live_set", "type": "Song", **A_MINOR}
        if method == "notes.add":
            return {"added": len(params["notes"]), "ids": list(range(len(params["notes"]))), "removed": 0,
                    "note_count": len(params["notes"])}
        if method == "batch":
            results = []
            for op in params["ops"]:
                if op["method"].startswith("clips.create"):
                    results.append({"ok": True, "result": {"path": "live_set tracks 0 clip_slots 1 clip"}})
                elif op["method"] == "notes.add":
                    results.append({"ok": True, "result": {"added": len(op["params"]["notes"])}})
                else:
                    results.append({"ok": True, "result": {"path": "live_set tracks 5"}})
            return {"results": results, "completed": len(results), "failed_at": None}
        raise AssertionError(f"unexpected bridge call {method}")

    return handler


async def call(client, name, args):
    result = await client.call_tool(name, args)
    return result


async def test_a_chords_preview_with_key_sends_nothing(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_chords", {"chords": ["C", "F", "G", "C"], "key": "C", "low": 60, "high": 79})
    assert not r.is_error, r.content
    assert fake_bridge.requests == []
    out = r.structured_content
    assert [c["pitches"] for c in out["chords"]] == [[60, 64, 67], [60, 65, 69], [62, 67, 71], [64, 67, 72]]
    assert out["count"] == 12 and len(out["notes"]) == 12
    assert out["key"] == {"root": "C", "scale": "Major"}


async def test_b_set_key_is_read_once_for_roman_numerals(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_chords", {"chords": ["i", "iv", "V7"]})
    assert not r.is_error, r.content
    assert fake_bridge.requests == [{"method": "lom.get", "params": {
        "path": "live_set", "props": ["root_note", "scale_name", "scale_intervals"]}}]
    pcs = [sorted({p % 12 for p in c["pitches"]}) for c in r.structured_content["chords"]]
    assert pcs == [[0, 4, 9], [2, 5, 9], [2, 4, 8, 11]]  # A m, D m, E 7


async def test_c_commit_into_existing_clip(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    args = {"chords": ["C", "F"], "key": "C"}
    preview = (await call(client, "compose_chords", args)).structured_content["notes"]
    r = await call(client, "compose_chords", {**args, "commit": True, "clip": CLIP, "replace": "all"})
    assert not r.is_error, r.content
    assert fake_bridge.methods == ["notes.add"]
    sent = fake_bridge.requests[0]["params"]
    assert sent["clip"] == CLIP and sent["replace"] == "all"
    assert sent["notes"] == preview
    assert r.structured_content["written"]["added"] == len(preview)
    assert "notes" not in r.structured_content


async def test_d_commit_creates_session_clip_in_one_batch(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_chords", {"chords": ["C", "F", "G", "C"], "key": "C", "commit": True,
                                              "track": 0, "slot": 1, "name": "Chords"})
    assert not r.is_error, r.content
    assert fake_bridge.methods == ["batch"]
    ops = fake_bridge.requests[0]["params"]["ops"]
    assert ops[0] == {"method": "clips.create_session",
                      "params": {"track": 0, "slot": 1, "length_beats": 16.0, "name": "Chords"}}
    assert ops[1]["method"] == "notes.add" and ops[1]["params"]["clip"] == "$0.path"
    assert r.structured_content["clip"] == "live_set tracks 0 clip_slots 1 clip"


async def test_e_commit_without_target_is_refused(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_chords", {"chords": ["C"], "key": "C", "commit": True})
    assert r.is_error
    assert fake_bridge.requests == []


async def test_f_drums_preview_and_bad_grid(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_drums", {"pattern": DRUMS})
    notes = r.structured_content["notes"]
    kicks = [n["start"] for n in notes if n["pitch"] == 36]
    snares = [n["start"] for n in notes if n["pitch"] == 38]
    assert kicks == [0.0, 1.0, 2.0, 3.0] and snares == [1.0, 3.0]
    assert sum(1 for n in notes if n["pitch"] == 42) == 8
    assert {n["duration"] for n in notes} == {0.125}
    assert r.structured_content["parts"] == {"kick": 36, "snare": 38, "hh": 42}
    bad = await call(client, "compose_drums", {"pattern": {"kick": "x..?"}})
    assert bad.is_error
    assert fake_bridge.requests == []


async def test_g_bass_values(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_bass", {"chords": ["Am7", "Dm7"], "rhythm": "1...5...8...5...", "key": "A minor"})
    notes = r.structured_content["notes"]
    assert [(n["start"], n["pitch"]) for n in notes] == [
        (0.0, 45), (1.0, 52), (2.0, 57), (3.0, 52), (4.0, 38), (5.0, 45), (6.0, 50), (7.0, 45)]
    assert {n["duration"] for n in notes} == {0.225}


async def test_h_melody_matches_theory_golden(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_melody", {"key": "A minor", "chords": ["Am7", "Dm7", "E7", "Am7"],
                                              "length_beats": 16, "seed": 1})
    key = theory.parse_key("A minor")
    chords = [theory.parse_chord(c) for c in ["Am7", "Dm7", "E7", "Am7"]]
    expected = theory.melody_notes(key, chords, [4.0] * 4, length_beats=16.0, seed=1)
    assert [n["pitch"] for n in r.structured_content["notes"]] == [n["pitch"] for n in expected]
    assert r.structured_content["range"] == [min(n["pitch"] for n in expected), max(n["pitch"] for n in expected)]


async def test_i_humanize_matches_theory(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "compose_drums", {"pattern": DRUMS, "humanize": 0.5, "seed": 3})
    base = theory.drum_notes(DRUMS)
    expected = theory.humanize(base, 0.015, 7.5, 3)
    expected = sorted(({"pitch": n["pitch"], "start": round(n["start"], 4), "velocity": int(round(n["velocity"]))}
                       for n in expected), key=lambda n: (n["start"], n["pitch"]))
    got = [{"pitch": n["pitch"], "start": n["start"], "velocity": n["velocity"]} for n in r.structured_content["notes"]]
    assert got == expected


async def test_j_batch_expands_compose_in_place(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "batch", {"ops": [
        {"tool": "create_session_clip", "params": {"track": 0, "slot": 0, "length_beats": 4}},
        {"tool": "compose_drums", "params": {"clip": "$0.path", "pattern": DRUMS}},
    ]})
    assert not r.is_error, r.content
    assert fake_bridge.methods == ["batch"]
    ops = fake_bridge.requests[0]["params"]["ops"]
    assert [op["method"] for op in ops] == ["clips.create_session", "notes.add"]
    assert ops[1]["params"]["clip"] == "$0.path" and len(ops[1]["params"]["notes"]) == 14
    item = r.structured_content["results"][1]
    assert item["tool"] == "compose_drums" and item["generated"] == 14

    no_clip = await call(client, "batch", {"ops": [{"tool": "compose_drums", "params": {"pattern": DRUMS,
                                                                                         "track": 0, "slot": 0}}]})
    assert no_clip.is_error
    assert len(fake_bridge.requests) == 1


async def test_j2_batch_reads_set_key_once(client, fake_bridge):
    fake_bridge.handler = recording_handler()
    r = await call(client, "batch", {"ops": [
        {"tool": "compose_chords", "params": {"clip": CLIP, "chords": ["i", "iv"]}},
        {"tool": "compose_bass", "params": {"clip": CLIP, "chords": ["i", "iv"]}},
    ]})
    assert not r.is_error, r.content
    assert fake_bridge.methods == ["lom.get", "batch"]


def notes_get(notes):
    return {"notes.get": {"clip": CLIP, "count": len(notes), "notes": notes, "truncated": False},
            "notes.modify": lambda p: {"modified": len(p["notes"]), "notes": p["notes"]}}


THREE = [{"id": 1, "pitch": 60, "start": 0.1, "duration": 1.0, "velocity": 100},
         {"id": 2, "pitch": 64, "start": 0.9, "duration": 1.0, "velocity": 100},
         {"id": 3, "pitch": 67, "start": 1.3, "duration": 1.0, "velocity": 100}]


async def test_k_transform_transpose(client, fake_bridge):
    fake_bridge.handler = recording_handler(notes_get(THREE))
    r = await call(client, "transform_notes", {"clip": CLIP, "transpose": 12})
    assert not r.is_error, r.content
    assert fake_bridge.methods == ["notes.get", "notes.modify"]
    assert fake_bridge.requests[0]["params"]["limit"] == 4096
    assert fake_bridge.requests[1]["params"]["notes"] == [
        {"id": 1, "pitch": 72}, {"id": 2, "pitch": 76}, {"id": 3, "pitch": 79}]
    assert r.structured_content["changed_fields"] == ["pitch"]


async def test_k_transform_preview_and_errors(client, fake_bridge):
    fake_bridge.handler = recording_handler(notes_get(THREE))
    r = await call(client, "transform_notes", {"clip": CLIP, "transpose": 1, "preview": True})
    assert fake_bridge.methods == ["notes.get"]
    assert r.structured_content["changed"] == 3
    high = [dict(THREE[0], pitch=120)]
    fake_bridge.handler = recording_handler(notes_get(high))
    assert (await call(client, "transform_notes", {"clip": CLIP, "transpose": 12})).is_error
    assert "notes.modify" not in fake_bridge.methods
    assert (await call(client, "transform_notes", {"clip": CLIP})).is_error


async def test_k_transform_quantize_strength(client, fake_bridge):
    fake_bridge.handler = recording_handler(notes_get(THREE))
    r = await call(client, "transform_notes", {"clip": CLIP, "quantize": 0.5, "quantize_strength": 0.5})
    assert not r.is_error, r.content
    assert [n["start"] for n in fake_bridge.requests[1]["params"]["notes"]] == [0.05, 0.95, 1.4]
    fake_bridge.requests.clear()
    r = await call(client, "transform_notes", {"clip": CLIP, "quantize": "1/16"})
    assert [n["start"] for n in fake_bridge.requests[1]["params"]["notes"]] == [0.0, 1.0, 1.25]
