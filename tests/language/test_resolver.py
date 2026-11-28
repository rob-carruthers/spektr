import pytest

from spektr.language import make_events
from spektr.language.tokenizer import Event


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
