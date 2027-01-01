import pytest

from spektr.language import make_events
from spektr.language.resolver import Event, make_pitched_events, resolve_event_pitches
from spektr.music.pitch import Pitch


def test_resolve_empty_group() -> None:
    result = make_events("", 0.0, 1.0)
    assert result == []


def test_resolve_single_note() -> None:
    result = make_events("C4", 0.0, 1.0)
    assert result == [Event("C4", 0.0, 1.0)]


def test_resolve_rhythm_group() -> None:
    result = make_events("C [C C]", 0.0, 1.0)
    assert result == [Event("C", 0.0, 0.5), Event("C", 0.5, 0.25), Event("C", 0.75, 0.25)]


def test_resolve_nested_rhythm_group() -> None:
    result = make_events("C [[C C] C]", 0.0, 1.0)
    assert result == [
        Event("C", 0.0, 0.5),
        Event("C", 0.5, 0.125),
        Event("C", 0.625, 0.125),
        Event("C", 0.75, 0.25),
    ]


def test_resolve_tie() -> None:
    result = make_events("C~C", 0.0, 1.0)
    assert result == [Event("C", 0.0, 1.0)]


def test_resolve_rest() -> None:
    result = make_events("C _ C _", 0.0, 1.0)
    assert result == [Event("C", 0.0, 0.25), Event("C", 0.5, 0.25)]


def test_resolve_fails_on_invalid_group() -> None:
    with pytest.raises(ValueError, match="Cannot tie notes across a rhythmic gap"):
        make_events("C ~ [] C", 0.0, 1.0)


def test_resolve_event_pitches() -> None:
    events = [
        Event("C", 0.0, 0.5),
        Event("D'", 0.5, 0.5),
        Event("E", 1.0, 0.5),
    ]

    resolved_events = resolve_event_pitches(events)

    assert resolved_events[0].pitch == Pitch("C", 0, 4)
    assert resolved_events[1].pitch == Pitch("D", 0, 5)
    assert resolved_events[2].pitch == Pitch("E", 0, 5)
    assert [e.start for e in resolved_events] == [0.0, 0.5, 1.0]
    assert [e.duration for e in resolved_events] == [0.5, 0.5, 0.5]


def test_make_pitched_events() -> None:
    pattern = "C#4 [C' Cb,]"
    events = make_pitched_events(pattern, 0.0, 4.0)
    assert events[0].pitch == Pitch("C", 1, 4)
    assert events[1].pitch == Pitch("C", 0, 5)
    assert events[2].pitch == Pitch("C", -1, 4)
    assert [e.start for e in events] == [0.0, 2.0, 3.0]
    assert [e.duration for e in events] == [2.0, 1.0, 1.0]


def test_resolve_chord() -> None:
    pattern = "<C4 E4>"
    events = make_pitched_events(pattern, 0.0, 4.0)
    assert events[0].pitch == Pitch("C", 0, 4)
    assert events[1].pitch == Pitch("E", 0, 4)
    assert events[0].start == events[1].start == 0.0
    assert events[0].duration == events[1].duration == 4.0


def test_resolve_note_and_chord() -> None:
    pattern = "D4 <C4 E4>"
    events = make_pitched_events(pattern, 0.0, 4.0)
    assert events[0].pitch == Pitch("D", 0, 4)
    assert events[1].pitch == Pitch("C", 0, 4)
    assert events[2].pitch == Pitch("E", 0, 4)
    assert events[0].start == 0.0
    assert events[0].duration == 2.0
    assert events[1].start == events[2].start == 2.0
    assert events[1].duration == events[2].duration == 2.0


def test_chord_octave_resolution() -> None:
    pattern = "D4 <C E'> D D"
    events = make_pitched_events(pattern, 0.0, 4.0)
    assert events[0].pitch == Pitch("D", 0, 4)
    assert events[1].pitch == Pitch("C", 0, 4)
    assert events[2].pitch == Pitch("E", 0, 5)
    assert events[3].pitch == Pitch("D", 0, 5)
    assert events[4].pitch == Pitch("D", 0, 5)


def test_chord_in_nested_group() -> None:
    events = make_pitched_events("[D4 <C E'>]", 0.0, 4.0)
    assert events[0].start == 0.0
    assert events[0].duration == 2.0
    assert events[1].start == events[2].start == 2.0
    assert events[1].duration == events[2].duration == 2.0
