import pytest

from spektr.language.parser import ChordNode, Group, NoteNode, RestNode, parse
from spektr.language.tokenizer import Token, tokenize


def test_parse_note() -> None:
    tokens: list[Token] = tokenize("C4")
    result = parse(tokens)

    assert isinstance(result, Group)
    assert len(result.children) == 1
    assert isinstance(result.children[0], NoteNode)
    assert result.children[0].pitch == "C4"


def test_parse_nested_group() -> None:
    tokens: list[Token] = tokenize("[[]]")
    result = parse(tokens)

    assert isinstance(result, Group)
    assert len(result.children) == 1
    assert isinstance(result.children[0], Group)


def test_parse_consecutive_repeated_notes() -> None:
    result = parse(tokenize("C4 . ."))

    assert len(result.children) == 3
    assert all(isinstance(child, NoteNode) for child in result.children)
    assert [child.pitch for child in result.children] == ["C4", "C4", "C4"]  # ty: ignore[missing-union-attribute]


def test_parse_tied_note() -> None:
    tokens = tokenize("C4 ~ C4")
    result = parse(tokens)

    assert isinstance(result, Group)
    assert len(result.children) == 2
    assert isinstance(result.children[0], NoteNode)
    assert isinstance(result.children[1], NoteNode)
    assert not result.children[0].tie_to_prev
    assert result.children[1].tie_to_prev


def test_parse_tied_repeated_note() -> None:
    tokens = tokenize("C4 ~ .")
    result = parse(tokens)

    assert isinstance(result, Group)
    assert len(result.children) == 2
    assert isinstance(result.children[0], NoteNode)
    assert isinstance(result.children[1], NoteNode)
    assert not result.children[0].tie_to_prev
    assert result.children[1].tie_to_prev
    assert result.children[0].pitch == result.children[1].pitch


def test_parse_repeat_after_new_note() -> None:
    result = parse(tokenize("C4 D4 ."))

    assert [child.pitch for child in result.children] == ["C4", "D4", "D4"]  # ty: ignore[missing-union-attribute]


def test_parse_rest() -> None:
    tokens = tokenize("_")
    result = parse(tokens)
    assert isinstance(result, Group)
    assert len(result.children) == 1
    assert isinstance(result.children[0], RestNode)


def test_tokenizer_type_validation() -> None:
    tokens = [object()]
    with pytest.raises(ValueError, match="Unrecognised token"):
        parse(tokens)  # ty: ignore[invalid-argument-type]


def test_unmatched_close_token() -> None:
    tokens: list[Token] = tokenize("]")
    with pytest.raises(ValueError, match=r"Close group attempted at top-level."):
        parse(tokens)


def test_value_error_on_tie_over_different_pitches() -> None:
    tokens: list[Token] = tokenize("C4 ~ D4")
    with pytest.raises(ValueError, match="Note can only be tied to another note of the same pitch"):
        parse(tokens)


def test_value_error_on_tie_before_first_note() -> None:
    tokens: list[Token] = tokenize("~ D")
    with pytest.raises(ValueError, match="Tie attempted before first note"):
        parse(tokens)


def test_value_error_on_two_consecutive_ties() -> None:
    tokens: list[Token] = tokenize("D4 ~ ~")
    with pytest.raises(ValueError, match="Two consecutive ties encountered"):
        parse(tokens)


def test_value_error_on_unfinished_tie() -> None:
    tokens: list[Token] = tokenize("D4 ~ ")
    with pytest.raises(ValueError, match="Tie has no following note"):
        parse(tokens)


def test_value_error_on_tie_over_rest() -> None:
    tokens: list[Token] = tokenize("D4 ~ _ ")
    with pytest.raises(ValueError, match="Rest cannot follow tie"):
        parse(tokens)


def test_value_error_on_unfinished_group() -> None:
    tokens: list[Token] = tokenize("[")
    with pytest.raises(ValueError, match="Unclosed group"):
        parse(tokens)


def test_value_error_on_erroneous_repeat() -> None:
    tokens: list[Token] = tokenize(".")
    with pytest.raises(ValueError, match="Repeat attempted with no previous note"):
        parse(tokens)


def test_value_error_on_empty_chord() -> None:
    tokens: list[Token] = tokenize("<>")
    with pytest.raises(ValueError, match="Empty chord"):
        parse(tokens)


def test_value_error_on_unclosed_chord() -> None:
    tokens: list[Token] = tokenize("<C4")
    with pytest.raises(ValueError, match="Unclosed chord"):
        parse(tokens)


def test_value_error_on_unopened_chord() -> None:
    tokens: list[Token] = tokenize("C4>")
    with pytest.raises(ValueError, match="Close chord encountered without opening chord"):
        parse(tokens)


def test_value_error_on_nested_chord() -> None:
    tokens: list[Token] = tokenize("<C4 <E4 G4>>")
    with pytest.raises(ValueError, match="Only notes are allowed inside chords"):
        parse(tokens)


def test_chord_parse() -> None:
    tokens = tokenize("<C4 E4>")
    result = parse(tokens)
    assert result.children == [ChordNode(["C4", "E4"])]


def test_singleton_chord_parse() -> None:
    tokens = tokenize("<C4>")
    result = parse(tokens)
    assert result.children == [ChordNode(["C4"])]


def test_group_chord_parse() -> None:
    tokens = tokenize("[C4 <C4 E4>]")
    result = parse(tokens)
    assert isinstance(result.children[0], Group)
    assert result.children[0].children == [NoteNode("C4"), ChordNode(["C4", "E4"])]
