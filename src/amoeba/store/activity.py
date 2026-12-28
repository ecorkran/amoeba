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
from functools import partial
from typing import Final

from amoeba.store.activity_lines import (
    ActivityLine,
    RecordPlace,
    line_from_row,
    place_from_row,
    position_from_row,
)
from amoeba.store.activity_position import (
    EVENT_ORDER,
    ActivityKey,
    ActivityPosition,
)
from amoeba.store.decisions import Unread, UnreadRecords
from amoeba.store.row_values import encode_timestamp
from amoeba.store.sessions import oldest_live_heartbeat
from amoeba.store.sql_activity import (
    AFTER_EVERY_TIME,
    BEFORE_EVERY_TIME,
    SELECT_MACHINE_IS_KNOWN,
    PositionForm,
    Source,
    bound_statement,
    place_statement,
    rows_statement,
)
from amoeba.store.sql_activity_filters import UnreadClause
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.store import Transaction
from amoeba.store.vocabulary import KIND_OF_EVENT, ActivityKind

#: How many rows of one source a read looks at, whatever they turn out to be (D2).
ACTIVITY_SCAN_LIMIT: Final = 5000


@dataclass(frozen=True)
class ActivityPage:
    """Some lines in the list's order, and where the next page starts."""

    lines: tuple[ActivityLine, ...]
    #: ``None`` when there is nothing older to look at.
    next: ActivityPosition | None


@dataclass(frozen=True)
class ActivityFilter:
    """What a page is narrowed to (D3); a line must match every one that is given."""

    kind: ActivityKind | None = None
    program: str | None = None
    #: A member's id.
    member: str | None = None
    #: A machine's name.
    machine: str | None = None
    #: Only the answers and the cases above the markers it holds.
    unread: Unread | None = None

    @property
    def oldest(self) -> str:
        """The time no matching line is older than. With ``unread`` it keeps a source
        from stopping among records that were read long ago."""
        if self.unread is None or self.unread.earliest is None:
            return BEFORE_EVERY_TIME
        return self.unread.earliest

    def rules_out(self, source: Source) -> bool:
        """Whether none of the source's rows can match, so it is not read at all."""
        if self.kind is not None and KIND_OF_EVENT[source.event] is not self.kind:
            return True
        if self.unread is not None:
            records = self._unread_of(source)
            if records is None or records.count == 0:
                return True
        return self.machine is not None and source.machine_clause is None

    def _unread_of(self, source: Source) -> UnreadRecords | None:
        """The unread records the source's rows can be among."""
        if self.unread is None or source.unread_clause is None:
            return None
        match source.unread_clause:
            case UnreadClause.ANSWER:
                return self.unread.answers
            case UnreadClause.CASE:
                return self.unread.cases

    def clauses(self, source: Source) -> list[tuple[str, object]]:
        """Each given filter's clause for the source, with the value it takes."""
        unread = self._unread_of(source)
        pairs = (
            (source.member_clause, self.member),
            (source.program_clause, self.program),
            (source.machine_clause, self.machine),
            (source.unread_clause, None if unread is None else unread.marker),
        )
        return [
            (clause, value)
            for clause, value in pairs
            if clause is not None and value is not None
        ]


#: Every line.
NO_FILTER: Final = ActivityFilter()


@dataclass(frozen=True)
class _Start:
    """A position as one source's statements take it."""

    form: PositionForm
    parameters: tuple[object, ...]


def read_activity(
    transaction: Transaction,
    *,
    now: datetime,
    stale_seconds: float,
    narrowed: ActivityFilter = NO_FILTER,
    before: ActivityPosition | None,
    page_size: int,
    scan_limit: int,
) -> ActivityPage:
    """The page of lines that starts right after ``before``, or at the newest.

    It can hold fewer than ``page_size`` lines, or none, and still have a ``next``: a
    source came to its scan limit, and what is older is on a later page. A filter does
    not raise the limit: rows are counted before it is applied.
    """
    starts = [
        (source, _start(source, before))
        for source in SOURCES
        if not narrowed.rules_out(source)
    ]
    floor = _floor(
        [
            _scan_end(transaction, source, start, narrowed.oldest, scan_limit)
            for source, start in starts
        ]
    )
    read = partial(
        _lines,
        transaction,
        narrowed=narrowed,
        now=now,
        heartbeat=oldest_live_heartbeat(now, stale_seconds),
        oldest=narrowed.oldest if floor is None else floor.at,
        limit=page_size + 1,
    )
    lines = [
        line
        for source, start in starts
        for line in read(source, start)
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
    transaction: Transaction,
    source: Source,
    start: _Start,
    oldest: str,
    scan_limit: int,
) -> ActivityPosition | None:
    """The last row the scan limit lets the source look at; ``None`` when it holds no
    more rows than that down to ``oldest``."""
    rows = transaction.execute(
        bound_statement(source, start.form),
        (*start.parameters, oldest, scan_limit - 1),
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
    *,
    narrowed: ActivityFilter,
    now: datetime,
    heartbeat: str,
    oldest: str,
    limit: int,
) -> list[ActivityLine]:
    facts = (heartbeat,) if source.facts_take_heartbeat else ()
    condition = (encode_timestamp(now),) if source.condition_takes_now else ()
    filters = narrowed.clauses(source)
    # A clause takes its one value at each of its marks.
    values = [value for clause, value in filters for _ in range(clause.count("?"))]
    rows = transaction.execute(
        rows_statement(source, start.form, [clause for clause, _ in filters]),
        (*facts, *start.parameters, oldest, *condition, *values, limit),
    ).fetchall()
    return [line_from_row(source, row) for row in rows]


def record_place(
    transaction: Transaction, kind: ActivityKind, key: ActivityKey
) -> RecordPlace | None:
    """Whose the record is and where it was made, by the columns its line is read with;
    ``None`` when nothing has the key. The row may be of another kind of the same
    table."""
    source = next(each for each in SOURCES if KIND_OF_EVENT[each.event] is kind)
    row = transaction.execute(place_statement(source), _key_values(key)).fetchone()
    return None if row is None else place_from_row(source, row)


def machine_is_known(transaction: Transaction, name: str) -> bool:
    """Whether a machine is registered as ``name``, or something kept names it."""
    for statement in SELECT_MACHINE_IS_KNOWN:
        row = transaction.execute(statement, (name,)).fetchone()
        if row is not None and row[0] == 1:
            return True
    return False
