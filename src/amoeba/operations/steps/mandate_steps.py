"""The steps with which a session carries on (slice 325, D5): ``mandate_look`` reads its
mandate at the end of its turn, and ``mandate_next`` says what happens next.

``operations.mandate_next`` decides, from the hub's own rows and what the machine read.
What it says is put into the store here, in the one transaction of the step, so two
ends of a turn never claim one step.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from amoeba.operations.mandate_next import mandate_next as what_is_next
from amoeba.operations.mandate_next import next_steps
from amoeba.operations.mandate_outcomes import (
    Answer,
    Before,
    Claim,
    Finished,
    GiveAgain,
    Held,
    Lifted,
    Look,
    OthersWentOn,
    Rest,
    RunWentOn,
    StepDone,
    counts_as_read,
)
from amoeba.operations.mandate_questions import hold_of
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.steps.mandates import reading_limits
from amoeba.operations.steps.models_mandates import (
    CarriedMandate,
    MandateLookReply,
    MandateLookRequest,
    MandateNextReply,
    MandateNextRequest,
    NextOutcome,
    StepToDo,
    WordsSeen,
)
from amoeba.operations.steps.page_words import shown_page_words
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_ends import CaseEnding
from amoeba.store.case_sessions import session_in
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import CaseClosedReason
from amoeba.store.mandate_ends import MOVED_ON, end, hold, lift
from amoeba.store.mandate_rows import Mandate, WordsRead
from amoeba.store.mandate_steps import (
    MandateStep,
    claim_step,
    end_claimed_step,
    give_again,
    steps_of,
)
from amoeba.store.mandate_values import MandateEnd, MandateState, StepState
from amoeba.store.mandate_waits import cases_waited_for
from amoeba.store.mandates import (
    carried_by,
    forget_hold_run,
    get_mandate,
    set_closes_at,
    set_hold_also,
    set_lost_at,
    set_read,
    set_steps_left,
)
from amoeba.store.said import page_words_of

if TYPE_CHECKING:
    from amoeba.operations.steps.context import StepContext


def mandate_look(context: StepContext, request: MandateLookRequest) -> MandateLookReply:
    """The step ``mandate_look``. It writes nothing: every session makes this call."""
    return MandateLookReply(carried=carried_mandate(context, request.conversation))


def carried_mandate(context: StepContext, conversation: str) -> CarriedMandate | None:
    """The mandate that the conversation carries, for its look; ``None`` with decisions
    stopped too, since no step is given then."""
    config, transaction = context.require_config(), context.transaction
    mandate = carried_by(transaction, conversation)
    if mandate is None or not config.stand_in_decides:
        return None
    words, more = shown_page_words(context, conversation)
    seen = mandate.read.page_said or 0
    new = tuple(each for each in words if each.record.id > seen)
    return CarriedMandate(
        mandate=mandate_view(
            transaction, mandate, context.now, config.session_stale_seconds
        ),
        read=WordsSeen(entry=mandate.read.entry, page_said=mandate.read.page_said),
        page_words=new,
        page_words_left_out=more and len(new) == len(words),
        limits=reading_limits(config),
    )


def mandate_next(context: StepContext, request: MandateNextRequest) -> MandateNextReply:
    """The step ``mandate_next``: one row of D5's table, on the rows as they are now."""
    transaction, now = context.transaction, context.now
    carried = carried_by(transaction, request.conversation)
    if carried is not None:
        # This call is the session's, so the sweep does not find it gone.
        set_lost_at(transaction, carried.mandate_id, None)
    sweep_cases(transaction, now, sweep_times(context.require_config()))
    while True:
        look = _look(context, request)
        found = what_is_next(look)
        if look.mandate is None:
            return MandateNextReply(outcome=NextOutcome.NOTHING, rest=Rest.NOT_NOW)
        if not isinstance(found, StepDone | RunWentOn | OthersWentOn | Lifted):
            return _Answering(context, look, look.mandate).answer(found, request)
        _store_before(context, look.mandate, found)


def _look(context: StepContext, request: MandateNextRequest) -> Look:
    transaction, now = context.transaction, context.now
    mandate = carried_by(transaction, request.conversation)
    if mandate is not None and (mandate.mandate_id, mandate.terms.initiative) != (
        request.mandate,
        request.plan.initiative,
    ):
        mandate = None
    return Look(
        mandate=mandate,
        steps=() if mandate is None else steps_of(transaction, mandate.mandate_id),
        plan=request.plan,
        reading=request.reading,
        decides=context.require_config().stand_in_decides,
        wrote_after=request.wrote_after or _wrote_on_page_since(context, request),
        case_waits=mandate is not None
        and bool(cases_waited_for(transaction, mandate, now)),
        agent_said=request.agent_said,
    )


def _wrote_on_page_since(context: StepContext, request: MandateNextRequest) -> bool:
    """Whether the user wrote on the page to the conversation after what was read."""
    transaction = context.transaction
    newest, _ = page_words_of(
        transaction,
        request.conversation,
        session_in(transaction, request.conversation),
        context.now,
        1,
    )
    seen = request.read.page_said or 0
    return any(words.record.id > seen for words in newest)


def _open_until(context: StepContext) -> datetime:
    """When a mandate that something was just done with ends by age."""
    return context.now + timedelta(days=context.require_config().case_open_days)


def _store_before(context: StepContext, mandate: Mandate, found: Before) -> None:
    transaction, number, now = context.transaction, mandate.mandate_id, context.now
    match found:
        case StepDone():
            end_claimed_step(transaction, number, StepState.DONE, now)
            if mandate.state is MandateState.STANDING:
                set_closes_at(transaction, number, _open_until(context))
        case RunWentOn():
            forget_hold_run(transaction, number)
        case OthersWentOn(still):
            set_hold_also(transaction, number, still)
        case Lifted(words, forgets_others):
            how = (
                MOVED_ON
                if words is None
                else CaseEnding(CaseClosedReason.HE_WROTE, words=words)
            )
            closes_at = _open_until(context)
            lift(transaction, mandate, how, now=now, closes_at=closes_at)
            if forgets_others:
                set_hold_also(transaction, number, ())


class _Answering:
    """What the answer changes in the store, and what the hook is told of it."""

    def __init__(self, context: StepContext, look: Look, mandate: Mandate) -> None:
        self._context = context
        self._look = look
        self._mandate = mandate

    def answer(self, found: Answer, request: MandateNextRequest) -> MandateNextReply:
        transaction, number = self._context.transaction, self._mandate.mandate_id
        if counts_as_read(self._look, found):
            seen = WordsRead(entry=request.read.entry, page_said=request.read.page_said)
            set_read(transaction, number, seen)
        plan = self._look.plan
        if found is not Rest.NOT_NOW and not plan.unread and plan.no_plan is None:
            left = len(next_steps(plan, self._mandate))
            set_steps_left(transaction, number, left)
        match found:
            case Rest():
                self._rest(found)
                return self._reply(NextOutcome.NOTHING, rest=found)
            case Held():
                self._hold(found)
                return self._reply(NextOutcome.HELD)
            case Finished():
                end(transaction, self._mandate, MandateEnd.FINISHED, self._context.now)
                return self._reply(NextOutcome.FINISHED)
            case GiveAgain(step):
                give_again(transaction, step.step_id)
                return self._step(step, resumes=False)
            case Claim():
                return self._step(self._claim(found), resumes=found.resumes)

    def _rest(self, rest: Rest) -> None:
        """A mandate that waits for a run that goes is not idle, and one that waits for
        a case ends with that case."""
        context, mandate = self._context, self._mandate
        if mandate.state is not MandateState.STANDING:
            return
        if rest is Rest.RUN_GOES:
            closes_at = _open_until(context)
        elif rest is Rest.CASE_WAITS:
            cases = cases_waited_for(context.transaction, mandate, context.now)
            closes_at = max(case.closes_at for case in cases)
        else:
            return
        set_closes_at(context.transaction, mandate.mandate_id, closes_at)

    def _hold(self, held: Held) -> None:
        context, mandate = self._context, self._mandate
        if held.step_failed:
            end_claimed_step(
                context.transaction, mandate.mandate_id, StepState.FAILED, context.now
            )
        keep_days = context.require_config().case_keep_days
        hold(
            context.transaction,
            mandate,
            hold_of(held, mandate.terms.initiative),
            now=context.now,
            closes_at=_open_until(context),
            expires_at=context.now + timedelta(days=keep_days),
        )

    def _claim(self, claim: Claim) -> MandateStep:
        transaction, mandate = self._context.transaction, self._mandate
        step = claim_step(
            transaction,
            mandate.mandate_id,
            claim.step.slice,
            claim.step.phase,
            self._context.now,
            run_id=claim.run_id,
        )
        if step is None:
            raise AssertionError("a step was claimed in the same transaction")
        if claim.run_id is not None and claim.run_id == mandate.hold_run:
            # It is this step's own again, so it can hold the mandate again.
            forget_hold_run(transaction, mandate.mandate_id)
        set_closes_at(transaction, mandate.mandate_id, _open_until(self._context))
        return step

    def _step(self, step: MandateStep, *, resumes: bool) -> MandateNextReply:
        to_do = StepToDo(
            slice=step.slice,
            phase=step.phase,
            number=step.number,
            run_id=step.run_id,
            resumes=resumes,
        )
        return self._reply(NextOutcome.STEP, step=to_do)

    def _reply(
        self,
        outcome: NextOutcome,
        *,
        rest: Rest | None = None,
        step: StepToDo | None = None,
    ) -> MandateNextReply:
        context = self._context
        now_is = get_mandate(context.transaction, self._mandate.mandate_id)
        if now_is is None:
            raise AssertionError("the mandate just read is not there")
        stale_seconds = context.require_config().session_stale_seconds
        view = mandate_view(context.transaction, now_is, context.now, stale_seconds)
        return MandateNextReply(outcome=outcome, rest=rest, mandate=view, step=step)
