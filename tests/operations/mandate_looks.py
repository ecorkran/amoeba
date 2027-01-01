"""Looks at a mandate, for the tests of what happens next with it."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from datetime import timedelta

from store.case_support import CLOSE_AT, OPENED_AT
from store.mandate_support import TERMS

from amoeba.operations.mandate_outcomes import Look, Reading, WordsSay
from amoeba.operations.mandate_plan import PlanReport, PlanRun
from amoeba.store.mandate_rows import Mandate, MandateTerms, WordsRead
from amoeba.store.mandate_steps import MandateStep
from amoeba.store.mandate_values import (
    HoldReason,
    MandateState,
    StepPhase,
    StepState,
)
from operations.plan_reports import plan_of, untouched

#: Nothing of its two slices is written.
PLAN = plan_of(untouched(100), untouched(101))
GO_ON = Reading(says=WordsSay.GO_ON, words="go on")
HOLD = Reading(says=WordsSay.HOLD, words="wait")
NEITHER = Reading(says=WordsSay.NEITHER, words="thanks")
FAILED = Reading(says=WordsSay.FAILED)
#: ``TERMS`` with nowhere to stop.
FREE = replace(TERMS, stops=())


def standing(
    terms: MandateTerms = FREE,
    *,
    hold_run: str | None = None,
    hold_also: tuple[str, ...] = (),
) -> Mandate:
    return Mandate(
        mandate_id=3,
        terms=terms,
        given_at=OPENED_AT,
        state=MandateState.STANDING,
        hold_reason=None,
        hold_detail=None,
        hold_run=hold_run,
        hold_also=hold_also,
        end_reason=None,
        ended_via=None,
        state_changed_at=OPENED_AT,
        closes_at=CLOSE_AT,
        read=WordsRead(entry="entry-1", page_said=None),
        lost_at=None,
        steps_left=6,
    )


def held_for(
    reason: HoldReason, terms: MandateTerms = FREE, *, run: str | None = None
) -> Mandate:
    mandate = standing(terms, hold_run=run)
    return replace(mandate, state=MandateState.HELD, hold_reason=reason)


def step(  # noqa: PLR0913 - the parts of a step that a row looks at
    phase: StepPhase = StepPhase.DESIGN,
    state: StepState = StepState.CLAIMED,
    *,
    slice_number: int = 100,
    run_id: str = "own",
    given: int = 1,
    number: int = 1,
) -> MandateStep:
    return MandateStep(
        step_id=number,
        mandate_id=3,
        slice=slice_number,
        phase=phase,
        attempt=1,
        run_id=run_id,
        state=state,
        given=given,
        claimed_at=OPENED_AT + timedelta(minutes=number),
        ended_at=None if state is StepState.CLAIMED else OPENED_AT,
        number=number,
    )


def run(
    run_id: str = "own",
    status: str = "running",
    *,
    liveness: str | None = None,
    pause: str | None = None,
    slice_number: int = 100,
) -> PlanRun:
    if status == "running" and liveness is None:
        liveness = "live"
    return PlanRun(
        run_id=run_id,
        slice=slice_number,
        plan=None,
        status=status,
        liveness=liveness,
        pause=pause,
    )


def paused(run_id: str = "own", pause: str = "awaits_human") -> PlanRun:
    return run(run_id, "paused", pause=pause)


def with_runs(plan: PlanReport, *runs: PlanRun) -> PlanReport:
    return plan.model_copy(update={"runs": runs})


def look(  # noqa: PLR0913 - everything that decides, each with what is usual
    mandate: Mandate | None,
    *steps: MandateStep,
    plan: PlanReport = PLAN,
    runs: Iterable[PlanRun] = (),
    reading: Reading | None = None,
    decides: bool = True,
    wrote_after: bool = False,
    case_waits: bool = False,
) -> Look:
    return Look(
        mandate=mandate,
        steps=steps,
        plan=with_runs(plan, *runs) if runs else plan,
        reading=reading,
        decides=decides,
        wrote_after=wrote_after,
        case_waits=case_waits,
    )
