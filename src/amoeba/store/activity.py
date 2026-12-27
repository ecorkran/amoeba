"""The activity list: every source read from one position and merged (slice 384, D2).

A page takes two passes. The first asks each source where its scan limit ends, reading
its index alone. A source that ends there has not answered for anything older, so the
newest such end is the page's floor. The second reads each source's rows down to the
floor. A page's cost therefore does not grow with the store.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from amoeba.store.activity_lines import (
    ActivityLine,
    line_from_row,
    position_from_row,
)
from amoeba.store.activity_position import (
    EVENT_ORDER,
    ActivityKey,
    ActivityPosition,
)
from amoeba.store.row_values import encode_timestamp
from amoeba.store.sql_activity import (
    AFTER_EVERY_TIME,
    BEFORE_EVERY_TIME,
    PositionForm,
    Source,
    bound_statement,
    rows_statement,
)
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.store import Transaction

#: How many rows of one source a read looks at, whatever they turn out to be (D2).
ACTIVITY_SCAN_LIMIT: Final = 5000


@dataclass(frozen=True)
class ActivityPage:
    """Some lines in the list's order, and where the next page starts."""

    lines: tuple[ActivityLine, ...]
    #: ``None`` when there is nothing older to look at.
    next: ActivityPosition | None


@dataclass(frozen=True)
class _Start:
    """A position as one source's statements take it."""

    form: PositionForm
    parameters: tuple[object, ...]


def read_activity(
    transaction: Transaction,
    *,
    now: datetime,
    before: ActivityPosition | None,
    page_size: int,
    scan_limit: int,
) -> ActivityPage:
    """The page of lines that starts right after ``before``, or at the newest.

    It can hold fewer than ``page_size`` lines, or none, and still have a ``next``: a
    source came to its scan limit, and what is older is on a later page.
    """
    starts = [(source, _start(source, before)) for source in SOURCES]
    floor = _floor(
        [_scan_end(transaction, source, start, scan_limit) for source, start in starts]
    )
    oldest = BEFORE_EVERY_TIME if floor is None else floor.at
    lines = [
        line
        for source, start in starts
        for line in _lines(transaction, source, start, now, oldest, page_size + 1)
        if floor is None or line.position.sort_key >= floor.sort_key
    ]
    lines.sort(key=lambda line: line.position.sort_key, reverse=True)
    if len(lines) > page_size:
        kept = tuple(lines[:page_size])
        return ActivityPage(kept, kept[-1].position)
    return ActivityPage(tuple(lines), floor)


def _start(source: Source, before: ActivityPosition | None) -> _Start:
    if before is None:
        return _Start(PositionForm.AFTER, (AFTER_EVERY_TIME,))
    if source.event is before.event:
        return _Start(PositionForm.OWN, (before.at, *_key_values(before.key)))
    earlier = EVENT_ORDER[source.event] < EVENT_ORDER[before.event]
    return _Start(PositionForm.BEFORE if earlier else PositionForm.AFTER, (before.at,))


def _key_values(key: ActivityKey) -> tuple[object, ...]:
    return key if isinstance(key, tuple) else (key,)


def _scan_end(
    transaction: Transaction, source: Source, start: _Start, scan_limit: int
) -> ActivityPosition | None:
    """The last row the scan limit lets the source look at; ``None`` when it holds no
    more rows than that."""
    rows = transaction.execute(
        bound_statement(source, start.form),
        (*start.parameters, BEFORE_EVERY_TIME, scan_limit - 1),
    ).fetchall()
    return position_from_row(source, rows[0]) if len(rows) > 1 else None


def _floor(ends: Sequence[ActivityPosition | None]) -> ActivityPosition | None:
    """The newest place a source stopped at; ``None`` when none did."""
    return max(
        (end for end in ends if end is not None),
        key=lambda end: end.sort_key,
        default=None,
    )


def _lines(
    transaction: Transaction,
    source: Source,
    start: _Start,
    now: datetime,
    oldest: str,
    limit: int,
) -> list[ActivityLine]:
    condition = (encode_timestamp(now),) if source.condition_takes_now else ()
    rows = transaction.execute(
        rows_statement(source, start.form),
        (*start.parameters, oldest, *condition, limit),
    ).fetchall()
    return [line_from_row(source, row) for row in rows]
