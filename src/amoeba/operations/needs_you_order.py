"""The one order of ``needs_you`` (slice 324, D1): by part, then by what an entry
stalls, then the oldest first. Pure. Every reader keeps the order it is given."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, datetime
from typing import Final

from amoeba.operations.needs_you_models import NeedsYouEntry, NeedsYouPart, Stalls

_PARTS: Final = tuple(NeedsYouPart)
_STALLS: Final = tuple(Stalls)
#: Stands for a time that is not known, after every known one.
_NO_TIME: Final = datetime.max.replace(tzinfo=UTC)
#: Stands for the number of an entry that is no case.
_NO_NUMBER: Final = 0


def in_order(entries: Iterable[NeedsYouEntry]) -> tuple[NeedsYouEntry, ...]:
    """``entries``, sorted. Messages of one time stay as they are given, which is the
    order they were sent in."""
    return tuple(sorted(entries, key=_place))


def _place(entry: NeedsYouEntry) -> tuple[int, int, datetime, int, str, str]:
    number = _NO_NUMBER if entry.case is None else entry.case.case
    name, pause = "", ""
    if entry.run is not None:
        name, pause = entry.run.run_id, entry.run.paused_at or ""
    elif entry.session is not None:
        name = entry.session.session_id
    return (
        _PARTS.index(entry.part),
        _STALLS.index(entry.stalls),
        _NO_TIME if entry.since is None else entry.since,
        number,
        name,
        pause,
    )
