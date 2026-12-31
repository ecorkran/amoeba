"""A mandate as it is shown, from the hub's rows (slice 325, API Contracts)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.operations.mandate_models import (
    MandateHoldView,
    MandateStepView,
    MandateView,
)
from amoeba.operations.mandate_parts import parts_of
from amoeba.operations.member_name import MemberName
from amoeba.store.case_sessions import live_session_of
from amoeba.store.cases import get_case
from amoeba.store.mandate_ends import hold_case_of
from amoeba.store.mandate_steps import last_step
from amoeba.store.mandate_values import MandateEnd, MandateState, StepState
from amoeba.store.programs import get_member_any

if TYPE_CHECKING:
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.mandate_steps import MandateStep
    from amoeba.store.store import Transaction


def mandate_view(
    transaction: Transaction, mandate: Mandate, now: datetime, stale_seconds: float
) -> MandateView:
    """``mandate`` with its last step, the case of its hold and whether its session
    lives, which is worked out here: the sweep that would say so runs only with calls to
    the hub (D9)."""
    due = mandate.state is not MandateState.ENDED and mandate.closes_at <= now
    if due:
        # As the sweep will write it, which comes only with a call that writes.
        mandate = replace(
            mandate,
            state=MandateState.ENDED,
            hold_reason=None,
            end_reason=MandateEnd.AGED,
            state_changed_at=mandate.closes_at,
        )
    terms = mandate.terms
    member = get_member_any(transaction, terms.member_id)
    if member is None:
        raise AssertionError(f"the member of mandate {mandate.mandate_id} is not there")
    step = last_step(transaction, mandate.mandate_id)
    if due and step is not None and step.state is StepState.CLAIMED:
        step = replace(step, state=StepState.LEFT, ended_at=mandate.closes_at)
    ended = mandate.state is MandateState.ENDED
    live = (
        None
        if ended
        else live_session_of(transaction, terms.conversation_id, now, stale_seconds)
    )
    return MandateView(
        mandate=mandate.mandate_id,
        member=MemberName(id=member.project_id, name=member.name),
        machine=terms.machine,
        directory=terms.directory,
        conversation=terms.conversation_id,
        parts=parts_of(terms),
        said=terms.said_ids,
        words=terms.words,
        given_via=terms.given_via,
        given_at=mandate.given_at,
        state=mandate.state,
        hold=_hold(transaction, mandate, now),
        end_reason=mandate.end_reason,
        ended_via=mandate.ended_via,
        state_changed_at=mandate.state_changed_at,
        closes_at=mandate.closes_at,
        steps_left=mandate.steps_left,
        step=None if step is None else step_view(step),
        session_lives=None if ended else live is not None,
    )


def _hold(
    transaction: Transaction, mandate: Mandate, now: datetime
) -> MandateHoldView | None:
    if mandate.hold_reason is None:
        return None
    number = hold_case_of(transaction, mandate.mandate_id)
    case = None if number is None else get_case(transaction, number, now)
    if case is None or case.question is None:
        # The hold and its case are one write.
        raise AssertionError(f"the hold of mandate {mandate.mandate_id} has no case")
    return MandateHoldView(
        reason=mandate.hold_reason,
        detail=mandate.hold_detail,
        run=mandate.hold_run,
        case=case.case_id,
        question=case.question,
    )


def step_view(step: MandateStep) -> MandateStepView:
    return MandateStepView(
        slice=step.slice,
        phase=step.phase,
        number=step.number,
        attempt=step.attempt,
        run_id=step.run_id,
        state=step.state,
        claimed_at=step.claimed_at,
        ended_at=step.ended_at,
    )
