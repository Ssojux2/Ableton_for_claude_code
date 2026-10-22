import subprocess
import sys
from pathlib import Path

import pytest

from ableton_cc.theory import (
    NOTE_NAMES,
    SCALES,
    Key,
    key_from_intervals,
    parse_key,
    parse_pitch,
    pitch_class,
    pitch_name,
)


@pytest.mark.parametrize(
    ("text", "value"),
    [("C3", 60), ("A3", 69), ("C#2", 49), ("Db2", 49), ("C-2", 0), ("G8", 127), ("C1", 36), ("Cb3", 59)],
)
def test_parse_pitch(text, value):
    assert parse_pitch(text) == value


@pytest.mark.parametrize("bad", ["H3", "C9", "G#8", "c3", "C", "", "Cb-2"])
def test_parse_pitch_errors(bad):
    with pytest.raises(ValueError):
        parse_pitch(bad)


def test_parse_pitch_int_passthrough():
    assert parse_pitch(0) == 0
    assert parse_pitch(127) == 127
    with pytest.raises(ValueError):
        parse_pitch(128)
    with pytest.raises(ValueError):
        parse_pitch(-1)


def test_pitch_name_and_class():
    assert pitch_name(60) == "C3"
    assert pitch_name(0) == "C-2"
    assert pitch_name(127) == "G8"
    assert pitch_name(61) == "C#3"
    assert NOTE_NAMES == ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
    assert pitch_class("Bb") == 10
    assert pitch_class("C#") == 1
    assert pitch_class("Cb") == 11
    assert pitch_class(62) == 2
    for p in range(128):
        assert parse_pitch(pitch_name(p)) == p


def test_parse_key_examples():
    k = parse_key("A minor")
    assert (k.root, k.intervals, k.name) == (9, (0, 2, 3, 5, 7, 8, 10), "Minor")
    k = parse_key("F# Dorian")
    assert (k.root, k.intervals) == (6, SCALES["Dorian"])
    k = parse_key("Bb")
    assert (k.root, k.name, k.intervals) == (10, "Major", (0, 2, 4, 5, 7, 9, 11))
    assert parse_key("Am").name == "Minor"
    assert parse_key("Am").root == 9
    assert parse_key("C") == Key(0, SCALES["Major"], "Major")
    assert parse_key("c  MAJOR") == Key(0, SCALES["Major"], "Major")
    k = parse_key("Bb minor pentatonic")
    assert (k.root, k.name) == (10, "Minor Pentatonic")


def test_parse_key_aliases_and_normalization():
    assert parse_key("D aeolian").name == "Minor"
    assert parse_key("E natural minor").name == "Minor"
    assert parse_key("G ionian").name == "Major"
    assert parse_key("A blues").name == "Minor Blues"
    assert parse_key("C pentatonic").name == "Major Pentatonic"
    assert parse_key("C half_whole dim.").name == "Half-whole Dim."
    assert parse_key("D in sen").name == "In-Sen"
    assert parse_key("E dorian #4").name == "Dorian #4"
    assert parse_key("CM").name == "Major"
    assert parse_key("Cmin").name == "Minor"
    k = parse_key("Cblues")  # 'b' starts the scale name, not a flat
    assert (k.root, k.name) == (0, "Minor Blues")


def test_parse_key_unknown_scale():
    with pytest.raises(ValueError, match=r"unknown scale 'Klingon'; known: Major, Minor"):
        parse_key("A Klingon")
    with pytest.raises(ValueError):
        parse_key("H minor")


def test_key_methods():
    c = parse_key("C")
    assert c.pitches(60, 72) == [60, 62, 64, 65, 67, 69, 71, 72]
    assert c.pitch_classes() == (0, 2, 4, 5, 7, 9, 11)
    assert c.contains(64) and not c.contains(61)
    assert c.is_heptatonic
    assert not parse_key("A minor pentatonic").is_heptatonic
    assert c.degree_pitch_class(5) == 7
    assert parse_key("A minor").degree_pitch_class(3) == 0
    with pytest.raises(ValueError):
        c.degree_pitch_class(8)


def test_key_snap():
    c = parse_key("C")
    assert c.snap(61) == 60  # tie goes down
    assert c.snap(63) == 62
    assert c.snap(66) == 65
    assert c.snap(64) == 64
    assert c.snap(61, "up") == 62
    assert c.snap(66, "down") == 65
    assert c.snap(66, "up") == 67
    pent = parse_key("C major pentatonic")  # 0 2 4 7 9
    assert pent.snap(65) == 64  # 1 below vs 2 above
    assert pent.snap(66) == 67
    with pytest.raises(ValueError):
        c.snap(61, "sideways")


def test_key_from_intervals():
    k = key_from_intervals(9, [0, 2, 3, 5, 7, 8, 10], "Minor")
    assert k == parse_key("A minor")
    assert key_from_intervals(14, (0, 2, 4, 5, 7, 9, 11), "Major").root == 2
    with pytest.raises(ValueError):
        key_from_intervals(0, [], "x")
    with pytest.raises(ValueError):
        key_from_intervals(0, [0, 12], "x")


def test_scales_table():
    assert len(SCALES) == 26
    for name, ivs in SCALES.items():
        assert ivs[0] == 0 and list(ivs) == sorted(set(ivs)) and ivs[-1] < 12, name


def test_theory_imports_only_stdlib():
    src = Path(__file__).resolve().parents[1] / "src"
    code = (
        "import sys; sys.path.insert(0, %r); import ableton_cc.theory; "
        "bad = [m for m in sys.modules if m.split('.')[0] in ('mcp', 'pydantic') "
        "or m.startswith(('ableton_cc.server', 'ableton_cc.tools', 'ableton_cc.bridge_client'))]; "
        "print(bad); sys.exit(1 if bad else 0)" % str(src)
    )
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
