"""How a case moves and ends (slice 320, State Management).

A judgement ends in ``settle_case`` or ``leave_case``, and a decision the agent did
not act on in ``decline_case``. A case that is the user's is closed by their next words
in that conversation, by an answer to it, by a dismissal (324, D4) or by age. The sweep
records what no step did: a judgement that never came back, and a wait that lasted too
long, each at the time it fell due.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_cases
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_orders import CaseOrder, encode_orders
from amoeba.store.case_sessions import live_session_of
from amoeba.store.case_values import CaseClosedReason, CaseNeeds, CaseReason
from amoeba.store.cases import CaseBasis, encode_basis
from amoeba.store.machines import acting_machine_name
from amoeba.store.row_values import encode_timestamp, integer, text
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.sessions import session_machine_names
from amoeba.store.vocabulary import NoticeEvent

if TYPE_CHECKING:
    from amoeba.look_ups.models import LookUp
    from amoeba.store.said import SaidRecord
    from amoeba.store.store import Transaction
    from amoeba.store.vocabulary import Door


@dataclass(frozen=True)
class CaseName:
    """The case a call names. The machine it must be of is the call's own."""

    case_id: int
    conversation_id: str


@dataclass(frozen=True)
class Judgement:
    """What came back from the model."""

    #: Its text; ``None`` when nothing of it is kept.
    decision: str | None = None
    based_on: tuple[CaseBasis, ...] = ()
    cost_usd: float | None = None
    seconds: float | None = None
    #: What it looked up, in the order it asked.
    look_ups: tuple[LookUp, ...] = ()
    #: The guarded actions its decision orders.
    orders: tuple[CaseOrder, ...] = ()
    #: What it says of a question that it leaves to the user (324, D3).
    needs: CaseNeeds | None = None
    question: str | None = None
    recommendation: str | None = None


@dataclass(frozen=True)
class CaseEnding:
    """How a case that is the user's closes."""

    reason: CaseClosedReason
    #: The record of the user's own words.
    said: int | None = None
    #: Their words, or the text that came through ``door``.
    words: str | None = None
    door: Door | None = None
    #: Whether they pressed "Do this" on the page.
    took: bool = False


def settle_case(
    transaction: Transaction,
    name: CaseName,
    judgement: Judgement,
    now: datetime,
    *,
    keep_until: datetime | None = None,
) -> bool:
    """Record what Amoeba decided. The case does not expire before ``keep_until``.
    False, with nothing changed, unless ``name`` is an open judgement of this machine
    whose time has not passed."""
    stamp = encode_timestamp(now)
    cursor = transaction.execute(
        sql_cases.SETTLE_CASE,
        (
            stamp,
            stamp,
            judgement.decision,
            encode_basis(judgement.based_on),
            encode_look_ups(judgement.look_ups),
            encode_orders(judgement.orders),
            judgement.cost_usd,
            judgement.seconds,
            None if keep_until is None else encode_timestamp(keep_until),
            *_this_case(transaction, name),
            stamp,
        ),
    )
    return cursor.rowcount == 1


def leave_case(  # noqa: PLR0913 - the case, the judgement, and why it is the user's
    transaction: Transaction,
    name: CaseName,
    judgement: Judgement,
    reason: CaseReason,
    *,
    detail: str | None,
    now: datetime,
    closes_at: datetime,
) -> bool:
    """End a judgement with the case the user's, for ``reason``. False, with nothing
    changed, as ``settle_case``."""
    stamp = encode_timestamp(now)
    cursor = transaction.execute(
        sql_cases.LEAVE_CASE,
        (
            reason.value,
            stamp,
            stamp,
            encode_timestamp(closes_at),
            judgement.decision,
            detail,
            encode_basis(judgement.based_on),
            encode_look_ups(judgement.look_ups),
            encode_orders(judgement.orders),
            judgement.cost_usd,
            judgement.seconds,
            None if judgement.needs is None else judgement.needs.value,
            judgement.question,
            judgement.recommendation,
            *_this_case(transaction, name),
            stamp,
        ),
    )
    return cursor.rowcount == 1


def decline_case(
    transaction: Transaction,
    name: CaseName,
    message: str,
    *,
    now: datetime,
    closes_at: datetime,
) -> bool:
    """Make a settled case the user's: the agent answered the decision with
    ``message``. The decision stays. False, with nothing changed, unless ``name`` is a
    settled case of this machine."""
    cursor = transaction.execute(
        sql_cases.DECLINE_CASE,
        (
            message,
            encode_timestamp(now),
            encode_timestamp(closes_at),
            *_this_case(transaction, name),
        ),
    )
    return cursor.rowcount == 1


def close_cases(
    transaction: Transaction,
    record: SaidRecord,
    conversation_id: str,
    now: datetime,
    *,
    door: Door | None,
) -> None:
    """Close with the user's recorded words every case of the conversation that is
    theirs (D5). ``door`` is where they were written: ``None`` for words typed in the
    session, whose record names the conversation. One whose transcript already held the
    entry stays, and so does one opened after the record: a repeated recording closes
    nothing new. The caller has swept, so a case that aged is not closed by words that
    came too late."""
    transaction.execute(
        sql_cases.CLOSE_CASES,
        (
            *_closing(record, door, now),
            conversation_id,
            encode_timestamp(record.written_at),
            record.entry_uuid,
        ),
    )


def close_case(
    transaction: Transaction, case_id: int, record: SaidRecord, now: datetime
) -> None:
    """Close this one case, which is the user's, with words they had already written
    when its judgement ended."""
    transaction.execute(sql_cases.CLOSE_CASE, (*_closing(record, None, now), case_id))


def close_answered(  # noqa: PLR0913 - the case, the answer, and how it came
    transaction: Transaction,
    case_id: int,
    words: str,
    *,
    said: int | None,
    door: Door,
    took: bool,
    now: datetime,
) -> bool:
    """Close the case with an answer to it. ``said`` is the record of the user's own
    words, which only the page makes (324, D5), and ``took`` is whether they pressed
    "Do this" there. False, with nothing changed, unless the stored case is theirs:
    the caller has swept."""
    ending = CaseEnding(CaseClosedReason.ANSWERED, said, words, door, took)
    return end_case(transaction, case_id, ending, now)


def close_dismissed(
    transaction: Transaction,
    case_id: int,
    reason: str | None,
    *,
    door: Door,
    now: datetime,
) -> bool:
    """Close the case with no answer. False, with nothing changed, as
    ``close_answered``."""
    ending = CaseEnding(CaseClosedReason.DISMISSED, None, reason, door)
    return end_case(transaction, case_id, ending, now)


def end_case(
    transaction: Transaction, case_id: int, ending: CaseEnding, when: datetime
) -> bool:
    """Close the case as ``ending`` says. False, with nothing changed, unless the
    stored case is the user's."""
    door = None if ending.door is None else ending.door.value
    closing = (ending.reason.value, ending.said, ending.words, door, int(ending.took))
    cursor = transaction.execute(
        sql_cases.END_CASE, (*closing, encode_timestamp(when), case_id)
    )
    return cursor.rowcount == 1


def sweep_cases(transaction: Transaction, now: datetime, stale_seconds: float) -> None:
    """Record what fell due, then delete what is past its keep time. In this order one
    pass brings a judgement that died long ago to its end. A session that asked and is
    live, by ``stale_seconds``, is told that its question closed by age (324, D7)."""
    stamp = encode_timestamp(now)
    transaction.execute(sql_cases.LAPSE_JUDGEMENTS, (stamp,))
    _tell_of_age(transaction, now, stale_seconds)
    transaction.execute(sql_cases.AGE_CASES, (stamp,))
    transaction.execute(sql_cases.DELETE_EXPIRED_CASES, (stamp,))


def cases_due(transaction: Transaction, now: datetime) -> bool:
    """Whether ``sweep_cases`` has anything to do; reads only."""
    stamp = encode_timestamp(now)
    row = transaction.execute(
        sql_cases.SELECT_CASES_DUE, (stamp, stamp, stamp)
    ).fetchone()
    if row is None:
        raise AssertionError("the due check of the cases returned no row")
    return integer(row[0], "sweep due") == 1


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


def _closing(
    record: SaidRecord, door: Door | None, now: datetime
) -> tuple[object, ...]:
    via = None if door is None else door.value
    return (record.id, record.text, via, encode_timestamp(now))


def _this_case(transaction: Transaction, name: CaseName) -> tuple[object, ...]:
    return (name.case_id, name.conversation_id, acting_machine_name(transaction))
