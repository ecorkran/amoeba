"""A line the activity list should give, as its tests write it by hand (slice 384)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from amoeba.store.activity_position import ActivityKey
from amoeba.store.row_values import encode_timestamp
from amoeba.store.vocabulary import ActivityEvent

#: What tells two lines apart: the event, its record and its time.
type Identity = tuple[ActivityEvent, ActivityKey, str]


@dataclass(frozen=True)
class ExpectedLine:
    """One line the list should give, and every filter value that should keep it."""

    event: ActivityEvent
    key: ActivityKey
    #: The time as the store writes it.
    at: str
    members: frozenset[str]
    programs: frozenset[str]
    machine: str | None = None

    @property
    def identity(self) -> Identity:
        return (self.event, self.key, self.at)


def line(
    event: ActivityEvent,
    key: ActivityKey,
    moment: datetime,
    members: Iterable[str],
    programs: Iterable[str],
    machine: str | None = None,
) -> ExpectedLine:
    return ExpectedLine(
        event,
        key,
        encode_timestamp(moment),
        frozenset(members),
        frozenset(programs),
        machine,
    )
