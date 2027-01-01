import math

import pytest

from spektr.music.pitch import Pitch, UnresolvedPitch, parse_pitch, resolve_octaves


def test_unresolved_pitch_creation() -> None:
    pitch = UnresolvedPitch("C", 1, 0)
    assert pitch.note == "C"
    assert pitch.accidental == 1
    assert pitch.octave_offset == 0
    assert pitch.octave is None


def test_unresolved_pitch_creation_absolute_octave() -> None:
    pitch = UnresolvedPitch("C", 1, octave=4)
    assert pitch.note == "C"
    assert pitch.accidental == 1
    assert pitch.octave_offset == 0
    assert pitch.octave == 4


def test_unresolved_pitch_rejects_relative_and_absolute_octave() -> None:
    with pytest.raises(ValueError, match="Relative and absolute octave specified"):
        UnresolvedPitch("C", 0, octave_offset=1, octave=4)


def test_pitch_creation() -> None:
    pitch = Pitch("C", 1, 4)
    assert pitch.note == "C"
    assert pitch.accidental == 1
    assert pitch.octave == 4


@pytest.mark.parametrize("cls", [Pitch, UnresolvedPitch])
def test_invalid_pitch_creation(cls: type[Pitch] | type[UnresolvedPitch]) -> None:
    invalid = "Z"
    with pytest.raises(ValueError, match=f"Invalid pitch class: {invalid}"):
        cls(invalid, 1, 4)


@pytest.mark.parametrize("cls", [Pitch, UnresolvedPitch])
def test_invalid_accidental_creation(cls: type[Pitch] | type[UnresolvedPitch]) -> None:
    invalid = 3
    with pytest.raises(ValueError, match=rf"Invalid accidental: {invalid}"):
        cls("C", invalid, 4)


@pytest.mark.parametrize("cls", [Pitch, UnresolvedPitch])
def test_pitch_normalises_note(cls: type[Pitch] | type[UnresolvedPitch]) -> None:
    assert cls("c", 0, 4).note == "C"


@pytest.mark.parametrize("cls", [Pitch, UnresolvedPitch])
def test_pitch_equality(cls: type[Pitch] | type[UnresolvedPitch]) -> None:
    assert cls("C", 0, 4) == cls("C", 0, 4)


@pytest.mark.parametrize("offset", [-2, -1, 0, 1, 2])
def test_unresolved_pitch_octave_offset(offset: int) -> None:
    pitch = UnresolvedPitch("C", 0, offset)
    assert pitch.octave_offset == offset


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("C", UnresolvedPitch("C", 0, 0)),
        ("C#", UnresolvedPitch("C", 1, 0)),
        ("Cs", UnresolvedPitch("C", 1, 0)),
        ("C##", UnresolvedPitch("C", 2, 0)),
        ("Css", UnresolvedPitch("C", 2, 0)),
        ("D-", UnresolvedPitch("D", -1, 0)),
        ("Db", UnresolvedPitch("D", -1, 0)),
        ("D--", UnresolvedPitch("D", -2, 0)),
        ("Dbb", UnresolvedPitch("D", -2, 0)),
        ("E'", UnresolvedPitch("E", 0, 1)),
        ("F,,", UnresolvedPitch("F", 0, -2)),
    ],
)
def test_parse_pitch(src: str, expected: UnresolvedPitch) -> None:
    assert parse_pitch(src) == expected


def test_parse_pitch_relative_and_absolute_fails() -> None:
    invalid = "C,4"
    with pytest.raises(ValueError, match="Relative and absolute octave specified"):
        parse_pitch(invalid)


@pytest.mark.parametrize("invalid", ["C###", "C---", "C#-", "Cs-", "Cb-", "C#s"])
def test_parse_pitch_invalid_accidentals(invalid: str) -> None:
    with pytest.raises(ValueError, match="Invalid accidental"):
        parse_pitch(invalid)


def test_parse_empty_pitch() -> None:
    invalid = ""
    msg = f"Pitch string is too short: `{invalid}`"
    with pytest.raises(ValueError, match=msg):
        parse_pitch(invalid)


def test_parse_mixed_relative_absolute_octave() -> None:
    invalid = "C,'"
    msg = "Both higher and lower"
    with pytest.raises(ValueError, match=msg):
        parse_pitch(invalid)


@pytest.mark.parametrize("invalid", ["#", "-", "'", ",", "H", "C,#"])
def test_parse_pitch_no_note(invalid: str) -> None:
    with pytest.raises(ValueError, match="No valid note"):
        parse_pitch(invalid)


def test_resolve_octaves() -> None:
    unresolved = [
        UnresolvedPitch("C", 0),
        UnresolvedPitch("D", 0, 1),
        UnresolvedPitch("E", 0),
        UnresolvedPitch("F", 0, -1),
        UnresolvedPitch("G", 0, octave=6),
        UnresolvedPitch("A", 0),
    ]
    expected_octaves = [4, 5, 5, 4, 6, 6]

    resolved_pitches: list[Pitch] = resolve_octaves(unresolved)
    assert [p.octave for p in resolved_pitches] == expected_octaves
    assert [p.accidental for p in resolved_pitches] == [u.accidental for u in unresolved]
    assert [p.note for p in resolved_pitches] == [u.note for u in unresolved]


def test_resolve_octaves_absolute_resets() -> None:
    unresolved = [
        UnresolvedPitch("C", 0, octave=4),
        UnresolvedPitch("C", 0, octave=5),
        UnresolvedPitch("C", 0),
    ]
    expected_octaves = [4, 5, 5]

    resolved_pitches: list[Pitch] = resolve_octaves(unresolved)
    assert [p.octave for p in resolved_pitches] == expected_octaves


@pytest.mark.parametrize(
    ("initial_octave", "offset"),
    [
        (6, 1),
        (6, 0),
        (0, -1),
        (0, 1),
    ],
)
def test_resolve_octaves_custom_initial_octave(initial_octave: int, offset: int) -> None:
    unresolved = [UnresolvedPitch("C", 0, offset)]
    expected_octaves = [initial_octave + offset]

    resolved_pitches: list[Pitch] = resolve_octaves(unresolved, initial_octave=initial_octave)
    assert [p.octave for p in resolved_pitches] == expected_octaves


@pytest.mark.parametrize(
    ("note", "accidental", "octave", "expected_midi_number"),
    [
        ("A", 0, 4, 69),
        ("A", 0, 3, 57),
        ("A", 1, 3, 58),
        ("E", -1, 3, 51),
        ("C", 0, 4, 60),
        ("B", 0, 3, 59),
        ("C", -1, 4, 59),
    ],
)
def test_midi_number(note: str, accidental: int, octave: int, expected_midi_number: int) -> None:
    assert Pitch(note, accidental, octave).midi_number == expected_midi_number


@pytest.mark.parametrize(
    ("note", "accidental", "octave", "a4", "expected_hz"),
    [
        ("A", 0, 4, 440.0, 440.0),
        ("A", 0, 5, 440.0, 880.0),
        ("A", 0, 3, 440.0, 220.0),
        ("C", 0, 4, 440.0, 261.625565),
        ("C", 1, 4, 440.0, 277.182631),
        ("A", 0, 4, 442.0, 442.0),
    ],
)
def test_hz(note: str, accidental: int, octave: int, a4: float, expected_hz: float) -> None:
    hz = Pitch(note, accidental, octave).hz(a4)
    assert math.isclose(hz, expected_hz, rel_tol=1e-6)
