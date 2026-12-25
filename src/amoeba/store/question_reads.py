"""The reads of many questions at once: by member, by run, by state (slices 224, 383).

``store.questions`` re-exports these names. Every function takes an open transaction.
"""

from __future__ import annotations

from collections.abc import Sequence

from amoeba.store import sql
from amoeba.store.answers import answer_from_row
from amoeba.store.models import AnswerRecord, QuestionKey, QuestionRecord
from amoeba.store.question_rows import question_from_row
from amoeba.store.store import Transaction
from amoeba.store.vocabulary import QuestionState, ResumeOutcome


def open_questions(
    transaction: Transaction, member_ids: Sequence[str]
) -> tuple[QuestionRecord, ...]:
    """Every ``waiting_on_pm`` question of these members, oldest first by
    ``claimed_at``."""
    if not member_ids:
        return ()
    rows = transaction.execute(
        sql.select_open_questions(len(member_ids)),
        (QuestionState.WAITING_ON_PM.value, *member_ids),
    ).fetchall()
    return tuple(question_from_row(row) for row in rows)


def waiting_questions(transaction: Transaction) -> tuple[QuestionRecord, ...]:
    """Every ``waiting_on_pm`` question, whoever's, oldest first (383 D1)."""
    rows = transaction.execute(
        sql.SELECT_QUESTIONS_IN_STATE, (QuestionState.WAITING_ON_PM.value,)
    ).fetchall()
    return tuple(question_from_row(row) for row in rows)


def refused_questions(
    transaction: Transaction,
) -> tuple[tuple[QuestionRecord, AnswerRecord], ...]:
    """Every ``answered`` question whose latest answer is ``refused``, with that
    answer, in the answers' order (383 D1)."""
    rows = transaction.execute(
        sql.SELECT_QUESTIONS_BY_LATEST_OUTCOME,
        (QuestionState.ANSWERED.value, ResumeOutcome.REFUSED.value),
    ).fetchall()
    width = len(sql.ANSWER_COLUMNS.split(","))
    return tuple(
        (question_from_row(row[width:]), answer_from_row(row[:width])) for row in rows
    )


def member_questions_on_machine(
    transaction: Transaction, member_id: str, machine_id: int
) -> tuple[QuestionRecord, ...]:
    """The member's questions from runs on one machine: those neither answered nor
    closed first, then by last change, newest first (382, D4)."""
    rows = transaction.execute(
        sql.SELECT_MEMBER_QUESTIONS_ON_MACHINE,
        (
            member_id,
            machine_id,
            QuestionState.ANSWERED.value,
            QuestionState.CLOSED.value,
        ),
    ).fetchall()
    return tuple(question_from_row(row) for row in rows)


def latest_rows_by_run(
    transaction: Transaction, member_ids: Sequence[str]
) -> dict[str, tuple[QuestionRecord, AnswerRecord | None]]:
    """For each run that has a question of these members, the run's latest question
    (by ``claimed_at``) and that question's latest answer, keyed by ``run_id``.

    A run id is not known until ``sq`` is asked, so this reads every run of the
    members; a run with no entry has no row.
    """
    if not member_ids:
        return {}
    statement = sql.select_member_questions(len(member_ids))
    return _latest_rows(transaction, statement, member_ids)


def latest_rows_of_runs(
    transaction: Transaction, run_ids: Sequence[str]
) -> dict[str, tuple[QuestionRecord, AnswerRecord | None]]:
    """``latest_rows_by_run`` for runs that are known: the ones named, whoever's."""
    if not run_ids:
        return {}
    statement = sql.select_questions_of_runs(len(run_ids))
    return _latest_rows(transaction, statement, run_ids)


def _latest_rows(
    transaction: Transaction, statement: str, values: Sequence[str]
) -> dict[str, tuple[QuestionRecord, AnswerRecord | None]]:
    """The latest question of each run ``statement`` gives, oldest first, with its
    latest answer."""
    latest: dict[str, QuestionRecord] = {}
    for row in transaction.execute(statement, tuple(values)).fetchall():
        record = question_from_row(row)
        latest[record.key.run_id] = record  # oldest first: the last one wins
    if not latest:
        return {}
    answer_rows = transaction.execute(
        sql.select_answers_of_runs(len(latest)), tuple(latest)
    ).fetchall()
    newest: dict[QuestionKey, AnswerRecord] = {}
    for answer_row in answer_rows:
        answer = answer_from_row(answer_row)
        newest[answer.key] = answer  # seq order: the last one wins
    return {
        run_id: (record, newest.get(record.key)) for run_id, record in latest.items()
    }
