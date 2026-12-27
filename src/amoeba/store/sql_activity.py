"""SQL for the activity list: what a source is, and its two statements (384 D2).

A source reads one table by the index on its event's time. The index is named with
``INDEXED BY``: left to choose, SQLite takes another one and sorts every row it finds,
and a migration that forgets an index makes the read fail at once instead.

Every source's rows are aliased ``r`` and select the same columns first, so one reader
turns them into lines (``store.activity_lines``). What a line's state is worked out from
follows them and differs by kind. The sources are in ``sql_activity_sources``.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Final

from amoeba.store.vocabulary import ActivityEvent

#: Above and below every stored time, compared as text.
AFTER_EVERY_TIME: Final = "~"
BEFORE_EVERY_TIME: Final = ""


class PositionForm(Enum):
    """How a source's event stands to the position's, in D1's order (D2)."""

    #: Before it: rows with an earlier time.
    BEFORE = "before"
    #: The same event: rows below its time and key.
    OWN = "own"
    #: After it: rows with that time or an earlier one.
    AFTER = "after"


@dataclass(frozen=True)
class Source:
    """The rows of one event and how to read them. Every field is SQL but ``event``."""

    event: ActivityEvent
    table: str
    index: str
    time: str
    keys: tuple[str, ...]
    #: Who, where and the texts, in ``_COLUMNS``' order.
    columns: str
    #: What ``state`` and ``detail`` are worked out from.
    facts: str
    #: The condition of a partial index, which every row it holds meets.
    index_condition: str = "TRUE"
    #: Which of the rows are the event (D1).
    condition: str = "TRUE"
    joins: str = ""
    #: Whether ``condition`` ends with a ``?`` for the time of the read.
    condition_takes_now: bool = False

    @property
    def rows(self) -> str:
        """The table, read by the source's index."""
        return f"{self.table} AS r INDEXED BY {self.index}"

    @property
    def order(self) -> str:
        return ", ".join(f"{column} DESC" for column in (self.time, *self.keys))


def _position_clause(source: Source, form: PositionForm) -> str:
    match form:
        case PositionForm.BEFORE:
            return f"{source.time} < ?"
        case PositionForm.AFTER:
            return f"{source.time} <= ?"
        case PositionForm.OWN:
            columns = (source.time, *source.keys)
            marks = ", ".join("?" for _ in columns)
            return f"({', '.join(columns)}) < ({marks})"


def _from_position(source: Source, form: PositionForm) -> str:
    """The rows the index gives from the position down to a time."""
    return (
        f"{_position_clause(source, form)} AND {source.time} >= ? "
        f"AND {source.index_condition}"
    )


def bound_statement(source: Source, form: PositionForm) -> str:
    """The row the scan limit ends at, and the one after it: read from the index alone.

    Parameters: the position's, the oldest time looked at, the scan limit less one.
    """
    return (
        f"SELECT {', '.join((source.time, *source.keys))} FROM {source.rows} "
        f"WHERE {_from_position(source, form)} "
        f"ORDER BY {source.order} LIMIT 2 OFFSET ?"
    )


def rows_statement(source: Source, form: PositionForm) -> str:
    """The event's rows from the position, in the list's order.

    Parameters: the position's, the oldest time looked at, the time of the read for a
    source whose condition takes it, how many rows at most.
    """
    return (
        f"SELECT {', '.join((source.time, *source.keys))}, {source.columns}, "
        f"{source.facts} FROM {source.rows} {source.joins} "
        f"WHERE {_from_position(source, form)} AND {source.condition} "
        f"ORDER BY {source.order} LIMIT ?"
    )
