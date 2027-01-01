"""What happens next with a mandate (slice 325, D5, D7, D8).

Pure: the rows, the plan, the runs and the reading of the user's words go in, and one
outcome comes out. The rows of D5's table stand here in their order.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Final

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
    WordsSay,
)
from amoeba.operations.mandate_plan import (
    MissingKind,
    PlanReport,
    PlanRun,
    Step,
    is_done,
    is_stopped,
    not_in_plan,
    steps_left,
)
from amoeba.operations.mandate_runs import (
    goes,
    holds_yet,
    not_asked_about,
    others_yet,
    stuck_runs,
)
from amoeba.operations.runs_document import COMPLETED_STATUS, PAUSED_STATUS
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import MandateStep
from amoeba.store.mandate_values import (
    TIMES_GIVEN,
    HoldReason,
    MandateState,
    StepState,
)
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind

#: The pauses that say a review did not clear. Any other kind, one this code does not
#: know too, is ``run_paused``.
_REVIEW_PAUSES: Final = frozenset(
    {CheckpointKind.LOOP_EXHAUSTED.value, CheckpointKind.NOT_CONVERGING.value}
)

#: The holds whose question names the other stuck runs beside its own.
_NAMES_OTHERS: Final = frozenset({HoldReason.REVIEW_FAILED, HoldReason.RUN_PAUSED})


def mandate_next(look: Look) -> Before | Answer:
    """The first row that fits. A :data:`Before` is stored and the question asked
    again; that ends, since each is only given for what storing it takes away."""
    mandate = look.mandate
    if mandate is None or not look.decides or look.wrote_after:
        return Rest.NOT_NOW
    before = _before(look, mandate)
    if before is not None:
        return before
    if look.case_waits:
        return Rest.CASE_WAITS
    if mandate.state is MandateState.HELD:
        return _lifted(look, mandate) or Rest.STILL_HELD
    return (
        _held_by_words(look, mandate)
        or _held_by_plan(look.plan, mandate)
        or _by_runs(look, mandate)
        or _by_claimed_step(look)
        or _by_what_is_left(look, mandate)
    )


def next_steps(plan: PlanReport, mandate: Mandate) -> tuple[Step, ...]:
    """The steps that the mandate has left in the plan."""
    terms = mandate.terms
    return steps_left(
        plan, order=terms.order, through=terms.through, last_slice=terms.last_slice
    )


def _before(look: Look, mandate: Mandate) -> Before | None:
    """What this look shows to be over, whatever else waits."""
    plan, claimed = look.plan, look.claimed
    if not plan.unread:
        if claimed is not None and is_done(plan, _step_of(claimed)):
            return StepDone()
        stands = mandate.state is MandateState.STANDING
        if stands:
            if mandate.hold_run is not None and not holds_yet(look, mandate):
                return RunWentOn()
            still = others_yet(look, mandate)
            if still != mandate.hold_also:
                return OthersWentOn(still)
    if mandate.hold_reason is HoldReason.SESSION_ENDED:
        return Lifted()  # this very call is the session's
    return None


# --- Row 4: what lifts a hold ------------------------------------------------------


def _lifted(look: Look, mandate: Mandate) -> Lifted | None:
    """By itself when what held it is over, else by the user's words. Words that tell it
    to stop take the place of a hold that would end by itself: it ends, and row 3 holds
    the mandate for them, so that it does not go on without a word of theirs."""
    if mandate.hold_reason is None:
        raise ValueError(f"mandate {mandate.mandate_id} is held for no reason")
    ends_by_itself = LIFTS_BY_ITSELF[mandate.hold_reason]
    if ends_by_itself is not None and ends_by_itself(look, mandate):
        return Lifted(forgets_others=_unanswered(look, mandate))
    if look.reading is None:
        return None
    if look.reading.says is WordsSay.GO_ON:
        return Lifted(look.reading.words)
    if look.reading.says is WordsSay.HOLD and ends_by_itself is not None:
        return Lifted()
    return None


def _unanswered(look: Look, mandate: Mandate) -> bool:
    """Whether the question of this hold named other runs, and the user said nothing to
    it. Those of answered holds before it cannot be told from them, so they are asked
    about once more."""
    answered = look.reading is not None and look.reading.says in (
        WordsSay.GO_ON,
        WordsSay.HOLD,
    )
    return (
        mandate.hold_reason in _NAMES_OTHERS
        and bool(mandate.hold_also)
        and not answered
    )


def _step_done(look: Look, mandate: Mandate) -> bool:
    """The step that the hold is about, which is the last one, is done."""
    last = look.last
    return (
        last is not None and not look.plan.unread and is_done(look.plan, _step_of(last))
    )


def _review_cleared(look: Look, mandate: Mandate) -> bool:
    """The step is done; for a run that is no step of the mandate, it is not paused any
    more."""
    if any(step.run_id == mandate.hold_run for step in look.steps):
        return _step_done(look, mandate)
    return _run_went_on(look, mandate)


def _run_went_on(look: Look, mandate: Mandate) -> bool:
    return not look.plan.unread and not holds_yet(look, mandate)


def _in_plan(look: Look, mandate: Mandate) -> bool:
    return not look.plan.unread and not _not_there(look.plan, mandate)


def _all_numbered(look: Look, mandate: Mandate) -> bool:
    return not look.plan.unread and not look.plan.unnumbered


def _all_read(look: Look, mandate: Mandate) -> bool:
    failed = look.reading is not None and look.reading.says is WordsSay.FAILED
    return not look.plan.unread and not failed


def _is_back(look: Look, mandate: Mandate) -> bool:
    return True


#: When each hold is over without a word of the user's; ``None`` when only they lift it.
LIFTS_BY_ITSELF: Final[Mapping[HoldReason, Callable[[Look, Mandate], bool] | None]] = {
    HoldReason.STOP: None,
    HoldReason.HE_WROTE: None,
    HoldReason.OPEN_DECISIONS: _step_done,
    HoldReason.REVIEW_FAILED: _review_cleared,
    HoldReason.RUN_PAUSED: _run_went_on,
    HoldReason.NOT_MOVED: _step_done,
    HoldReason.NOT_STARTED: _step_done,
    HoldReason.NOT_IN_PLAN: _in_plan,
    HoldReason.UNNUMBERED: _all_numbered,
    HoldReason.UNREADABLE: _all_read,
    HoldReason.SESSION_ENDED: _is_back,
}


# --- Rows 3 and 5: the user's words and the plan -----------------------------------


def _held_by_words(look: Look, mandate: Mandate) -> Held | None:
    reading = look.reading
    if reading is None:
        return None
    if reading.says is WordsSay.HOLD:
        step = None if look.plan.unread else _step_in_question(look, mandate)
        return Held(HoldReason.HE_WROTE, step=step, words=reading.words)
    if reading.says is WordsSay.FAILED:
        return Held(HoldReason.UNREADABLE)
    return None


def _held_by_plan(plan: PlanReport, mandate: Mandate) -> Held | None:
    if plan.unread:
        return Held(HoldReason.UNREADABLE, unread=plan.unread)
    if _not_there(plan, mandate):
        names = _numbers_not_there(plan, mandate)
        return Held(HoldReason.NOT_IN_PLAN, names=names, no_plan=plan.no_plan)
    if plan.unnumbered:
        return Held(HoldReason.UNNUMBERED, names=plan.unnumbered)
    return None


def _not_there(plan: PlanReport, mandate: Mandate) -> bool:
    return plan.no_plan is not None or bool(_numbers_not_there(plan, mandate))


def _numbers_not_there(plan: PlanReport, mandate: Mandate) -> tuple[str, ...]:
    """The slices the mandate names and the plan lacks; none when there is no plan."""
    if plan.no_plan is not None:
        return ()
    terms = mandate.terms
    numbers = not_in_plan(plan, stops=terms.stops, last_slice=terms.last_slice)
    return tuple(str(number) for number in numbers)


# --- Rows 6 and 7: the runs of the initiative --------------------------------------


def _by_runs(look: Look, mandate: Mandate) -> Rest | Held | None:
    if any(goes(run) for run in look.plan.runs):
        return Rest.RUN_GOES
    stuck = stuck_runs(look)
    claimed = look.claimed
    own = next((r for r in stuck if claimed and r.run_id == claimed.run_id), None)
    # The user lifted the last hold with the others before them.
    run = own or next(iter(not_asked_about(look, mandate)), None)
    if run is None:
        return None
    in_review = run.status == PAUSED_STATUS and run.pause in _REVIEW_PAUSES
    return Held(
        HoldReason.REVIEW_FAILED if in_review else HoldReason.RUN_PAUSED,
        step=_step_of(claimed) if own and claimed else None,
        run=run,
        also=tuple(other for other in stuck if other is not run),
    )


# --- Rows 8 to 12: the steps -------------------------------------------------------


def _by_claimed_step(look: Look) -> GiveAgain | Held | None:
    claimed = look.claimed
    if claimed is None:
        return None
    step = _step_of(claimed)
    run = _run(look.plan, claimed.run_id)
    if run is None:
        if claimed.given < TIMES_GIVEN:
            return GiveAgain(claimed)
        return Held(HoldReason.NOT_STARTED, step=step, agent_said=look.agent_said)
    found = look.plan.slice(step.slice)
    missing = () if found is None else found.missing(step.phase)
    kinds = {one.kind for one in missing}
    if MissingKind.OPEN_DECISIONS in kinds:
        reason = HoldReason.OPEN_DECISIONS
    elif MissingKind.GATE_REFUSED in kinds:
        reason = HoldReason.REVIEW_FAILED
    else:
        reason = HoldReason.NOT_MOVED
    return Held(reason, step=step, run=run, missing=missing, step_failed=True)


def _by_what_is_left(look: Look, mandate: Mandate) -> Finished | Held | Claim:
    left = next_steps(look.plan, mandate)
    if not left:
        return Finished()
    step = left[0]
    if is_stopped(step, mandate.terms.stops):
        return Held(HoldReason.STOP, step=step)
    return _claim(look, step)


def _claim(look: Look, step: Step) -> Claim:
    """An attempt goes on in the run of the one before it, which is resumed, or started
    when it never was. A completed run is not used again, nor one that the machine was
    not asked about: it names the last step's alone."""
    tries = [one for one in look.steps if _step_of(one) == step]
    if not tries or tries[-1].state is StepState.DONE:
        return Claim(step)
    run = _run(look.plan, tries[-1].run_id)
    if run is not None:
        resumes = run.status != COMPLETED_STATUS
        return Claim(step, run.run_id, resumes=True) if resumes else Claim(step)
    never_started = tries[-1] == look.last
    return Claim(step, tries[-1].run_id if never_started else None)


def _step_in_question(look: Look, mandate: Mandate) -> Step | None:
    """The claimed step, or else the one that would be next."""
    if look.claimed is not None:
        return _step_of(look.claimed)
    return next(iter(next_steps(look.plan, mandate)), None)


def _step_of(step: MandateStep) -> Step:
    return Step(step.slice, step.phase)


def _run(plan: PlanReport, run_id: str) -> PlanRun | None:
    return next((run for run in plan.runs if run.run_id == run_id), None)
