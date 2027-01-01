"""D5's table row by row (slice 325): each decides before the rows below it. What lifts
a hold, and what the user wrote, are in ``test_mandate_lifts.py``."""

from __future__ import annotations

from dataclasses import replace

import pytest

from amoeba.operations.mandate_next import mandate_next
from amoeba.operations.mandate_outcomes import (
    Claim,
    Finished,
    GiveAgain,
    Held,
    Look,
    OthersWentOn,
    Rest,
    RunWentOn,
    StepDone,
    counts_as_read,
)
from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    NoPlan,
    PlanReport,
    PlanRun,
    PlanSlice,
    Step,
    Unread,
    UnreadPart,
)
from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_values import HoldReason, StepPhase, StepState, WorkOrder
from operations.mandate_looks import (
    FAILED,
    FREE,
    GO_ON,
    HOLD,
    NEITHER,
    PLAN,
    look,
    paused,
    run,
    standing,
    step,
)
from operations.plan_reports import (
    TASKS_OPEN,
    broken_down,
    designed,
    finished,
    plan_of,
    untouched,
)

DESIGN, TASKS, BUILD = StepPhase
DONE, FAILED_STEP = StepState.DONE, StepState.FAILED
UNREAD = (Unread(part=UnreadPart.RUNS, detail="sq runs list: exit 1"),)
UNNUMBERED = PLAN.model_copy(update={"unnumbered": ("Tidy up",)})
STOP_AT_100 = replace(FREE, stops=(MandateStop(100, DESIGN),))


def _held(asked: Look) -> Held:
    answer = mandate_next(asked)
    assert isinstance(answer, Held)
    return answer


def _with(**changed: object) -> PlanReport:
    return PLAN.model_copy(update=changed)


def _lacks(*missing: Missing) -> PlanReport:
    """The design of 100 lacks ``missing``."""
    return plan_of(untouched(100).model_copy(update={"design": missing}))


# --- Before the rows ---------------------------------------------------------------


@pytest.mark.parametrize("runs", [[], [run()], [paused()], [run(status="completed")]])
def test_a_step_that_the_plan_shows_done_is_closed_first(runs: list[PlanRun]) -> None:
    asked = look(
        standing(), step(), plan=plan_of(designed(100)), runs=runs, case_waits=True
    )

    assert mandate_next(asked) == StepDone()


def test_a_plan_that_was_not_read_shows_nothing_done() -> None:
    plan = plan_of(designed(100)).model_copy(update={"unread": UNREAD})

    assert _held(look(standing(), step(), plan=plan)).reason is HoldReason.UNREADABLE


@pytest.mark.parametrize(
    "runs", [[run("other")], [run("other", "completed")], [run("other", "failed")], []]
)
def test_the_run_of_the_last_hold_is_forgotten_once_it_went_on(
    runs: list[PlanRun],
) -> None:
    assert mandate_next(look(standing(hold_run="other"), runs=runs)) == RunWentOn()


# --- Row 1 -------------------------------------------------------------------------


def test_a_session_without_a_mandate_gets_nothing() -> None:
    assert mandate_next(look(None)) is Rest.NOT_NOW


@pytest.mark.parametrize("reading", [None, GO_ON, HOLD, FAILED])
def test_nothing_happens_when_it_does_not_decide_or_he_wrote_after(
    reading: object,
) -> None:
    done = plan_of(designed(100))
    asked = replace(look(standing(), step(), plan=done), reading=reading)

    for one in (replace(asked, decides=False), replace(asked, wrote_after=True)):
        assert mandate_next(one) is Rest.NOT_NOW
        assert not counts_as_read(one, Rest.NOT_NOW)


# --- Row 2 -------------------------------------------------------------------------


@pytest.mark.parametrize("reading", [None, GO_ON, HOLD, FAILED])
def test_a_case_that_waits_comes_before_his_words_and_the_plan(reading: object) -> None:
    asked = look(standing(), plan=_with(unread=UNREAD), case_waits=True)
    asked = replace(asked, reading=reading)

    assert mandate_next(asked) is Rest.CASE_WAITS
    assert not counts_as_read(asked, Rest.CASE_WAITS)


# --- Row 3 (each reading: test_mandate_lifts.py) -----------------------------------


@pytest.mark.parametrize("plan", [_with(unread=UNREAD), UNNUMBERED, plan_of()])
def test_wait_comes_before_what_the_plan_says(plan: PlanReport) -> None:
    held = _held(look(standing(), plan=plan, runs=[run()], reading=HOLD))

    assert (held.reason, held.words) == (HoldReason.HE_WROTE, "wait")


def test_wait_names_the_step_it_is_about() -> None:
    assert _held(look(standing(), reading=HOLD)).step == Step(100, DESIGN)
    on_tasks = look(standing(), step(TASKS), reading=HOLD)
    assert _held(on_tasks).step == Step(100, TASKS)
    unread = look(standing(), plan=_with(unread=UNREAD), reading=HOLD)
    assert _held(unread).step is None


# --- Row 5 -------------------------------------------------------------------------


def test_what_could_not_be_read_comes_before_everything_in_it() -> None:
    plan = UNNUMBERED.model_copy(update={"unread": UNREAD})
    held = _held(look(standing(), step(), plan=plan, runs=[run()]))

    assert (held.reason, held.unread) == (HoldReason.UNREADABLE, UNREAD)


@pytest.mark.parametrize("runs", [[], [run()]])
def test_a_number_that_is_not_in_the_plan_holds_before_its_runs(
    runs: list[PlanRun],
) -> None:
    terms = replace(FREE, stops=(MandateStop(340, DESIGN),), last_slice=350)
    held = _held(look(standing(terms), plan=UNNUMBERED, runs=runs))

    assert (held.reason, held.names) == (HoldReason.NOT_IN_PLAN, ("340", "350"))


@pytest.mark.parametrize("why", NoPlan)
def test_an_initiative_with_no_plan_is_not_in_the_plan(why: NoPlan) -> None:
    terms = replace(FREE, stops=(MandateStop(340, DESIGN),))
    plan = PlanReport(initiative=100, no_plan=why)

    held = _held(look(standing(terms), plan=plan))

    assert (held.reason, held.names) == (HoldReason.NOT_IN_PLAN, ())


def test_an_entry_with_no_number_added_later_holds_before_the_runs() -> None:
    held = _held(look(standing(), step(), plan=UNNUMBERED, runs=[run()]))

    assert (held.reason, held.names) == (HoldReason.UNNUMBERED, ("Tidy up",))


# --- Row 6 -------------------------------------------------------------------------

GOES = [
    run(),
    paused(pause="agent_question"),
    #: From a Squadron that does not say whether the process is there.
    run().model_copy(update={"liveness": None}),
]


@pytest.mark.parametrize("going", GOES)
def test_a_run_that_goes_is_waited_for(going: PlanRun) -> None:
    """The claimed step's own run, and beside it one that is stuck."""
    asked = look(standing(), step(), runs=[paused("other"), going])

    assert mandate_next(asked) is Rest.RUN_GOES
    assert counts_as_read(asked, Rest.RUN_GOES)


def test_a_second_mandate_waits_for_a_run_of_the_first() -> None:
    first = run("amoeba-m2-100-design-1-aaaaaa")

    assert mandate_next(look(standing(), runs=[first])) is Rest.RUN_GOES


@pytest.mark.parametrize("plan", [PLAN, plan_of(finished(100))])
def test_a_run_started_under_another_id_is_waited_for(plan: PlanReport) -> None:
    """Though the claimed step's own never started, or no step is left."""
    asked = look(standing(), step(given=2, slice_number=101), plan=plan)
    asked = replace(asked, plan=plan.model_copy(update={"runs": (run("by hand"),)}))

    assert mandate_next(asked) is Rest.RUN_GOES


# --- Row 7 -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stuck", "reason"),
    [
        (paused(pause="loop_exhausted"), HoldReason.REVIEW_FAILED),
        (paused(pause="not_converging"), HoldReason.REVIEW_FAILED),
        (paused(pause="awaits_human"), HoldReason.RUN_PAUSED),
        (paused(pause="usage_limit"), HoldReason.RUN_PAUSED),
        (paused(pause="a kind of next year"), HoldReason.RUN_PAUSED),
        (run(status="paused"), HoldReason.RUN_PAUSED),
        (run(liveness="orphaned"), HoldReason.RUN_PAUSED),
        (run(liveness="stale"), HoldReason.RUN_PAUSED),
    ],
)
def test_its_own_run_that_is_stuck_holds_it(stuck: PlanRun, reason: HoldReason) -> None:
    held = _held(look(standing(), step(), runs=[paused("other"), stuck]))

    assert held.reason is reason
    assert (held.run, held.step) == (stuck, Step(100, DESIGN))
    assert held.also == (paused("other"),)
    assert not held.step_failed


def test_another_run_that_is_stuck_holds_it_before_the_step_is_given_again() -> None:
    held = _held(look(standing(), step(), runs=[paused("other")]))

    assert (held.reason, held.run) == (HoldReason.RUN_PAUSED, paused("other"))
    assert held.step is None


def test_after_a_lift_another_run_is_passed_over() -> None:
    """With every other one that was named beside it."""
    lifted = standing(hold_run="other", hold_also=("third",))
    runs = [paused("other"), paused("third")]

    assert mandate_next(look(lifted, runs=runs)) == Claim(Step(100, DESIGN))


@pytest.mark.parametrize("stuck", [paused("later"), run("later", liveness="orphaned")])
def test_after_a_lift_a_run_that_the_question_did_not_name_holds_it(
    stuck: PlanRun,
) -> None:
    lifted = standing(hold_run="other", hold_also=("third",))
    runs = [paused("other"), paused("third"), stuck]

    held = _held(look(lifted, runs=runs))

    assert (held.reason, held.run) == (HoldReason.RUN_PAUSED, stuck)
    assert held.also == (paused("other"), paused("third"))


@pytest.mark.parametrize("third", [[run("third")], []])
def test_a_run_named_beside_it_is_forgotten_once_it_went_on(
    third: list[PlanRun],
) -> None:
    lifted = standing(hold_run="other", hold_also=("third", "fourth"))
    runs = [paused("other"), paused("fourth"), *third]

    assert mandate_next(look(lifted, runs=runs)) == OthersWentOn(("fourth",))


def test_after_a_lift_its_own_run_is_resumed() -> None:
    given_up = step(state=FAILED_STEP)
    for stuck in (paused(), run(liveness="orphaned")):
        asked = look(standing(hold_run="own"), given_up, runs=[stuck])

        assert mandate_next(asked) == Claim(Step(100, DESIGN), "own", resumes=True)


def test_its_own_run_that_pauses_again_holds_it_again() -> None:
    """Also when no look saw it go in between."""
    asked = look(standing(hold_run="own"), step(number=2), runs=[paused()])

    assert _held(asked).reason is HoldReason.RUN_PAUSED


def test_what_the_run_of_a_step_that_is_done_left_over_holds_nothing() -> None:
    before = step(state=DONE, run_id="before")
    asked = look(
        standing(), before, plan=plan_of(designed(100)), runs=[paused("before")]
    )

    assert mandate_next(asked) == Claim(Step(100, TASKS))


@pytest.mark.parametrize("status", ["failed", "completed"])
def test_a_run_of_another_that_ended_holds_nothing(status: str) -> None:
    asked = look(standing(), runs=[run("other", status)])

    assert mandate_next(asked) == Claim(Step(100, DESIGN))


# --- Row 8 -------------------------------------------------------------------------


def test_a_step_that_was_not_started_is_given_once_more() -> None:
    once = step(slice_number=101)

    assert mandate_next(look(standing(), once)) == GiveAgain(once)


def test_then_it_holds() -> None:
    held = _held(look(standing(STOP_AT_100), step(given=2)))

    assert (held.reason, held.step) == (HoldReason.NOT_STARTED, Step(100, DESIGN))
    assert not held.step_failed  # his lift gives it up


# --- Row 9 -------------------------------------------------------------------------

NO_GATE = Missing(kind=MissingKind.GATE_REFUSED, names=("Review: CONCERNS",))
OPEN = Missing(kind=MissingKind.OPEN_DECISIONS, names=("D3", "D5"))


@pytest.mark.parametrize("status", ["completed", "failed"])
@pytest.mark.parametrize(
    ("missing", "reason"),
    [
        ((OPEN,), HoldReason.OPEN_DECISIONS),
        ((NO_GATE, OPEN), HoldReason.OPEN_DECISIONS),
        ((NO_GATE,), HoldReason.REVIEW_FAILED),
        ((Missing(kind=MissingKind.NOTHING_WRITTEN),), HoldReason.NOT_MOVED),
    ],
)
def test_a_run_that_ended_with_the_step_not_done_holds_by_what_is_missing(
    missing: tuple[Missing, ...], reason: HoldReason, status: str
) -> None:
    ended = run(status=status)
    held = _held(
        look(standing(STOP_AT_100), step(), plan=_lacks(*missing), runs=[ended])
    )

    assert (held.reason, held.missing, held.run) == (reason, missing, ended)
    assert held.step == Step(100, DESIGN)
    assert held.step_failed


def test_a_merge_done_with_a_task_unchecked_has_not_moved() -> None:
    asked = look(
        standing(),
        step(BUILD),
        plan=plan_of(broken_down(100)),
        runs=[run(status="completed")],
    )

    held = _held(asked)

    assert (held.reason, held.missing) == (HoldReason.NOT_MOVED, TASKS_OPEN)


def test_a_slice_that_is_not_in_the_plan_any_more_has_not_moved() -> None:
    asked = look(
        standing(), step(), plan=plan_of(finished(101)), runs=[run(status="completed")]
    )

    held = _held(asked)

    assert (held.reason, held.missing) == (HoldReason.NOT_MOVED, ())


# --- Row 10 ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("changed", "slices"),
    [
        ({}, (finished(100), finished(101))),
        ({"last_slice": 100}, (finished(100), untouched(101))),
        ({"through": DESIGN}, (designed(100), broken_down(101))),
    ],
)
def test_it_is_finished_when_no_step_is_left_within_its_extent(
    changed: dict[str, object], slices: tuple[PlanSlice, ...]
) -> None:
    terms = replace(STOP_AT_100, **changed)  # type: ignore[arg-type]

    assert mandate_next(look(standing(terms), plan=plan_of(*slices))) == Finished()


# --- Rows 11 and 12 ----------------------------------------------------------------


def test_a_stop_holds_before_its_step_is_claimed() -> None:
    held = _held(look(standing(STOP_AT_100)))

    assert (held.reason, held.step) == (HoldReason.STOP, Step(100, DESIGN))


def test_a_stop_whose_phase_is_done_holds_before_the_next() -> None:
    held = _held(look(standing(STOP_AT_100), plan=plan_of(designed(100))))

    assert held.step == Step(100, TASKS)


@pytest.mark.parametrize(
    ("order", "expected"),
    [(WorkOrder.SLICES, Step(100, TASKS)), (WorkOrder.PHASES, Step(101, DESIGN))],
)
@pytest.mark.parametrize("reading", [None, GO_ON, NEITHER])
def test_the_next_step_is_claimed_with_a_run_of_its_own(
    order: WorkOrder, expected: Step, reading: object
) -> None:
    plan = plan_of(designed(100), untouched(101))
    asked = look(standing(replace(FREE, order=order)), step(state=DONE), plan=plan)
    asked = replace(asked, reading=reading)

    answer = mandate_next(asked)

    assert isinstance(answer, Claim)
    assert answer == Claim(expected)
    assert counts_as_read(asked, answer)


def test_an_attempt_that_never_started_is_started_under_its_id() -> None:
    asked = look(standing(), step(state=FAILED_STEP, given=2))

    assert mandate_next(asked) == Claim(Step(100, DESIGN), "own", resumes=False)


def test_a_failed_run_is_resumed_and_a_completed_one_is_not_used_again() -> None:
    before = step(state=FAILED_STEP)

    failed = mandate_next(look(standing(), before, runs=[run(status="failed")]))
    completed = mandate_next(look(standing(), before, runs=[run(status="completed")]))

    assert failed == Claim(Step(100, DESIGN), "own", resumes=True)
    assert completed == Claim(Step(100, DESIGN))


def test_a_run_that_the_machine_was_not_asked_about_is_not_used_again() -> None:
    """It names the last step's run alone, so whether this one ran is not known."""
    earlier = step(state=FAILED_STEP, run_id="earlier")
    later = step(state=DONE, slice_number=101, number=2)
    plan = plan_of(untouched(100), designed(101))

    assert mandate_next(look(standing(), earlier, later, plan=plan)) == Claim(
        Step(100, DESIGN)
    )


def test_a_step_that_was_done_and_is_not_any_more_gets_a_new_run() -> None:
    """A design that was taken out again, for example."""
    assert mandate_next(look(standing(), step(state=DONE))) == Claim(Step(100, DESIGN))
