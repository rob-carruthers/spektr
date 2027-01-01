"""Classes and methods for representing pitch.

These include converting string representations such as `C#4` to internal objects and converting
this pitch to a frequency.
"""

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass

from spektr.music.constants import ACCIDENTALS, NOTE_OFFSETS

NOTE_PATTERN = re.compile(r"^([A-Ga-g])([#sb-]*)([,']*)(\d)?$")


def _validate_pitch(note: str, accidental: int) -> str:
    note = note.upper()

    if note not in "ABCDEFG":
        msg = f"Invalid pitch class: {note}"
        raise ValueError(msg)

    if accidental not in (-2, -1, 0, 1, 2):
        msg = f"Invalid accidental: {accidental}"
        raise ValueError(msg)

    return note


@dataclass
class UnresolvedPitch:
    """A pitch whose octave could be absolute or relative to a preceding pitch."""

    note: str
    accidental: int
    octave_offset: int = 0
    octave: int | None = None

    def __post_init__(self) -> None:
        """Validate note and accidental."""
        self.note = _validate_pitch(self.note, self.accidental)

        if self.octave_offset != 0 and self.octave is not None:
            msg = "Relative and absolute octave specified."
            raise ValueError(msg)


@dataclass
class Pitch:
    """A pitch whose octave has been resolved to an absolute octave."""

    note: str
    accidental: int
    octave: int

    def __post_init__(self) -> None:
        """Validate note and accidental."""
        self.note = _validate_pitch(self.note, self.accidental)

    @property
    def midi_number(self) -> int:
        """The canonical MIDI number of this pitch."""
        return 12 + NOTE_OFFSETS[self.note] + (self.octave * 12) + self.accidental

    def hz(self, a4: float = 440.0) -> float:
        """Return frequency in Hz using a4 as the reference tuning."""
        if a4 <= 0:
            msg = "Reference frequency must be positive."
            raise ValueError(msg)

        midi_offset = self.midi_number - 69
        return a4 * math.pow(2, midi_offset / 12)


def get_accidental(accidental: str) -> int | None:
    """Convert a string accidental representation to a semitone-modifier integer."""
    return ACCIDENTALS.get(accidental)


def parse_pitch(src: str) -> UnresolvedPitch:
    """Parse a string representation of pitch.

    This creates an `UnresolvedPitch` since the octave specified could be either:
      - An absolute octave, e.g. C4, or
      - A relative octave, e.g. C' - at the octave which is one octave above that of the previous
        pitch in a sequence.
    """
    if not src:
        msg = f"Pitch string is too short: `{src}`"
        raise ValueError(msg)

    parsed = re.match(NOTE_PATTERN, src)

    if parsed is None:
        msg = f"No valid note found: `{src}`"
        raise ValueError(msg)

    note, accidental_str, octave_offset, octave = parsed.groups()

    accidental = get_accidental(accidental_str)
    if accidental is None:
        msg = f"Invalid accidental: `{accidental_str}`"
        raise ValueError(msg)

    if len(set(octave_offset or "")) > 1:
        msg = f"Both higher and lower relative octave specified: `{src}`"
        raise ValueError(msg)

    offset = (octave_offset or "").count("'") - (octave_offset or "").count(",")

    if octave is not None and offset != 0:
        msg = f"Relative and absolute octave specified: `{src}`"
        raise ValueError(msg)

    return UnresolvedPitch(
        note=note,
        accidental=accidental,
        octave_offset=offset,
        octave=int(octave) if octave is not None else None,
    )


def resolve_octaves(src: Sequence[UnresolvedPitch], initial_octave: int = 4) -> list[Pitch]:
    """Resolve octaves in a sequence of UnresolvedPitches.

    Because octave notation can be either relative or absolute, a pitch's octave can depend on
    a preceding pitch or the default initial octave (as in LilyPond).
    """
    current_octave = initial_octave
    output: list[Pitch] = []

    for unresolved in src:
        if unresolved.octave is None:
            octave = current_octave + unresolved.octave_offset
        else:
            octave = unresolved.octave

        output.append(Pitch(unresolved.note, unresolved.accidental, octave))
        current_octave = octave

    return output
