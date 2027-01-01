"""The cases that wait on the user, as ``needs_you`` lists them (slice 324, D1, D2).

A case is read with the few columns an entry shows, and ``status_at`` says what it is
at the read's time, whether or not a sweep has recorded that.
"""

from __future__ import annotations

import json
from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.look_ups.models import LookUpName
from amoeba.store import sql_case_list
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import status_at, status_from
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_integer,
    optional_text,
    optional_timestamp,
    optional_vocabulary,
    text,
    vocabulary,
)
from amoeba.store.vocabulary import Door

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


@dataclass(frozen=True)
class WaitingCase:
    """A case that is the user's now: what a list says of it."""

    case_id: int
    #: ``None`` for a directory in no member's checkout.
    member_id: str | None
    #: The machine's name when it opened; not a reference.
    machine: str
    conversation_id: str
    #: The agent's line that handed something over.
    asked: str
    reason: CaseReason
    #: Since when it is the user's.
    since: datetime
    #: What failed, or the agent's message when it declined.
    detail: str | None
    #: The judge's text: what it decided, or why it left the case to the user.
    decision: str | None
    needs: CaseNeeds | None
    question: str | None
    recommendation: str | None
    #: The mandate that the case is about.
    mandate_id: int | None
    opened_at: datetime


@dataclass(frozen=True)
class LookedAt:
    """A look-up of a case, less its answer."""

    name: LookUpName
    known: bool
    #: One line that code wrote; empty when there is none.
    fact: str


@dataclass(frozen=True)
class EndedCase:
    """How a case of a session's conversation ended."""

    reason: CaseClosedReason
    needs: CaseNeeds | None
    #: The door it was closed through; ``None`` for one that aged or that words typed in
    #: the conversation closed.
    via: Door | None
    #: Whether the session has a message or a notice of it.
    told: bool


def waiting_cases(transaction: Transaction, now: datetime) -> tuple[WaitingCase, ...]:
    """Every case that is the user's at ``now``, those that ask nothing too, in no
    order."""
    moment = encode_timestamp(now)
    rows = transaction.execute(
        sql_case_list.SELECT_WAITING_CASES, (moment, moment)
    ).fetchall()
    found = (_waiting(row, now) for row in rows)
    return tuple(case for case in found if case is not None)


def looked_at(
    transaction: Transaction, case_ids: Collection[int]
) -> dict[int, tuple[LookedAt, ...]]:
    """What was looked up for each of the cases, in the order asked; one for which
    nothing was is left out."""
    rows = transaction.execute(
        sql_case_list.SELECT_LOOKED_AT, (json.dumps(sorted(case_ids)),)
    ).fetchall()
    found: dict[int, list[LookedAt]] = {}
    for case_id, name, known, fact in rows:
        found.setdefault(integer(case_id, "cases.case_id"), []).append(
            LookedAt(
                name=vocabulary(name, LookUpName, "cases.look_ups name"),
                known=integer(known, "cases.look_ups known") == 1,
                fact=text(fact, "cases.look_ups fact"),
            )
        )
    return {case_id: tuple(each) for case_id, each in found.items()}


def with_order_not_allowed(
    transaction: Transaction, case_ids: Collection[int], action: str
) -> frozenset[int]:
    """Those of the cases whose decision orders ``action`` with nothing that allows
    it."""
    rows = transaction.execute(
        sql_case_list.SELECT_ORDERS_NOT_ALLOWED, (json.dumps(sorted(case_ids)), action)
    ).fetchall()
    return frozenset(integer(row[0], "cases.case_id") for row in rows)


def ended_while_waiting(
    transaction: Transaction, session_id: str, conversation_id: str, now: datetime
) -> tuple[EndedCase, ...]:
    """The conversation's cases that ended after its session last reported any state but
    ``waiting``, in no order."""
    row = transaction.execute(
        sql_case_list.SELECT_LAST_WORKED, (session_id,)
    ).fetchone()
    worked_at = (
        None if row is None else decode_timestamp(row[0], "session_reports.reported_at")
    )
    moment = encode_timestamp(now)
    rows = transaction.execute(
        sql_case_list.SELECT_PERHAPS_CLOSED,
        (session_id, moment, session_id, conversation_id, moment),
    ).fetchall()
    found = (_ended(row, worked_at, now) for row in rows)
    return tuple(case for case in found if case is not None)


def _waiting(row: tuple[object, ...], now: datetime) -> WaitingCase | None:
    """The case of the row, unless it has aged at ``now``."""
    stored = status_from(
        state=row[5], reason=row[6], closed_reason=None, changed_at=row[7]
    )
    status = status_at(
        stored,
        optional_timestamp(row[8], "cases.judge_by"),
        decode_timestamp(row[9], "cases.closes_at"),
        now,
    )
    if status.state is not CaseState.FOR_PM or status.reason is None:
        return None
    return WaitingCase(
        case_id=integer(row[0], "cases.case_id"),
        member_id=optional_text(row[1], "cases.member_id"),
        machine=text(row[2], "cases.machine"),
        conversation_id=text(row[3], "cases.conversation_id"),
        asked=text(row[4], "cases.asked"),
        reason=status.reason,
        since=status.changed_at,
        detail=optional_text(row[10], "cases.detail"),
        decision=optional_text(row[11], "cases.decision"),
        needs=optional_vocabulary(row[12], CaseNeeds, "cases.needs"),
        question=optional_text(row[13], "cases.question"),
        recommendation=optional_text(row[14], "cases.recommendation"),
        mandate_id=optional_integer(row[15], "cases.mandate_id"),
        opened_at=decode_timestamp(row[16], "cases.opened_at"),
    )


def _ended(
    row: tuple[object, ...], worked_at: datetime | None, now: datetime
) -> EndedCase | None:
    """The case of the row, unless it had ended before the session last worked."""
    stored = status_from(
        state=row[0], reason=row[1], closed_reason=row[2], changed_at=row[3]
    )
    status = status_at(
        stored,
        optional_timestamp(row[4], "cases.judge_by"),
        decode_timestamp(row[5], "cases.closes_at"),
        now,
    )
    if status.closed_reason is None:
        return None
    if worked_at is not None and status.changed_at <= worked_at:
        return None
    return EndedCase(
        reason=status.closed_reason,
        needs=optional_vocabulary(row[6], CaseNeeds, "cases.needs"),
        via=optional_vocabulary(row[7], Door, "cases.closed_via"),
        told=integer(row[8], "whether the session was told") == 1,
    )
