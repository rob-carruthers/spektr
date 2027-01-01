"""Rhythm resolver for language."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from spektr.language.parser import ChordNode, Group, NoteNode, RestNode, parse
from spektr.language.tokenizer import tokenize
from spektr.music.pitch import Pitch, parse_pitch, resolve_octaves


@dataclass
class Event:
    """An event with unparsed/unresolved pitch, start time and duration."""

    pitch: str
    start: float
    duration: float


@dataclass
class PitchedEvent:
    """An event with pitch, start time and duration."""

    pitch: Pitch
    start: float
    duration: float


def _resolve_into(group: Group, start: float, duration: float, events: list[Event]) -> None:  # noqa: C901
    if not group.children:
        return

    child_dur = duration / len(group.children)
    current_position = start
    for item in group.children:
        match item:
            case Group():
                _resolve_into(item, current_position, child_dur, events)
            case NoteNode():
                if item.tie_to_prev:
                    if not events:
                        msg = "Cannot tie note without preceding event"
                        raise ValueError(msg)

                    previous = events[-1]

                    if item.pitch != previous.pitch:
                        msg = "Note can only be tied to another note of the same pitch"
                        raise ValueError(msg)

                    if not math.isclose(previous.start + previous.duration, current_position):
                        msg = "Cannot tie notes across a rhythmic gap"
                        raise ValueError(msg)

                    previous.duration += child_dur
                else:
                    events.append(Event(item.pitch, current_position, child_dur))
            case ChordNode():
                events.extend(Event(pitch, current_position, child_dur) for pitch in item.pitches)
            case RestNode():
                pass
            case _:
                raise TypeError

        current_position += child_dur


def resolve_rhythm(group: Group, start: float, duration: float) -> list[Event]:
    """Resolve a (possibly nested) Group of nodes into events with rhythm/duration data."""
    events: list[Event] = []
    _resolve_into(group, start, duration, events)
    return events


def make_events(pattern: str, start: float, pattern_duration: float) -> list[Event]:
    """Make a resolved list of Events from a string pattern."""
    tokens = tokenize(pattern)
    parsed = parse(tokens)
    return resolve_rhythm(parsed, start, pattern_duration)


def resolve_event_pitches(events: Sequence[Event]) -> list[PitchedEvent]:
    unresolved = [parse_pitch(e.pitch) for e in events]
    resolved = resolve_octaves(unresolved)

    return [PitchedEvent(r, e.start, e.duration) for e, r in zip(events, resolved, strict=True)]


def make_pitched_events(pattern: str, start: float, pattern_duration: float) -> list[PitchedEvent]:
    events = make_events(pattern, start, pattern_duration)
    return resolve_event_pitches(events)
