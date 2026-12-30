"""Reads and the one write behind ``decisions`` and ``mark_read`` (slice 224, D5, D7).

``answers_since`` joins each answer to its question and reads the member's programs,
oldest first. The store takes ``since`` as the UTC text it stores; turning the PM's
input into that text is the operation's job. ``advance_markers`` owns its one ``BEGIN
IMMEDIATE`` transaction so the checks against the last records and the moves are atomic.
Cases have a marker of their own (320 D6); ``store.cases`` reads them.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from functools import cache, partial
from typing import Final

from amoeba.store import sql, sql_cases
from amoeba.store.answers import answer_from_row
from amoeba.store.errors import StoreRowError
from amoeba.store.memberships import programs_of
from amoeba.store.models import AnswerRecord, QuestionRecord
from amoeba.store.question_rows import question_from_row
from amoeba.store.row_values import integer, optional_integer, optional_text
from amoeba.store.store import Store, Transaction

_ANSWER_WIDTH = len(sql.ANSWER_COLUMNS.split(","))
_QUESTION_WIDTH = len(sql.QUESTION_COLUMNS.split(","))


@dataclass(frozen=True)
class DecisionRow:
    """One recorded answer with the question, programs and override it belongs to."""

    answer: AnswerRecord
    question: QuestionRecord
    #: Every program the asking member's rows name, sorted.
    programs: tuple[str, ...]
    #: The newest earlier answer to the same question, or ``None`` for the first.
    prior_answer_seq: int | None


def read_marker(transaction: Transaction) -> int:
    """The PM's marker: the last answer ``seq`` they have seen."""
    return _number(transaction, sql.SELECT_MARKER)


def read_cases_marker(transaction: Transaction) -> int:
    """The last ``decision_no`` of a case the PM has seen."""
    return _number(transaction, sql_cases.SELECT_CASES_MARKER)


def _number(transaction: Transaction, statement: str) -> int:
    """The one integer of a query that always has a row."""
    row = transaction.execute(statement).fetchone()
    if row is None:
        raise StoreRowError("the PM's marker or its bound has no row")
    return integer(row[0], "the PM's marker or its bound")


@dataclass(frozen=True)
class UnreadRecords:
    """The records of one sort above its marker, all of them."""

    marker: int
    count: int
    #: The highest ``seq`` or ``decision_no``; ``None`` with none, as ``earliest`` is.
    highest: int | None
    #: When the activity list shows the earliest: an answer's ``recorded_at``, a case's
    #: ``opened_at``, as the store writes it.
    earliest: str | None


@dataclass(frozen=True)
class Unread:
    """What the PM has not marked read."""

    answers: UnreadRecords
    cases: UnreadRecords

    @property
    def count(self) -> int:
        return self.answers.count + self.cases.count

    @property
    def earliest(self) -> str | None:
        times = (self.answers.earliest, self.cases.earliest)
        return min((time for time in times if time is not None), default=None)


def unread_records(transaction: Transaction) -> Unread:
    return Unread(
        answers=_unread(
            transaction, read_marker(transaction), sql.SELECT_UNREAD_ANSWERS
        ),
        cases=_unread(
            transaction,
            read_cases_marker(transaction),
            sql_cases.SELECT_UNREAD_CASES,
        ),
    )


def _unread(transaction: Transaction, marker: int, statement: str) -> UnreadRecords:
    row = transaction.execute(statement, (marker,)).fetchone()
    if row is None:
        raise StoreRowError("COUNT(*) returned no row")
    return UnreadRecords(
        marker=marker,
        count=integer(row[0], "the unread records"),
        highest=optional_integer(row[1], "the highest unread record"),
        earliest=optional_text(row[2], "the time of the earliest unread record"),
    )


def answers_since(
    transaction: Transaction,
    *,
    after_seq: int | None = None,
    since: str | None = None,
    program: str | None = None,
) -> tuple[DecisionRow, ...]:
    """Answers after ``after_seq`` or recorded at or after ``since`` (UTC text),
    oldest first by ``seq``; ``program`` narrows to that program's members, a removed
    one by the rows it kept.

    Raises:
        ValueError: Not exactly one of ``after_seq`` and ``since`` was given.
    """
    if (after_seq is None) == (since is None):
        raise ValueError("give exactly one of after_seq and since")
    statement = (
        sql.SELECT_DECISIONS_AFTER_SEQ
        if after_seq is not None
        else sql.SELECT_DECISIONS_SINCE
    )
    parameters: list[object] = [after_seq if after_seq is not None else since]
    if program is not None:
        statement += sql.DECISIONS_PROGRAM_CLAUSE
        parameters.append(program)
    rows = transaction.execute(statement + sql.DECISIONS_ORDER, parameters).fetchall()
    # Each member's once: many answers, few members, and a statement for each.
    programs = cache(partial(programs_of, transaction))
    return tuple(_decision(row, programs) for row in rows)


def decision_of(transaction: Transaction, seq: int) -> DecisionRow | None:
    """The one answer with this number."""
    row = transaction.execute(sql.SELECT_DECISION, (seq,)).fetchone()
    return None if row is None else _decision(row, partial(programs_of, transaction))


def _decision(
    row: tuple[object, ...], programs: Callable[[str], tuple[str, ...]]
) -> DecisionRow:
    """``row`` as an answer to its question; ``programs`` gives a member's."""
    question_end = _ANSWER_WIDTH + _QUESTION_WIDTH
    question = question_from_row(row[_ANSWER_WIDTH:question_end])
    return DecisionRow(
        answer=answer_from_row(row[:_ANSWER_WIDTH]),
        question=question,
        programs=programs(question.member_id),
        prior_answer_seq=optional_integer(row[question_end], "prior answer seq"),
    )


class MarkerMove(StrEnum):
    """How an attempt to advance a marker ended."""

    MOVED = "moved"
    UNCHANGED = "unchanged"
    BEYOND_LAST_RECORD = "beyond_last_record"


@dataclass(frozen=True)
class MarkerResult:
    """A marker before and after an attempt; equal unless it ``moved``."""

    move: MarkerMove
    previous: int
    current: int


@dataclass(frozen=True)
class MarkersResult:
    """The result for each marker; ``None`` for one that was not asked for."""

    answers: MarkerResult | None
    cases: MarkerResult | None


@dataclass(frozen=True)
class _Marker:
    """The queries of one marker."""

    read: str
    #: The highest number it may take.
    highest: str
    raise_to: str


_ANSWERS_MARKER: Final = _Marker(
    sql.SELECT_MARKER, sql.SELECT_MAX_ANSWER_SEQ, sql.RAISE_MARKER
)
_CASES_MARKER: Final = _Marker(
    sql_cases.SELECT_CASES_MARKER,
    sql_cases.SELECT_HIGHEST_DECISION_NO,
    sql_cases.RAISE_CASES_MARKER,
)


def advance_markers(
    store: Store, *, through: int | None = None, cases_through: int | None = None
) -> MarkersResult:
    """Raise the answers' marker to ``through`` and the cases' to ``cases_through``,
    never lower one.

    One ``BEGIN IMMEDIATE`` transaction. When either number is above the last record's
    (0 when there are none) nothing is written: the caller has not seen it.
    """
    with store.write() as transaction:
        asked = ((_ANSWERS_MARKER, through), (_CASES_MARKER, cases_through))
        beyond = [
            number is not None and number > _number(transaction, marker.highest)
            for marker, number in asked
        ]
        answers, cases = (
            None
            if number is None
            else _advance(transaction, marker, number, beyond=above, held=any(beyond))
            for (marker, number), above in zip(asked, beyond, strict=True)
        )
    return MarkersResult(answers, cases)


def _advance(
    transaction: Transaction, marker: _Marker, number: int, *, beyond: bool, held: bool
) -> MarkerResult:
    """``held`` when nothing may be written, because of this number or the other."""
    previous = _number(transaction, marker.read)
    if held:
        move = MarkerMove.BEYOND_LAST_RECORD if beyond else MarkerMove.UNCHANGED
        return MarkerResult(move, previous, previous)
    transaction.execute(marker.raise_to, (number,))
    current = _number(transaction, marker.read)
    move = MarkerMove.MOVED if current > previous else MarkerMove.UNCHANGED
    return MarkerResult(move, previous, current)
