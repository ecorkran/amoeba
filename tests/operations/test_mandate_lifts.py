"""What lifts a hold, by itself or by the user's words, and what those words do to a
mandate that stands (slice 325, D7 and D8)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from amoeba.operations.mandate_next import LIFTS_BY_ITSELF, mandate_next
from amoeba.operations.mandate_outcomes import (
    Before,
    Claim,
    Held,
    Lifted,
    Look,
    Reading,
    Rest,
    RunWentOn,
    counts_as_read,
)
from amoeba.operations.mandate_plan import (
    NoPlan,
    PlanReport,
    PlanRun,
    Step,
    Unread,
    UnreadPart,
)
from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_steps import MandateStep
from amoeba.store.mandate_values import (
    HoldReason,
    MandateState,
    StepPhase,
    StepState,
)
from operations.mandate_looks import (
    FAILED,
    FREE,
    GO_ON,
    HOLD,
    NEITHER,
    PLAN,
    held_for,
    look,
    paused,
    run,
    standing,
    step,
)
from operations.plan_reports import designed, plan_of, untouched

UNREAD = PLAN.model_copy(
    update={"unread": (Unread(part=UnreadPart.PLAN, detail="cf: exit 1"),)}
)
DONE = plan_of(designed(100), untouched(101))
GIVEN_UP = step(state=StepState.FAILED)
STOP_AT_340 = replace(FREE, stops=(MandateStop(340, StepPhase.DESIGN),))

#: For each reason a look at which it still holds, and one at which it is over.
OVER: dict[HoldReason, tuple[Look, Look]] = {
    HoldReason.OPEN_DECISIONS: (
        look(held_for(HoldReason.OPEN_DECISIONS), GIVEN_UP),
        look(held_for(HoldReason.OPEN_DECISIONS), GIVEN_UP, plan=DONE),
    ),
    HoldReason.REVIEW_FAILED: (
        look(held_for(HoldReason.REVIEW_FAILED, run="own"), step(), runs=[run()]),
        look(held_for(HoldReason.REVIEW_FAILED, run="own"), GIVEN_UP, plan=DONE),
    ),
    HoldReason.RUN_PAUSED: (
        look(held_for(HoldReason.RUN_PAUSED, run="own"), step(), runs=[paused()]),
        look(held_for(HoldReason.RUN_PAUSED, run="own"), step(), runs=[run()]),
    ),
    HoldReason.NOT_MOVED: (
        look(held_for(HoldReason.NOT_MOVED), GIVEN_UP),
        look(held_for(HoldReason.NOT_MOVED), GIVEN_UP, plan=DONE),
    ),
    HoldReason.NOT_STARTED: (
        look(held_for(HoldReason.NOT_STARTED), step(given=2)),
        look(
            held_for(HoldReason.NOT_STARTED, run="passed over"),
            step(state=StepState.DONE),
            plan=DONE,
        ),
    ),
    HoldReason.NOT_IN_PLAN: (
        look(held_for(HoldReason.NOT_IN_PLAN, STOP_AT_340)),
        look(
            held_for(HoldReason.NOT_IN_PLAN, STOP_AT_340),
            plan=plan_of(untouched(340)),
        ),
    ),
    HoldReason.UNNUMBERED: (
        look(
            held_for(HoldReason.UNNUMBERED),
            plan=PLAN.model_copy(update={"unnumbered": ("Tidy up",)}),
        ),
        look(held_for(HoldReason.UNNUMBERED)),
    ),
    HoldReason.UNREADABLE: (
        look(held_for(HoldReason.UNREADABLE), plan=UNREAD),
        look(held_for(HoldReason.UNREADABLE)),
    ),
}
ONLY_HE = [reason for reason, ends in LIFTS_BY_ITSELF.items() if ends is None]


def _stored(asked: Look, before: Before) -> Look:
    """The look after the lift, as ``mandate_ends.lift`` leaves the rows."""
    assert isinstance(before, Lifted)
    mandate = asked.mandate
    assert mandate is not None
    steps = asked.steps
    if before.words is not None and asked.claimed is not None:
        given_up = replace(asked.claimed, state=StepState.FAILED)
        steps = (*steps[:-1], given_up)
    stands = replace(mandate, state=MandateState.STANDING, hold_reason=None)
    return replace(asked, mandate=stands, steps=steps)


def _after_lift(asked: Look) -> object:
    before = mandate_next(asked)
    assert isinstance(before, Lifted)
    asked = _stored(asked, before)
    answer = mandate_next(asked)
    if not isinstance(answer, RunWentOn):
        return answer
    assert asked.mandate is not None
    forgotten = replace(asked.mandate, hold_run=None)
    return mandate_next(replace(asked, mandate=forgotten))


def test_each_reason_has_a_rule_for_lifting() -> None:
    assert set(LIFTS_BY_ITSELF) == set(HoldReason)
    assert set(ONLY_HE) == {HoldReason.STOP, HoldReason.HE_WROTE}
    assert {*OVER, *ONLY_HE, HoldReason.SESSION_ENDED} == set(HoldReason)


@pytest.mark.parametrize("reason", OVER)
def test_a_hold_is_over_by_itself_when_what_held_it_is(reason: HoldReason) -> None:
    still, over = OVER[reason]

    assert mandate_next(still) is Rest.STILL_HELD
    assert mandate_next(over) == Lifted()


@pytest.mark.parametrize(
    "reason", [one for one in OVER if one is not HoldReason.UNREADABLE]
)
def test_what_could_not_be_read_lifts_nothing(reason: HoldReason) -> None:
    _, over = OVER[reason]
    unread = over.plan.model_copy(update={"unread": UNREAD.unread})

    assert mandate_next(replace(over, plan=unread)) is Rest.STILL_HELD


@pytest.mark.parametrize("plan", [PLAN, DONE, UNREAD])
@pytest.mark.parametrize("reason", ONLY_HE)
def test_only_his_words_lift_a_stop_and_what_he_wrote(
    reason: HoldReason, plan: PlanReport
) -> None:
    asked = look(held_for(reason), GIVEN_UP, plan=plan)

    assert mandate_next(asked) is Rest.STILL_HELD
    assert mandate_next(replace(asked, reading=GO_ON)) == Lifted("go on")


def test_a_plan_that_is_there_again_lifts() -> None:
    held = held_for(HoldReason.NOT_IN_PLAN)
    gone = PlanReport(initiative=100, no_plan=NoPlan.NO_SLICE_PLAN)

    assert mandate_next(look(held, plan=gone)) is Rest.STILL_HELD
    assert mandate_next(look(held)) == Lifted()


@pytest.mark.parametrize("case_waits", [False, True])
def test_a_session_that_is_back_lifts_its_hold_though_a_case_waits(
    case_waits: bool,
) -> None:
    asked = look(held_for(HoldReason.SESSION_ENDED), plan=UNREAD, case_waits=case_waits)

    assert mandate_next(asked) == Lifted()


def test_a_usage_limit_that_is_over_lifts_itself() -> None:
    held = held_for(HoldReason.RUN_PAUSED, run="own")
    limited = look(held, step(), runs=[paused(pause="usage_limit")])
    resumed = look(held, step(), runs=[run()])

    assert mandate_next(limited) is Rest.STILL_HELD
    assert _after_lift(resumed) is Rest.RUN_GOES


@pytest.mark.parametrize("pause", ["loop_exhausted", "awaits_human"])
@pytest.mark.parametrize("runs", [[run("other")], [run("other", "completed")], []])
def test_the_run_of_another_holds_no_longer_once_it_is_not_paused(
    pause: str, runs: list[PlanRun]
) -> None:
    review = pause == "loop_exhausted"
    reason = HoldReason.REVIEW_FAILED if review else HoldReason.RUN_PAUSED
    held = held_for(reason, run="other")

    assert mandate_next(look(held, runs=[paused("other", pause)])) is Rest.STILL_HELD
    assert mandate_next(look(held, runs=runs)) == Lifted()


# --- D8: what he wrote ---------------------------------------------------------------


@pytest.mark.parametrize("reading", [None, GO_ON, NEITHER])
def test_a_mandate_that_stands_goes_on(reading: Reading | None) -> None:
    asked = look(standing(), reading=reading)

    assert mandate_next(asked) == Claim(Step(100, StepPhase.DESIGN))


@pytest.mark.parametrize("steps", [(), (step(),)])
def test_a_mandate_that_stands_is_held_when_he_says_wait(
    steps: tuple[MandateStep, ...],
) -> None:
    """Also while the claimed step's run goes."""
    asked = look(standing(), *steps, runs=[run()], reading=HOLD)

    answer = mandate_next(asked)

    assert isinstance(answer, Held)
    assert answer == Held(
        HoldReason.HE_WROTE, step=Step(100, StepPhase.DESIGN), words="wait"
    )
    assert counts_as_read(asked, answer)


def test_wait_holds_it_though_the_claimed_step_is_done() -> None:
    done = step(state=StepState.DONE)

    answer = mandate_next(look(standing(), done, plan=DONE, reading=HOLD))

    assert isinstance(answer, Held)
    assert answer.reason is HoldReason.HE_WROTE
    assert answer.step == Step(100, StepPhase.TASKS)


@pytest.mark.parametrize("reason", [*OVER, *ONLY_HE])
def test_go_on_lifts_a_hold(reason: HoldReason) -> None:
    held = held_for(HoldReason.STOP) if reason in ONLY_HE else OVER[reason][0].mandate
    asked = look(held, plan=UNREAD, reading=GO_ON)

    assert mandate_next(asked) == Lifted("go on")


@pytest.mark.parametrize("reading", [None, NEITHER, FAILED])
@pytest.mark.parametrize("reason", OVER)
def test_a_remark_or_what_cannot_be_read_leaves_it_held(
    reason: HoldReason, reading: Reading | None
) -> None:
    still = replace(OVER[reason][0], reading=reading)

    assert mandate_next(still) is Rest.STILL_HELD
    assert counts_as_read(still, Rest.STILL_HELD) is (reading is not FAILED)


@pytest.mark.parametrize("reason", ONLY_HE)
def test_wait_leaves_a_hold_that_only_he_lifts(reason: HoldReason) -> None:
    asked = look(held_for(reason), reading=HOLD)

    assert mandate_next(asked) is Rest.STILL_HELD
    assert counts_as_read(asked, Rest.STILL_HELD)


@pytest.mark.parametrize("over", [False, True])
@pytest.mark.parametrize("reason", OVER)
def test_wait_takes_the_place_of_a_hold_that_ends_by_itself(
    reason: HoldReason, over: bool
) -> None:
    """Or the mandate would go on without a word of his once that is over."""
    asked = replace(OVER[reason][over], reading=HOLD)

    answer = _after_lift(asked)

    assert isinstance(answer, Held)
    assert answer.reason is HoldReason.HE_WROTE


def test_a_stop_whose_reading_fails_is_read_at_the_next_look() -> None:
    failed = look(standing(), reading=FAILED)
    held = mandate_next(failed)
    assert held == Held(HoldReason.UNREADABLE)
    assert isinstance(held, Held)
    assert not counts_as_read(failed, held)

    again = look(held_for(HoldReason.UNREADABLE), reading=FAILED)
    assert mandate_next(again) is Rest.STILL_HELD

    read = _after_lift(look(held_for(HoldReason.UNREADABLE), reading=HOLD))
    assert isinstance(read, Held)
    assert read.reason is HoldReason.HE_WROTE

    go_on = _after_lift(look(held_for(HoldReason.UNREADABLE), reading=GO_ON))
    assert go_on == Claim(Step(100, StepPhase.DESIGN))


def test_go_on_resumes_a_paused_run_of_its_own() -> None:
    asked = look(
        held_for(HoldReason.RUN_PAUSED, run="own"),
        step(),
        runs=[paused()],
        reading=GO_ON,
    )

    assert _after_lift(asked) == Claim(Step(100, StepPhase.DESIGN), "own", resumes=True)


def test_wait_and_then_go_on_does_not_ask_about_the_same_pause_again() -> None:
    mandate = held_for(HoldReason.HE_WROTE, run="own")
    asked = look(mandate, step(), runs=[paused()], reading=GO_ON)

    assert isinstance(_after_lift(asked), Claim)
