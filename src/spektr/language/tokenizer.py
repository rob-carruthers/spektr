"""Tokenizer for language."""
# ruff: noqa: C901, PLR0912, PLR0915

from dataclasses import dataclass


@dataclass
class Token:
    """Base class for a token in language tokenizer."""


@dataclass
class NoteToken(Token):
    """Token representing a note, which will become a note on/set/off.

    Attributes
    ----------
    value : str
        Value of the whole token containing pitch, octave etc. Duration is not specified; it is
        inferred from rhythmic grouping.

    """

    value: str


@dataclass
class RestToken(Token):
    """Token representing a musical rest."""


@dataclass
class RepeatToken(Token):
    """Token representing a repeat of the previous note."""


@dataclass
class OpenGroupToken(Token):
    """Token representing an opening of a rhythmic group, allocating equal duration to its children.

    Can be nested.
    """


@dataclass
class CloseGroupToken(Token):
    """Token representing closing of a rhythmic group."""


@dataclass
class TieToken(Token):
    """Token representing a tied note."""


@dataclass
class OpenChordToken(Token):
    """Token representing an opening of a chord group.

    Notes within the chord group will sound simultaneously. Cannot be nested.
    """


@dataclass
class CloseChordToken(Token):
    """Token representing closing of a chord group."""


def tokenize(pattern: str) -> list[Token]:
    """Convert a musical pattern string into a sequence of tokens."""
    tokens: list[Token] = []
    current_note: str = ""

    def flush_note() -> None:
        nonlocal current_note
        if current_note:
            tokens.append(NoteToken(current_note))
        current_note = ""

    for char in pattern:
        match char:
            case "_":
                flush_note()
                tokens.append(RestToken())
            case ".":
                flush_note()
                tokens.append(RepeatToken())
            case "[":
                flush_note()
                tokens.append(OpenGroupToken())
            case "]":
                flush_note()
                tokens.append(CloseGroupToken())
            case "<":
                flush_note()
                tokens.append(OpenChordToken())
            case ">":
                flush_note()
                tokens.append(CloseChordToken())
            case "~":
                flush_note()
                tokens.append(TieToken())
            case char if char.lower() in "abcdefg":
                if current_note and char.lower() != "b":
                    flush_note()
                current_note += char
            case char if char in "0123456789":
                if not current_note:
                    msg = "No current note to append octave to"
                    raise ValueError(msg)
                current_note += char
                flush_note()
            case char if char in ",'":
                if not current_note:
                    msg = "No current note to append octave to"
                    raise ValueError(msg)
                current_note += char
            case char if char in "#s-b":
                if not current_note:
                    msg = "No current note to append accidental to"
                    raise ValueError(msg)
                current_note += char
            case item if item.isspace():
                flush_note()
            case _:
                msg = f"Unexpected token: {char}"
                raise ValueError(msg)
    if current_note:
        tokens.append(NoteToken(current_note))

    return tokens
