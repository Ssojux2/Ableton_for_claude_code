import copy

import pytest

from ableton_cc.theory import (
    fit_to_scale,
    humanize,
    parse_grid_value,
    parse_key,
    quantize,
    scale_velocity,
    swing,
    transpose,
)


def n(pitch=60, start=0.0, duration=0.25, velocity=100, **extra):
    return {"pitch": pitch, "start": start, "duration": duration, "velocity": velocity, **extra}


def test_transpose():
    notes = [n(60), n(64, id=7)]
    out = transpose(notes, 12)
    assert [x["pitch"] for x in out] == [72, 76]
    assert out[1]["id"] == 7
    assert [x["pitch"] for x in notes] == [60, 64]


def test_transpose_range_error_counts_notes():
    notes = [n(120), n(118), n(116), n(100)]
    with pytest.raises(ValueError, match=r"^transpose \+12 would push 3 notes above 127$"):
        transpose(notes, 12)
    with pytest.raises(ValueError, match=r"transpose -5 would push 2 notes below 0"):
        transpose([n(3), n(4), n(5)], -5)


def test_parse_grid_value():
    assert parse_grid_value("1/16") == 0.25
    assert parse_grid_value("1/8T") == pytest.approx(1 / 3)
    assert parse_grid_value("1/4.") == 1.5
    assert parse_grid_value(0.5) == 0.5
    assert parse_grid_value(1) == 1.0
    assert parse_grid_value("1/8") == 0.5
    assert parse_grid_value("0.25") == 0.25
    with pytest.raises(ValueError):
        parse_grid_value("1/0")
    with pytest.raises(ValueError):
        parse_grid_value("sixteenth")
    with pytest.raises(ValueError):
        parse_grid_value(0)


def test_quantize_fixed_values():
    notes = [n(start=0.1), n(start=0.9), n(start=1.3)]
    assert [x["start"] for x in quantize(notes, 0.5)] == pytest.approx([0.0, 1.0, 1.5])
    assert [x["start"] for x in quantize(notes, 0.5, strength=0.5)] == pytest.approx([0.05, 0.95, 1.4])
    assert [x["start"] for x in quantize(notes, "1/8")] == pytest.approx([0.0, 1.0, 1.5])
    assert [x["start"] for x in notes] == [0.1, 0.9, 1.3]


def test_quantize_durations():
    notes = [n(duration=0.1), n(duration=0.6), n(duration=1.3)]
    out = quantize(notes, 0.5, durations=True)
    assert [x["duration"] for x in out] == [0.5, 0.5, 1.5]
    assert [x["duration"] for x in quantize(notes, 0.5)] == [0.1, 0.6, 1.3]


def test_swing():
    notes = [n(start=0.0), n(start=0.25), n(start=0.5), n(start=0.7502), n(start=0.3)]
    out = swing(notes, 0.5)
    assert [round(x["start"], 6) for x in out] == [0.0, 0.291667, 0.5, round(0.7502 + 0.5 * 0.25 / 3, 6), 0.3]
    out = swing([n(start=0.5), n(start=1.0)], 1.0, unit=0.5)
    assert [round(x["start"], 6) for x in out] == [0.666667, 1.0]


def test_humanize():
    notes = [n(start=0.0, velocity=1), n(start=1.0, velocity=127), n(start=2.0, velocity=64)]
    a = humanize(notes, 0.05, 10, seed=3)
    b = humanize(notes, 0.05, 10, seed=3)
    assert a == b
    assert a != humanize(notes, 0.05, 10, seed=4)
    for orig, x in zip(notes, a):
        assert x["start"] >= 0.0
        assert abs(x["start"] - orig["start"]) <= 0.05
        assert 1 <= x["velocity"] <= 127
        assert abs(x["velocity"] - orig["velocity"]) <= 10
    assert humanize(notes, 0.0, 0.0, seed=9) == notes
    assert [x["start"] for x in notes] == [0.0, 1.0, 2.0]


def test_humanize_draw_order():
    import random

    rng = random.Random(7)
    notes = [n(start=1.0, velocity=80), n(start=2.0, velocity=90)]
    expected = []
    for x in notes:
        start = max(0.0, x["start"] + rng.uniform(-0.1, 0.1))
        vel = max(1, min(127, round(x["velocity"] + rng.uniform(-5, 5))))
        expected.append((start, vel))
    out = humanize(notes, 0.1, 5, seed=7)
    assert [(x["start"], x["velocity"]) for x in out] == expected


def test_scale_velocity_fixed_values():
    assert scale_velocity([n(velocity=100)], mul=0.5)[0]["velocity"] == 50
    assert scale_velocity([n(velocity=64)], gamma=2)[0]["velocity"] == 32
    assert scale_velocity([n(velocity=100)], add=40)[0]["velocity"] == 127
    assert scale_velocity([n(velocity=10)], add=-40)[0]["velocity"] == 1
    assert scale_velocity([n(velocity=100)], mul=0.5, low=60)[0]["velocity"] == 60


def test_fit_to_scale_fixed_values():
    c = parse_key("C")
    out = fit_to_scale([n(61), n(63), n(66), n(64)], c)
    assert [x["pitch"] for x in out] == [60, 62, 65, 64]
    out = fit_to_scale([n(61), n(63), n(66)], c, "up")
    assert [x["pitch"] for x in out] == [62, 64, 67]
    # stays inside MIDI range: 126 (F#8) up would be 127 (G8); 127 is in C major already
    assert fit_to_scale([n(126)], c, "up")[0]["pitch"] == 127


def test_inputs_never_mutated():
    notes = [n(61, 0.1, 0.3, 100, id=1), n(66, 0.9, 0.6, 64, id=2)]
    saved = copy.deepcopy(notes)
    key = parse_key("C")
    transpose(notes, 2)
    quantize(notes, 0.5, 0.5, True)
    swing(notes, 0.5, 0.5)
    humanize(notes, 0.1, 10, 1)
    scale_velocity(notes, 0.5, 3, 2)
    fit_to_scale(notes, key)
    assert notes == saved


def test_humanize_leaves_the_field_with_no_amount_alone():
    notes = [n(start=-0.5, velocity=87.4)]
    assert humanize(notes, 0.0, 5, seed=3)[0]["start"] == -0.5
    assert humanize(notes, 0.05, 0.0, seed=3)[0]["velocity"] == 87.4
    # both draws still happen, so the other field's values do not depend on it
    assert humanize(notes, 0.0, 5, seed=3)[0]["velocity"] == humanize(notes, 0.05, 5, seed=3)[0]["velocity"]
