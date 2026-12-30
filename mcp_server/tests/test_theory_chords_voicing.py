import pytest

from ableton_cc.theory import (
    QUALITIES,
    SCALES,
    Chord,
    Key,
    chord_from_roman,
    key_from_intervals,
    parse_chord,
    parse_chord_or_roman,
    parse_key,
    voice,
    voice_progression,
)

C_MAJOR = parse_key("C")
A_MINOR = parse_key("A minor")


def test_parse_chord_examples():
    am7 = parse_chord("Am7")
    assert (am7.root, am7.intervals, am7.bass, am7.symbol) == (9, (0, 3, 7, 10), None, "Am7")
    g7b = parse_chord("G7/B")
    assert (g7b.root, g7b.intervals, g7b.bass) == (7, (0, 4, 7, 10), 11)
    fsm = parse_chord("F#m7b5")
    assert (fsm.root, fsm.intervals) == (6, (0, 3, 6, 10))
    assert parse_chord("Cmaj9").intervals == (0, 4, 7, 11, 14)
    bb = parse_chord("Bbsus4")
    assert (bb.root, bb.intervals) == (10, (0, 5, 7))
    assert parse_chord("C").intervals == (0, 4, 7)
    six9 = parse_chord("C6/9")
    assert (six9.intervals, six9.bass) == ((0, 4, 7, 9, 14), None)
    assert parse_chord("C6/9/E").bass == 4


def test_parse_chord_aliases():
    assert parse_chord("CM7").intervals == QUALITIES["maj7"]
    assert parse_chord("CΔ").intervals == QUALITIES["maj7"]
    assert parse_chord("CΔ7").intervals == QUALITIES["maj7"]
    assert parse_chord("C-").intervals == QUALITIES["m"]
    assert parse_chord("Cmin").intervals == QUALITIES["m"]
    assert parse_chord("C°").intervals == QUALITIES["dim"]
    assert parse_chord("C°7").intervals == QUALITIES["dim7"]
    assert parse_chord("Cø").intervals == QUALITIES["m7b5"]
    assert parse_chord("Cø7").intervals == QUALITIES["m7b5"]
    assert parse_chord("C+").intervals == QUALITIES["aug"]
    assert parse_chord("Cdom7").intervals == QUALITIES["7"]
    assert parse_chord("CM9").intervals == QUALITIES["maj9"]
    assert parse_chord("C-7").intervals == QUALITIES["m7"]
    assert parse_chord("Cmin7").intervals == QUALITIES["m7"]  # prefix alias


def test_parse_chord_errors():
    with pytest.raises(ValueError, match=r"unknown chord quality 'foo' in 'Cfoo'"):
        parse_chord("Cfoo")
    with pytest.raises(ValueError):
        parse_chord("H7")


def test_chord_degrees():
    assert parse_chord("Am7").third() == 3
    assert parse_chord("Am7").fifth() == 7
    assert parse_chord("Am7").seventh() == 10
    assert parse_chord("Cmaj7").seventh() == 11
    assert parse_chord("Csus4").third() is None
    assert parse_chord("C").seventh() is None
    assert parse_chord("Bdim7").seventh() == 9
    assert parse_chord("Bm7b5").seventh() == 10
    for sixth in ("C6", "Am6", "C6/9"):  # 9 is a sixth here, not a diminished seventh
        assert parse_chord(sixth).seventh() is None
    assert parse_chord("Cdim").fifth() == 6
    assert parse_chord("Am7").pitch_classes() == (9, 0, 4, 7)


@pytest.mark.parametrize(
    ("numeral", "root", "intervals"),
    [
        ("ii7", 2, (0, 3, 7, 10)),
        ("V7", 7, (0, 4, 7, 10)),
        ("vii°", 11, (0, 3, 6)),
        ("bVII", 10, (0, 4, 7)),
        ("Imaj7", 0, (0, 4, 7, 11)),
        ("vii", 11, (0, 3, 7)),  # plain lower-case vii is a minor triad
        ("v7", 7, (0, 3, 7, 10)),
        ("viiø7", 11, (0, 3, 6, 10)),
        ("IV", 5, (0, 4, 7)),
        ("vi", 9, (0, 3, 7)),
        ("#iv°", 6, (0, 3, 6)),
        ("Vsus4", 7, (0, 5, 7)),
        ("ii9", 2, (0, 3, 7, 10, 14)),
        ("Iadd9", 0, (0, 4, 7, 14)),
        ("imaj7", 0, (0, 3, 7, 11)),
    ],
)
def test_roman_c_major(numeral, root, intervals):
    chord = chord_from_roman(numeral, C_MAJOR)
    assert (chord.root, chord.intervals) == (root, intervals)


def test_roman_symbols():
    assert chord_from_roman("ii7", C_MAJOR).symbol == "Dm7"
    assert chord_from_roman("V7", C_MAJOR).symbol == "G7"
    assert chord_from_roman("vii°", C_MAJOR).symbol == "Bdim"
    assert chord_from_roman("bVII", C_MAJOR).symbol == "A#"  # sharps-only NOTE_NAMES


def test_roman_a_minor():
    v7 = chord_from_roman("V7", A_MINOR)
    assert (v7.root, v7.intervals) == (4, (0, 4, 7, 10))
    iv = chord_from_roman("iv", A_MINOR)
    assert (iv.root, iv.intervals) == (2, (0, 3, 7))
    vi = chord_from_roman("VI", A_MINOR)
    assert (vi.root, vi.intervals) == (5, (0, 4, 7))
    i = chord_from_roman("i", A_MINOR)
    assert (i.root, i.intervals) == (9, (0, 3, 7))


# --- roman accidentals: the expected roots of phase-2.md 2.3.1 ---

ACCIDENTAL_NUMERALS = ("bII", "bIII", "bV", "bVI", "bVII", "#IV", "#vi°", "#vii°")
ACCIDENTAL_ROOTS = {  # key -> root pitch class per numeral above
    "C major": (1, 3, 6, 8, 10, 6, 10, 0),
    "A minor": (10, 0, 3, 5, 7, 3, 6, 8),
    "A harmonic minor": (10, 0, 3, 5, 7, 3, 6, 8),
    "A melodic minor": (10, 0, 3, 5, 7, 3, 6, 8),
    "D Dorian": (3, 5, 8, 10, 0, 8, 11, 1),
    "E Phrygian": (5, 7, 10, 0, 2, 10, 1, 3),
    "F Lydian": (6, 8, 11, 1, 3, 11, 3, 5),
    "G Mixolydian": (8, 10, 1, 3, 5, 1, 5, 6),
}


@pytest.mark.parametrize(
    ("key", "numeral", "root"),
    [(key, n, root) for key, roots in ACCIDENTAL_ROOTS.items() for n, root in zip(ACCIDENTAL_NUMERALS, roots, strict=True)]
    + [
        ("E Locrian", "bV", 10),
        ("E Locrian", "bII", 5),
        ("C Lydian", "#IV", 6),
        ("E Phrygian", "#II", 6),
        ("F Lydian", "bIV", 10),
        ("C Lydian Augmented", "bV", 7),
        ("C Lydian Augmented", "#V", 8),
    ],
)
def test_roman_accidental_roots(key, numeral, root):
    assert chord_from_roman(numeral, parse_key(key)).root == root


@pytest.mark.parametrize(
    ("key", "numeral", "root"),
    [
        ("A minor", "III", 0),
        ("A minor", "VI", 5),
        ("A minor", "VII", 7),
        ("A harmonic minor", "VII", 8),
        ("A harmonic minor", "vii°", 8),
        ("A melodic minor", "VI", 6),
        ("A melodic minor", "VII", 8),
    ],
)
def test_roman_plain_numerals_are_scale_degrees(key, numeral, root):
    assert chord_from_roman(numeral, parse_key(key)).root == root


def test_roman_accidental_keeps_quality():
    for numeral, root, intervals in [
        ("bVII7", 7, (0, 4, 7, 10)),
        ("bvii", 7, (0, 3, 7)),
        ("#vii°7", 8, (0, 3, 6, 9)),
        ("bIIImaj7", 0, (0, 4, 7, 11)),
    ]:
        chord = chord_from_roman(numeral, A_MINOR)
        assert (chord.root, chord.intervals) == (root, intervals), numeral
    assert chord_from_roman("bVII", A_MINOR).symbol == "G"


def test_roman_accidentals_use_intervals_not_name():
    key = key_from_intervals(9, [0, 2, 3, 5, 7, 8, 10], "Custom")
    assert chord_from_roman("bVII", key).root == 7
    assert chord_from_roman("#vii°", key).root == 8


@pytest.mark.parametrize("root", [0, 9])
@pytest.mark.parametrize("scale", [name for name, ivs in SCALES.items() if len(ivs) == 7])
def test_roman_accidental_invariants(scale, root):
    key = Key(root, SCALES[scale], scale)
    for degree, numeral in enumerate(["I", "II", "III", "IV", "V", "VI", "VII"], start=1):
        plain = chord_from_roman(numeral, key).root
        flat = chord_from_roman("b" + numeral, key).root
        sharp = chord_from_roman("#" + numeral, key).root
        assert plain == key.degree_pitch_class(degree)
        lowered, raised = (plain - 1) % 12, (plain + 1) % 12
        if scale == "Major":
            assert (flat, sharp) == (lowered, raised), numeral
        else:
            assert flat in (plain, lowered) and sharp in (plain, raised), numeral


def test_roman_errors():
    with pytest.raises(ValueError, match="roman numerals need a 7-note scale"):
        chord_from_roman("V7", parse_key("A minor pentatonic"))
    with pytest.raises(ValueError):
        chord_from_roman("V13", C_MAJOR)
    with pytest.raises(ValueError):
        chord_from_roman("imaj9", C_MAJOR)


def test_parse_chord_or_roman():
    assert parse_chord_or_roman("ii7", C_MAJOR).symbol == "Dm7"
    assert parse_chord_or_roman("bVII", C_MAJOR).root == 10
    assert parse_chord_or_roman("Bb", None).root == 10  # upper-case B is a chord symbol
    assert parse_chord_or_roman("G7/B", None).bass == 11
    with pytest.raises(ValueError, match=r"roman numeral 'ii7' needs a key"):
        parse_chord_or_roman("ii7", None)


# --- voicing: the fixed values of phase-2.md 2.4 ---


def test_progression_c_f_g_c_voice_leading():
    chords = [parse_chord(s) for s in ["C", "F", "G", "C"]]
    assert voice_progression(chords, "close", 0, 60, 79) == [
        [60, 64, 67],
        [60, 65, 69],
        [62, 67, 71],
        [64, 67, 72],
    ]


def test_voice_fixed_values():
    cmaj7 = parse_chord("Cmaj7")
    c = parse_chord("C")
    assert voice(cmaj7, "drop2", low=48, high=72) == [55, 60, 64, 71]
    assert voice(cmaj7, "open", 0, 48, 72) == [48, 55, 64, 71]
    assert voice(parse_chord("Am7"), "shell", low=48) == [57, 60, 67]
    assert voice(c, "open", low=60) == [60, 67, 76]
    assert voice(cmaj7, "spread", 0, 36, 72) == [36, 52, 55, 59]
    assert voice(c, "close", inversion=1, low=60) == [64, 67, 72]


def test_voice_more():
    c = parse_chord("C")
    assert voice(c, "close", low=60) == [60, 64, 67]
    assert voice(c, "close", inversion=2, low=60) == [67, 72, 76]
    assert voice(c, "close", inversion=3, low=60) == [60, 64, 67]  # k mod n
    assert voice(parse_chord("Csus4"), "shell", low=60) == [60, 65, 67]
    assert voice(parse_chord("Bdim7"), "shell", low=48) == [59, 62, 68]  # B D G#
    assert voice(parse_chord("C"), "shell", low=60) == [60, 64, 67]
    # slash bass at the bottom, the rest above it
    assert voice(parse_chord("C/E"), "close", low=48, high=72) == [52, 60, 64, 67]
    assert voice(parse_chord("G7/B"), "close", low=48, high=79) == [59, 67, 71, 74, 77]
    # shell ignores the slash bass
    assert voice(parse_chord("C7/E"), "shell", low=48) == [48, 52, 58]
    with pytest.raises(ValueError):
        voice(c, "weird")


def test_voice_leading_off_keeps_inversion():
    chords = [parse_chord(s) for s in ["C", "F", "G", "C"]]
    out = voice_progression(chords, "close", 1, 60, 79, voice_leading=False)
    assert out == [voice(ch, "close", 1, 60, 79) for ch in chords]
    assert out[0] == [64, 67, 72]
    # each is first inversion: lowest note is the third
    for ch, v in zip(chords, out):
        assert (v[0] - ch.root) % 12 == ch.third()


def test_voice_progression_does_not_mutate():
    chords = [Chord(0, (0, 4, 7), "C"), Chord(5, (0, 4, 7), "F")]
    before = list(chords)
    voice_progression(chords, "close", 0, 60, 79)
    assert chords == before
