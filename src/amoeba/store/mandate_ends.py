"""How a mandate comes to stand, is held, goes on and ends (slice 325, D7).

These are the only functions that change a mandate's state. A hold and its case are one
write: ``hold`` opens the case, and ``lift`` and ``end`` close it, each in the caller's
transaction. The caller works out the times, words the question, and has swept.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

from amoeba.store import sql_cases, sql_mandates
from amoeba.store.case_ends import CaseEnding, end_case
from amoeba.store.case_values import CaseClosedReason, CaseNeeds, CaseReason
from amoeba.store.cases import MandateCase, open_mandate_case
from amoeba.store.mandate_steps import claimed_step, end_claimed_step
from amoeba.store.mandate_values import HoldReason, MandateEnd, MandateState, StepState
from amoeba.store.mandates import (
    insert_mandate,
    mandate_for,
    mandates_of_member,
    pass_stop,
)
from amoeba.store.row_values import encode_string_list, encode_timestamp, integer

if TYPE_CHECKING:
    from amoeba.store.mandate_rows import Mandate, MandateTerms, WordsRead
    from amoeba.store.store import Transaction
    from amoeba.store.vocabulary import Door

#: How the case of a hold closes when what it asked about is over.
MOVED_ON: Final = CaseEnding(CaseClosedReason.MOVED_ON)


@dataclass(frozen=True)
class Hold:
    """Why a mandate stops, and what the user is asked."""

    reason: HoldReason
    question: str
    #: ``None`` when only they can say what to do.
    recommendation: str | None
    #: What it is about; for a ``stop``, the step it is before, as ``step_name``
    #: writes it.
    detail: str | None = None
    #: The run it is about; ``None`` for a hold about none, which keeps the one of the
    #: hold before it.
    run: str | None = None
    #: The other runs that the question names beside ``run``.
    also: tuple[str, ...] = ()


def give_mandate(  # noqa: PLR0913 - the terms, their record, what was read, two times
    transaction: Transaction,
    terms: MandateTerms,
    read: WordsRead,
    *,
    first_said: int,
    steps_left: int | None,
    now: datetime,
    closes_at: datetime,
) -> int:
    """The number of a new mandate, which stands. The member's other one for the
    initiative ends as ``replaced``. ``first_said`` is the lowest of its records that
    gave none before, and ``read`` the newest of the user's words that it was given
    with."""
    other = mandate_for(transaction, terms.member_id, terms.initiative)
    if other is not None:
        end(transaction, other, MandateEnd.REPLACED, now)
    return insert_mandate(
        transaction,
        terms,
        read,
        first_said=first_said,
        steps_left=steps_left,
        now=now,
        closes_at=closes_at,
    )


def _runs_asked_about(
    mandate: Mandate, why: Hold
) -> tuple[str | None, tuple[str, ...]]:
    """The run a hold is about, and the others the user was asked about. Those of the
    holds before it stay, or they would hold the mandate a second time once it is over.
    """
    if why.run is None:
        return mandate.hold_run, mandate.hold_also
    others = dict.fromkeys((*why.also, mandate.hold_run, *mandate.hold_also))
    return why.run, tuple(one for one in others if one and one != why.run)


def hold(
    transaction: Transaction,
    mandate: Mandate,
    why: Hold,
    *,
    now: datetime,
    closes_at: datetime,
    expires_at: datetime,
) -> int:
    """Hold a mandate that stands; the number of the case that says why.

    Raises:
        ValueError: The mandate does not stand.
    """
    run, also = _runs_asked_about(mandate, why)
    cursor = transaction.execute(
        sql_mandates.HOLD_MANDATE,
        (
            why.reason.value,
            why.detail,
            run,
            encode_string_list(also),
            encode_timestamp(now),
            encode_timestamp(closes_at),
            mandate.mandate_id,
        ),
    )
    if cursor.rowcount != 1:
        raise ValueError(f"mandate {mandate.mandate_id} does not stand")
    by_hand = why.reason is HoldReason.SESSION_ENDED
    return open_mandate_case(
        transaction,
        case_about(
            mandate,
            why.question,
            why.recommendation,
            CaseNeeds.BY_HAND if by_hand else CaseNeeds.DECISION,
        ),
        CaseReason.MANDATE_HELD,
        now=now,
        closes_at=closes_at,
        expires_at=expires_at,
    )


def lift(
    transaction: Transaction,
    mandate: Mandate,
    how: CaseEnding,
    *,
    now: datetime,
    closes_at: datetime,
) -> None:
    """Let a held mandate stand again, and close the case of its hold as ``how``:
    ``MOVED_ON`` when what held it is over, else the user's words or their "Do this".

    Only theirs passes a stop, and gives up an attempt whose run was not started or
    did not go on, so that the step can be claimed again.

    Raises:
        ValueError: The mandate is not held.
    """
    if mandate.state is not MandateState.HELD:
        raise ValueError(f"mandate {mandate.mandate_id} is not held")
    _close_hold(transaction, mandate, how, now)
    if how.reason is not CaseClosedReason.MOVED_ON:
        if mandate.hold_reason is HoldReason.STOP and mandate.hold_detail is not None:
            pass_stop(transaction, mandate, mandate.hold_detail, now)
        _give_up_attempt(transaction, mandate, now)
    transaction.execute(
        sql_mandates.LIFT_MANDATE,
        (encode_timestamp(now), encode_timestamp(closes_at), mandate.mandate_id),
    )


def end(
    transaction: Transaction,
    mandate: Mandate,
    reason: MandateEnd,
    now: datetime,
    *,
    door: Door | None = None,
) -> None:
    """End a mandate. Its claimed step is ``left``, whose run goes on by itself, and the
    case of its hold closes with it. ``door`` is where it was stopped, for
    ``withdrawn`` alone.

    Raises:
        ValueError: The mandate has ended already.
    """
    if mandate.state is MandateState.ENDED:
        raise ValueError(f"mandate {mandate.mandate_id} has ended")
    aged = reason is MandateEnd.AGED
    how = CaseEnding(CaseClosedReason.AGED) if aged else MOVED_ON
    _close_hold(transaction, mandate, how, now)
    end_claimed_step(transaction, mandate.mandate_id, StepState.LEFT, now)
    transaction.execute(
        sql_mandates.END_MANDATE,
        (
            reason.value,
            None if door is None else door.value,
            encode_timestamp(now),
            mandate.mandate_id,
        ),
    )


def end_mandates_of_member(
    transaction: Transaction, member_id: str, now: datetime
) -> None:
    """End what a removed member's sessions carry."""
    for mandate in mandates_of_member(transaction, member_id):
        end(transaction, mandate, MandateEnd.MEMBER_REMOVED, now)


def hold_case_of(transaction: Transaction, mandate_id: int) -> int | None:
    """The number of the open case that says why the mandate is held."""
    row = transaction.execute(sql_cases.SELECT_HOLD_CASE, (mandate_id,)).fetchone()
    return None if row is None else integer(row[0], "cases.case_id")


def case_about(
    mandate: Mandate, question: str, recommendation: str | None, needs: CaseNeeds
) -> MandateCase:
    """A case about the mandate, in its own session."""
    terms = mandate.terms
    return MandateCase(
        mandate_id=mandate.mandate_id,
        member_id=terms.member_id,
        machine=terms.machine,
        directory=terms.directory,
        conversation_id=terms.conversation_id,
        needs=needs,
        question=question,
        recommendation=recommendation,
    )


def _close_hold(
    transaction: Transaction, mandate: Mandate, how: CaseEnding, when: datetime
) -> None:
    case_id = hold_case_of(transaction, mandate.mandate_id)
    if case_id is not None:
        end_case(transaction, case_id, how, when)


def _give_up_attempt(transaction: Transaction, mandate: Mandate, now: datetime) -> None:
    """End the claimed step as ``failed`` when the hold was about its run."""
    step = claimed_step(transaction, mandate.mandate_id)
    if step is None:
        return
    never_started = mandate.hold_reason is HoldReason.NOT_STARTED
    if never_started or mandate.hold_run == step.run_id:
        end_claimed_step(transaction, mandate.mandate_id, StepState.FAILED, now)
