import pytest

from spektr.language.parser import (
    CloseGroupToken,
    NoteToken,
    OpenGroupToken,
    RestToken,
    TieToken,
)
from spektr.language.tokenizer import tokenize


def test_tokenize_empty_input() -> None:
    tokens = tokenize("")
    assert len(tokens) == 0


def test_tokenize_empty_group() -> None:
    tokens = tokenize("[]")
    assert len(tokens) == 2
    assert isinstance(tokens[0], OpenGroupToken)
    assert isinstance(tokens[1], CloseGroupToken)


def test_tokenize_nested_group() -> None:
    tokens = tokenize("[[]]")
    assert len(tokens) == 4
    assert isinstance(tokens[0], OpenGroupToken)
    assert isinstance(tokens[1], OpenGroupToken)
    assert isinstance(tokens[2], CloseGroupToken)
    assert isinstance(tokens[3], CloseGroupToken)


def test_tokenize_rest() -> None:
    tokens = tokenize("_")
    assert len(tokens) == 1
    assert isinstance(tokens[0], RestToken)


def test_tokenize_single_note() -> None:
    tokens = tokenize("C4")
    assert len(tokens) == 1
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == "C4"


def test_tokenize_single_note_default_octave() -> None:
    tokens = tokenize("C")
    assert len(tokens) == 1
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == "C"


@pytest.mark.parametrize("mod", [",", "'"])
def test_tokenize_single_note_relative_octave(mod: str) -> None:
    tokens = tokenize(f"C{mod}")
    assert len(tokens) == 1
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == f"C{mod}"


def test_tokenize_single_note_with_sharp() -> None:
    tokens = tokenize("C#4")
    assert len(tokens) == 1
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == "C#4"


def test_tokenize_single_note_with_flat() -> None:
    tokens = tokenize("C-4")
    assert len(tokens) == 1
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == "C-4"


def test_tokenize_note_separated_by_space() -> None:
    tokens = tokenize("C4 C4")
    assert len(tokens) == 2
    assert isinstance(tokens[0], NoteToken)
    assert tokens[0].value == "C4"
    assert isinstance(tokens[1], NoteToken)
    assert tokens[1].value == "C4"


def test_tokenize_tied_note() -> None:
    tokens = tokenize("C4 ~ C4")
    assert len(tokens) == 3
    assert isinstance(tokens[0], NoteToken)
    assert isinstance(tokens[1], TieToken)
    assert isinstance(tokens[2], NoteToken)


@pytest.mark.parametrize("invalid", ["!", "£", "H", "J"])
def test_tokenizer_raises_on_unexpected(invalid: str) -> None:
    with pytest.raises(ValueError, match=f"Unexpected token: {invalid}"):
        tokenize(invalid)


def test_tokenize_octave_without_note() -> None:
    with pytest.raises(ValueError, match="No current note to append octave to"):
        tokenize("4")


def test_tokenize_sharp_without_note() -> None:
    with pytest.raises(ValueError, match="No current note to append sharp to"):
        tokenize("#")


def test_tokenize_flat_without_note() -> None:
    with pytest.raises(ValueError, match="No current note to append flat to"):
        tokenize("-")
