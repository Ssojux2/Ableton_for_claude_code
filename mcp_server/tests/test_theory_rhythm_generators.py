import copy
import math

import pytest

from ableton_cc.theory import (
    BASS_PRESETS,
    GM_DRUMS,
    apply_swing,
    bass_notes,
    chord_notes,
    drum_notes,
    grid_hits,
    melody_notes,
    parse_chord,
    parse_grid,
    parse_key,
    resolve_drum,
    voice_progression,
)

DRUMS = {"kick": "x...x...x...x...", "snare": "....x.......x...", "hh": "x.x.x.x.x.x.x.x."}


def chords(*symbols):
    return [parse_chord(s) for s in symbols]


# --- grid ---


def test_parse_grid_ignores_spaces_and_bars():
    assert parse_grid("x. | .x") == [(0, "x"), (1, "."), (2, "."), (3, "x")]
    assert parse_grid("x-_") == [(0, "x"), (1, "."), (2, "_")]
    assert [t for _, t in parse_grid("1.8_", "bass")] == ["1", ".", "8", "_"]


def test_parse_grid_bad_char():
    with pytest.raises(ValueError, match=r"bad grid char 'z' at step 2"):
        parse_grid("x.z.")
    with pytest.raises(ValueError, match=r"bad grid char '9' at step 0"):
        parse_grid("9", "bass")  # '9' is a velocity in hit grids, not a bass token
    with pytest.raises(ValueError, match=r"bad grid char 'o' at step 1"):
        parse_grid("1o", "bass")
    with pytest.raises(ValueError):
        parse_grid("  | ")


def test_grid_hits_tie_and_velocity():
    hits = grid_hits(parse_grid("x__."), 4, 1.0)
    assert hits == [(0.0, 0.75, "x", 100)]
    hits = grid_hits(parse_grid("Xo19"), 4, 1.0)
    assert [h[3] for h in hits] == [120, 60, 14, 127]
    # a tie with no hit before it is a rest
    assert grid_hits(parse_grid("_x.."), 4, 1.0) == [(0.25, 0.25, "x", 100)]
    # tie after a rest is a rest
    assert grid_hits(parse_grid("x._."), 4, 1.0) == [(0.0, 0.25, "x", 100)]


def test_grid_hits_repeat_and_cut():
    hits = grid_hits(parse_grid("x..x.."), 4, 1.0, length_beats=2.0)  # 6 steps into 8
    assert [h[0] for h in hits] == [0.0, 0.75, 1.5]
    hits = grid_hits(parse_grid("x..."), 4, 0.5, length_beats=3.0)
    assert [h[0] for h in hits] == [0.0, 1.0, 2.0]
    assert grid_hits(parse_grid("x..."), 4, 0.5, length_beats=0.5) == [(0.0, 0.125, "x", 100)]


def test_apply_swing():
    hits = grid_hits(parse_grid("xxxx"), 4, 1.0)
    swung = apply_swing(hits, 0.5, 4)
    assert [round(h[0], 5) for h in swung] == [0.0, 0.29167, 0.5, 0.79167]
    assert apply_swing(hits, 0.5, 3) == hits  # odd steps_per_beat: ignored
    assert hits[1][0] == 0.25  # input untouched


# --- drums ---


def test_drum_names():
    assert resolve_drum("C1") == 36
    assert resolve_drum("kick") == 36
    assert resolve_drum("BD") == 36
    assert resolve_drum("hh") == 42
    assert resolve_drum(38) == 38
    assert resolve_drum("49") == 49
    assert resolve_drum("tom lo") == 41
    assert GM_DRUMS["oh"] == 46 and GM_DRUMS["clave"] == 75 and GM_DRUMS["bongo_lo"] == 61
    with pytest.raises(ValueError, match="unknown drum 'cymbalz'"):
        resolve_drum("cymbalz")


def test_drum_notes_example():
    notes = drum_notes(DRUMS, 4)
    kick = [n for n in notes if n["pitch"] == 36]
    snare = [n for n in notes if n["pitch"] == 38]
    hh = [n for n in notes if n["pitch"] == 42]
    assert [n["start"] for n in kick] == [0.0, 1.0, 2.0, 3.0]
    assert [n["start"] for n in snare] == [1.0, 3.0]
    assert len(hh) == 8
    assert {n["duration"] for n in notes} == {0.125}
    assert {n["velocity"] for n in notes} == {100}
    assert len(notes) == 14
    assert notes == sorted(notes, key=lambda n: (n["start"], n["pitch"]))
    assert notes[0] == {"pitch": 36, "start": 0.0, "duration": 0.125, "velocity": 100}


def test_drum_notes_length_and_errors():
    notes = drum_notes(DRUMS, 4, length_beats=8)
    assert len([n for n in notes if n["pitch"] == 36]) == 8
    # shorter parts repeat to the longest
    notes = drum_notes({"kick": "x...x...x...x...", "snare": "....x..."}, 4)
    assert [n["start"] for n in notes if n["pitch"] == 38] == [1.0, 3.0]
    with pytest.raises(ValueError):
        drum_notes({"kick": "x...x...x...x...", "snare": "x....."}, 4)
    with pytest.raises(ValueError, match="bad grid char"):
        drum_notes({"kick": "x..q"}, 4)
    notes = drum_notes({"kick": "X..."}, 4, velocity_scale=0.5)
    assert notes[0]["velocity"] == 60


def test_drum_swing():
    notes = drum_notes({"hh": "xxxxxxxxxxxxxxxx"}, 4, swing=0.5)
    starts = [round(n["start"], 5) for n in notes]
    assert starts[:4] == [0.0, 0.29167, 0.5, 0.79167]
    assert round(notes[1]["start"] - 0.25, 6) == 0.041667
    plain = drum_notes({"hh": "xxxxxx"}, 3)
    assert drum_notes({"hh": "xxxxxx"}, 3, swing=0.5) == plain


# --- bass ---


def test_bass_notes_fixed_value():
    notes = bass_notes(chords("Am7", "Dm7"), [4.0, 4.0], None, "1...5...8...5...", 4, low=36, gate=0.9)
    assert [n["start"] for n in notes] == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    assert [n["pitch"] for n in notes] == [45, 52, 57, 52, 38, 45, 50, 45]
    assert all(abs(n["duration"] - 0.225) < 1e-12 for n in notes)
    assert {n["velocity"] for n in notes} == {100}


def test_bass_presets():
    assert BASS_PRESETS["root"](4, 4.0) == "1" + "_" * 15
    assert BASS_PRESETS["root_fifth"](4, 4.0) == "1___5___1___5___"
    assert BASS_PRESETS["octave"](4, 2.0) == "1.8.1.8."
    assert BASS_PRESETS["pump"](4, 2.0) == "1.1.1.1."
    rhythm = BASS_PRESETS["root"](4, 4.0)
    notes = bass_notes(chords("C", "G"), [4.0, 4.0], None, rhythm, 4)
    assert [(n["pitch"], n["start"]) for n in notes] == [(36, 0.0), (43, 4.0)]
    assert all(abs(n["duration"] - 3.6) < 1e-12 for n in notes)
    # rhythm=None -> root preset per chord
    assert bass_notes(chords("C", "G"), [4.0, 4.0]) == notes


def test_bass_tokens():
    key = parse_key("C")
    notes = bass_notes(chords("Am"), [1.0], key, "2468", 4)
    assert [n["pitch"] for n in notes] == [47, 50, 53, 57]
    notes = bass_notes(chords("C", "Csus4"), [1.0, 1.0], None, "x357", 4)
    assert [n["pitch"] for n in notes] == [36, 40, 43, 46, 36, 41, 43, 46]
    with pytest.raises(ValueError, match="needs a key"):
        bass_notes(chords("C"), [4.0], None, "1.2.", 4)


# --- chords ---


def test_chord_notes_block():
    cs = chords("C", "F")
    voicings = voice_progression(cs, "close", 0, 60, 79)
    notes = chord_notes(cs, [4.0, 4.0], voicings, None, 4, gate=1.0, velocity=90)
    assert len(notes) == 6
    assert sorted({n["start"] for n in notes}) == [0.0, 4.0]
    assert {n["duration"] for n in notes} == {4.0}
    assert {n["velocity"] for n in notes} == {90}
    assert [n["pitch"] for n in notes if n["start"] == 0.0] == [60, 64, 67]


def test_chord_notes_pattern():
    cs = chords("C", "F")
    voicings = voice_progression(cs, "close", 0, 60, 79)
    notes = chord_notes(cs, [4.0, 4.0], voicings, "x..x..x.", 2, gate=1.0, velocity=100)
    first = sorted({n["start"] for n in notes if n["start"] < 4})
    assert first == [0.0, 1.5, 3.0]
    assert sorted({n["start"] for n in notes}) == [0.0, 1.5, 3.0, 4.0, 5.5, 7.0]
    assert len(notes) == 18
    assert {n["velocity"] for n in notes} == {100}
    notes = chord_notes(cs, [4.0, 4.0], voicings, "X...", 2, gate=1.0, velocity=50)
    assert {n["velocity"] for n in notes} == {60}  # 120 * 50/100


# --- melody ---

MELODY_KEY = parse_key("A minor")
MELODY_CHORDS = ["Am7", "Dm7", "E7", "Am7"]

# Golden snapshot: melody_notes(A minor, [Am7, Dm7, E7, Am7], durations [4]*4, default rhythm
# "x.x.x.x.x.x.x.x.", spb 4, length_beats 16, low 60, high 84, max_leap 7, seed 1). First run of the
# implementation; if this changes, the melody algorithm changed.
GOLDEN_PITCHES = [67, 71, 72, 71, 69, 69, 69, 72, 69, 62, 65, 65, 69, 62, 62, 65,
                  64, 71, 76, 69, 62, 64, 71, 69, 67, 67, 60, 60, 60, 62, 60, 69]  # fmt: skip
GOLDEN_STARTS = [i * 0.5 for i in range(32)]


def golden_melody(seed=1):
    return melody_notes(MELODY_KEY, chords(*MELODY_CHORDS), [4.0] * 4, length_beats=16.0, seed=seed)


def test_melody_golden():
    notes = golden_melody()
    assert [n["pitch"] for n in notes] == GOLDEN_PITCHES
    assert [n["start"] for n in notes] == GOLDEN_STARTS
    assert all(abs(n["duration"] - 0.225) < 1e-12 for n in notes)
    assert [n["velocity"] for n in notes] == [100, 85] * 16


def test_melody_properties():
    cs = chords(*MELODY_CHORDS)
    notes = golden_melody()
    assert notes == golden_melody()  # deterministic
    assert [n["pitch"] for n in golden_melody(2)] != GOLDEN_PITCHES
    assert all(60 <= n["pitch"] <= 84 for n in notes)
    for n in notes:
        if n["start"] == int(n["start"]):
            chord = cs[int(n["start"] // 4)]
            assert n["pitch"] % 12 in chord.pitch_classes(), n
        else:
            assert MELODY_KEY.contains(n["pitch"]), n
    pitches = [n["pitch"] for n in notes]
    # the final note goes to the nearest chord root in range and may leap further (see report)
    assert all(abs(b - a) <= 7 for a, b in zip(pitches[:-1], pitches[1:-1]))
    assert pitches[-1] % 12 == 9


def test_melody_no_chords_and_start_pitch():
    key = parse_key("C")
    notes = melody_notes(key, None, None, "x.x.x.x.", 4, 4.0, seed=5, start_pitch=64)
    assert len(notes) == 8
    assert all(key.contains(n["pitch"]) for n in notes)
    assert notes[-1]["pitch"] % 12 == 0
    assert abs(notes[0]["pitch"] - 64) <= 7
    swung = melody_notes(key, None, None, "xxxx", 4, 1.0, seed=5, swing=1.0)
    plain = melody_notes(key, None, None, "xxxx", 4, 1.0, seed=5)
    assert [n["pitch"] for n in swung] == [n["pitch"] for n in plain]
    assert round(swung[1]["start"], 6) == round(0.25 + 0.25 / 3, 6)


def test_generators_do_not_mutate():
    parts = copy.deepcopy(DRUMS)
    drum_notes(parts, 4)
    assert parts == DRUMS
    cs = chords("C", "F")
    voicings = [[60, 64, 67], [60, 65, 69]]
    saved = copy.deepcopy(voicings)
    chord_notes(cs, [4.0, 4.0], voicings, "x...", 4)
    assert voicings == saved


# --- chord lengths that are not a whole number of steps ---


@pytest.mark.parametrize("length", [4 / 3, 1.5, 2.5])
@pytest.mark.parametrize("spb", [1, 2, 3, 4])
def test_fractional_chord_lengths_stay_inside_their_chord(length, spb):
    cs = chords("Am", "F", "G")
    durations = [length] * 3
    steps = math.ceil(length * spb - 1e-9)

    def check(notes, hits_per_chord, voices=1):
        assert len(notes) == 3 * hits_per_chord * voices
        for i in range(3):
            inside = [n for n in notes if i * length - 1e-6 <= n["start"] < (i + 1) * length - 1e-6]
            assert len(inside) == hits_per_chord * voices
            assert all(n["duration"] > 0 and n["start"] + n["duration"] <= (i + 1) * length + 1e-6 for n in inside)

    check(bass_notes(cs, durations, steps_per_beat=spb, gate=1.0), 1)  # default "root"
    for name, preset in BASS_PRESETS.items():
        rhythm = preset(spb, length)
        assert len(rhythm) == steps, name
        check(bass_notes(cs, durations, None, rhythm, spb, gate=1.0), sum(ch in "158" for ch in rhythm))
    voicings = voice_progression(cs, "close", 0, 55, 79)
    check(chord_notes(cs, durations, voicings, "x", spb, gate=0.9), steps, voices=3)
    check(chord_notes(cs, durations, voicings, "x_", spb, gate=1.0), math.ceil(steps / 2), voices=3)

    melody = melody_notes(parse_key("A minor"), cs, durations, "x", spb, length, gate=1.0)
    drums = drum_notes({"kick": "x"}, spb, length_beats=length, gate=1.0)
    for notes in (melody, drums):
        assert len(notes) == steps
        assert all(n["start"] + n["duration"] <= length + 1e-6 for n in notes)


def test_chord_hit_is_cut_at_the_chord_change():
    cs = chords("C", "F")
    voicings = [[60, 64, 67], [60, 65, 69]]
    notes = [n for n in chord_notes(cs, [1.5, 1.5], voicings, "x", 1, gate=0.9) if n["pitch"] == 60]
    assert [(n["start"], n["duration"]) for n in notes] == [(0.0, 0.9), (1.0, 0.5), (1.5, 0.9), (2.5, 0.5)]
