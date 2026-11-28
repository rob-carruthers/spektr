# ruff: noqa: C901, PLR0912
from __future__ import annotations

from dataclasses import dataclass, field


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
class NoteNode:
    """A note node in the syntax tree."""

    pitch: str
    tie_to_prev: bool = False


@dataclass
class RestNode:
    """A rest node in the syntax tree."""


@dataclass
class Group:
    """A group of nodes."""

    children: list[NoteNode | Group | RestNode] = field(default_factory=list)


@dataclass
class Event:
    """An event with pitch, start time and duration."""

    pitch: str
    start: float
    duration: float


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
            case "~":
                flush_note()
                tokens.append(TieToken())
            case char if char.lower() in "abcdefg":
                current_note += char
            case char if char in "0123456789,'":
                if not current_note:
                    msg = "No current note to append octave to"
                    raise ValueError(msg)
                current_note += char
                flush_note()
            case char if char == "#":
                if not current_note:
                    msg = "No current note to append sharp to"
                    raise ValueError(msg)
                current_note += char
            case char if char == "-":
                if not current_note:
                    msg = "No current note to append flat to"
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
