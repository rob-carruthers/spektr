"""Parser for language."""

# ruff: noqa: PLR0912, C901, PLR0915
# TODO(rob-carruthers): Fully document language
from __future__ import annotations

from dataclasses import dataclass, field

from spektr.language.tokenizer import (
    CloseGroupToken,
    NoteToken,
    OpenGroupToken,
    RepeatToken,
    RestToken,
    TieToken,
    Token,
)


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


def parse(tokens: list[Token]) -> Group:
    """Parse tokens into a nested musical syntax tree."""
    groups: list[Group] = [Group()]
    last_note: NoteNode | None = None
    pending_tie: bool = False

    for token in tokens:
        match token:
            case OpenGroupToken():
                groups.append(Group())

            case CloseGroupToken():
                if len(groups) == 1:
                    msg = "Close group attempted at top-level."
                    raise ValueError(msg)
                ended_group = groups.pop()
                groups[-1].children.append(ended_group)

            case NoteToken(value):
                note = NoteNode(value)
                if pending_tie:
                    if last_note is not None and value != last_note.pitch:
                        msg = "Note can only be tied to another note of the same pitch"
                        raise ValueError(msg)
                    note.tie_to_prev = True

                groups[-1].children.append(note)
                last_note = note
                pending_tie = False

            case RestToken():
                if pending_tie:
                    msg = "Rest cannot follow tie"
                    raise ValueError(msg)
                groups[-1].children.append(RestNode())
                last_note = None

            case RepeatToken():
                if last_note is None:
                    msg = "Repeat attempted with no previous note"
                    raise ValueError(msg)
                note = NoteNode(last_note.pitch, tie_to_prev=pending_tie)
                groups[-1].children.append(note)
                pending_tie = False
                last_note = note

            case TieToken():
                if last_note is None:
                    msg = "Tie attempted before first note"
                    raise ValueError(msg)
                if pending_tie:
                    msg = "Two consecutive ties encountered"
                    raise ValueError(msg)

                pending_tie = True

            case _:
                msg = "Unrecognised token"
                raise ValueError(msg)

    if pending_tie:
        msg = "Tie has no following note"
        raise ValueError(msg)

    if len(groups) != 1:
        msg = "Unclosed group"
        raise ValueError(msg)

    return groups[0]
