"""The sweep of the cases: what no step recorded (slice 320, State Management).

A judgement that never came back, and a wait that lasted too long, each at the time it
fell due. The sweep of the mandates goes first, in the same transaction: it is what
closes the case of a hold (325, D7).
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_cases
from amoeba.store.case_sessions import live_session_of
from amoeba.store.mandate_sweep import mandates_due, sweep_mandates
from amoeba.store.row_values import encode_timestamp, integer, text
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.sessions import session_machine_names
from amoeba.store.vocabulary import NoticeEvent

if TYPE_CHECKING:
    from amoeba.store.store import Transaction
    from amoeba.store.sweep_times import SweepTimes


def sweep_cases(transaction: Transaction, now: datetime, times: SweepTimes) -> None:
    """Record what fell due, then delete what is past its keep time. In this order one
    pass brings a judgement that died long ago to its end. A session that asked and is
    live is told that its question closed by age (324, D7)."""
    sweep_mandates(transaction, now, times)
    stamp = encode_timestamp(now)
    transaction.execute(sql_cases.LAPSE_JUDGEMENTS, (stamp,))
    _tell_of_age(transaction, now, times.stale_seconds)
    transaction.execute(sql_cases.AGE_CASES, (stamp,))
    transaction.execute(sql_cases.DELETE_EXPIRED_CASES, (stamp,))


def cases_due(transaction: Transaction, now: datetime, times: SweepTimes) -> bool:
    """Whether ``sweep_cases`` has anything to do; reads only."""
    stamp = encode_timestamp(now)
    row = transaction.execute(
        sql_cases.SELECT_CASES_DUE, (stamp, stamp, stamp)
    ).fetchone()
    if row is None:
        raise AssertionError("the due check of the cases returned no row")
    return integer(row[0], "sweep due") == 1 or mandates_due(transaction, now, times)


def _tell_of_age(transaction: Transaction, now: datetime, stale_seconds: float) -> None:
    """Write the notice of each question that is about to close by age. It is written
    once, since the same transaction closes the case."""
    aging = transaction.execute(
        sql_cases.SELECT_AGING_QUESTIONS, (encode_timestamp(now),)
    ).fetchall()
    for row in aging:
        conversation = text(row[1], "cases.conversation_id")
        session = live_session_of(transaction, conversation, now, stale_seconds)
        if session is None:
            continue
        new = NewNotice(
            case_id=integer(row[0], "cases.case_id"),
            event=NoticeEvent.AGED,
            member_id=session.member_id,
            session_id=session.session_id,
            machine=session_machine_names(transaction)[session.session_id],
            question=text(row[2], "cases.question"),
            words="",
        )
        write_notice(transaction, new, now)
