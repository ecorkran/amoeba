"""Where the activity list resumes: a time, an event and a record's id (384 D2).

A record's id has one text form, used in a line, in a position and in a record's
address. Inside the store it is the key of the record's row: a text, a number, or the
pair that names a question.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from amoeba.store.vocabulary import KIND_OF_EVENT, ActivityEvent, ActivityKind

#: A record's key: a message's or wake's id, a row's number, or a question's run and
#: pause. Keys of one event are always of one form, so they compare.
type ActivityKey = str | int | tuple[str, str]

#: The highest integer SQLite holds; a higher one cannot be bound.
MAX_ROW_NUMBER: Final = 2**63 - 1

#: The kinds whose key is a text.
_TEXT_KINDS: Final = frozenset(
    {ActivityKind.REQUEST, ActivityKind.NOTE, ActivityKind.WAKE, ActivityKind.MESSAGE}
)
#: Between a question's run and its pause. A pause holds none, a run may.
_PAUSE_MARK: Final = "@"
#: Between a record's kind and its id.
_KIND_MARK: Final = ":"
#: Between the parts of a position. A time and an event hold none, an id may.
_PART_MARK: Final = ","

#: Each event's place among lines of the same time.
EVENT_ORDER: Final = {event: place for place, event in enumerate(ActivityEvent)}


def key_text(kind: ActivityKind, key: ActivityKey) -> str:
    """The text form of a record's key."""
    match key:
        case (run_id, paused_at) if kind is ActivityKind.QUESTION:
            return f"{run_id}{_PAUSE_MARK}{paused_at}"
        case str() if kind in _TEXT_KINDS:
            return key
        case int() if kind is not ActivityKind.QUESTION and kind not in _TEXT_KINDS:
            return str(key)
        case _:
            raise ValueError(f"{key!r} is not the key of a {kind}")


def key_from_text(kind: ActivityKind, text: str) -> ActivityKey:
    """The key ``text`` names, or ``ValueError`` when it can name no ``kind``."""
    if kind is ActivityKind.QUESTION:
        run_id, mark, paused_at = text.rpartition(_PAUSE_MARK)
        if not (run_id and mark and paused_at):
            raise ValueError(f"not a question's id, <run id>@<paused at>: {text!r}")
        return (run_id, paused_at)
    if kind in _TEXT_KINDS:
        if not text:
            raise ValueError(f"the id of a {kind} is empty")
        return text
    if not (text.isascii() and text.isdigit() and 1 <= int(text) <= MAX_ROW_NUMBER):
        raise ValueError(f"the id of a {kind} is a number from 1 up: {text!r}")
    return int(text)


def record_from_text(text: str) -> tuple[ActivityKind, ActivityKey]:
    """The record ``<kind>:<id>`` names. The kind ends at the first colon: an id may
    hold one.

    Raises:
        ValueError: There is no colon, no such kind, or no such id of that kind.
    """
    kind_name, mark, key = text.partition(_KIND_MARK)
    if not mark:
        raise ValueError(f"not a record, <kind>:<id>: {text!r}")
    try:
        kind = ActivityKind(kind_name)
    except ValueError as error:
        raise ValueError(
            f"not a kind: {kind_name!r}; the kinds are {', '.join(ActivityKind)}"
        ) from error
    return kind, key_from_text(kind, key)


def record_text(kind: ActivityKind, key: ActivityKey) -> str:
    """``<kind>:<id>``, which ``record_from_text`` reads back."""
    return f"{kind}{_KIND_MARK}{key_text(kind, key)}"


@dataclass(frozen=True)
class ActivityPosition:
    """One line's place in the list. The next page starts right after it."""

    #: The time as the store writes it, so it compares as text.
    at: str
    event: ActivityEvent
    key: ActivityKey

    @property
    def sort_key(self) -> tuple[str, int, ActivityKey]:
        """Highest first is the list's order: newest, then D1's order of events, then
        the highest key."""
        return (self.at, -EVENT_ORDER[self.event], self.key)

    def to_text(self) -> str:
        """``<time>,<event>,<id>``, which ``position_from_text`` reads back."""
        return _PART_MARK.join(
            (self.at, self.event, key_text(KIND_OF_EVENT[self.event], self.key))
        )


def position_from_text(text: str) -> ActivityPosition:
    """The position ``text`` names, its time as it was given.

    Raises:
        ValueError: The text has not three parts, or names no event or no such id.
    """
    parts = text.split(_PART_MARK, 2)
    if len(parts) != 3:
        raise ValueError(f"not a position, <time>,<event>,<id>: {text!r}")
    at, event_name, key = parts
    try:
        event = ActivityEvent(event_name)
    except ValueError as error:
        raise ValueError(f"not an event: {event_name!r}") from error
    return ActivityPosition(
        at=at, event=event, key=key_from_text(KIND_OF_EVENT[event], key)
    )
