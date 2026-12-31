"""Which steps a mandate has left in a plan (slice 325, D1 and D4)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    PlanReport,
    PlanSlice,
    Step,
    has_number,
    is_done,
    is_stopped,
    not_in_plan,
    steps_left,
)
from amoeba.store.mandate_rows import MandateStop, step_name
from amoeba.store.mandate_values import StepPhase, WorkOrder
from operations.plan_reports import (
    broken_down,
    designed,
    finished,
    plan_of,
    untouched,
)

DESIGN, TASKS, BUILD = StepPhase
SLICES, BY_PHASE = WorkOrder


def _left(
    plan: PlanReport,
    order: WorkOrder = SLICES,
    through: StepPhase = BUILD,
    last_slice: int | None = None,
) -> list[str]:
    steps = steps_left(plan, order=order, through=through, last_slice=last_slice)
    return [step_name(step.slice, step.phase) for step in steps]


def test_slices_goes_through_each_slice_end_to_end() -> None:
    plan = plan_of(untouched(101), untouched(100))

    assert _left(plan) == [
        "100:design",
        "100:tasks",
        "100:build",
        "101:design",
        "101:tasks",
        "101:build",
    ]


def test_phases_goes_through_every_design_then_every_breakdown_then_the_builds() -> (
    None
):
    plan = plan_of(untouched(100), designed(101))

    assert _left(plan, BY_PHASE) == [
        "100:design",
        "100:tasks",
        "101:tasks",
        "100:build",
        "101:build",
    ]


@pytest.mark.parametrize(
    ("through", "left"),
    [
        (DESIGN, ["100:design"]),
        (TASKS, ["100:design", "100:tasks", "101:tasks"]),
        (BUILD, ["100:design", "100:tasks", "100:build", "101:tasks", "101:build"]),
    ],
)
def test_nothing_is_left_past_the_last_phase(
    through: StepPhase, left: list[str]
) -> None:
    assert _left(plan_of(untouched(100), designed(101)), through=through) == left


def test_nothing_is_left_past_the_last_slice() -> None:
    plan = plan_of(broken_down(100), broken_down(101), broken_down(102))

    assert _left(plan, last_slice=101) == ["100:build", "101:build"]


def test_a_slice_that_is_over_has_no_step() -> None:
    plan = plan_of(broken_down(100), finished(101), broken_down(102))

    assert _left(plan) == ["100:build", "102:build"]


def test_a_slice_added_later_is_carried_too_unless_a_last_one_was_named() -> None:
    before = plan_of(finished(100))
    after = plan_of(finished(100), broken_down(101))

    assert _left(before) == []
    assert _left(after) == ["101:build"]
    assert _left(after, last_slice=100) == []


def test_what_a_slice_that_is_over_reports_as_missing_does_not_count() -> None:
    deferred = untouched(100).model_copy(update={"over": True})

    assert deferred.missing(DESIGN) == ()
    assert _left(plan_of(deferred)) == []


def test_a_step_of_a_slice_that_the_plan_does_not_have_is_not_done() -> None:
    plan = plan_of(designed(100))

    assert is_done(plan, Step(100, DESIGN))
    assert not is_done(plan, Step(100, TASKS))
    assert not is_done(plan, Step(101, DESIGN))


@pytest.mark.parametrize(
    ("stop", "stopped"),
    [
        (DESIGN, {DESIGN, TASKS, BUILD}),
        (TASKS, {TASKS, BUILD}),
        (BUILD, {BUILD}),
    ],
)
def test_a_stop_is_reached_by_its_phase_and_any_later_one(
    stop: StepPhase, stopped: set[StepPhase]
) -> None:
    stops = (MandateStop(100, stop),)

    assert {phase for phase in StepPhase if is_stopped(Step(100, phase), stops)} == (
        stopped
    )
    assert not is_stopped(Step(101, BUILD), stops)


def test_a_stop_that_was_passed_stops_nothing() -> None:
    passed = MandateStop(100, DESIGN, datetime(2026, 12, 31, tzinfo=UTC))

    assert not is_stopped(Step(100, DESIGN), (passed,))
    assert is_stopped(Step(100, BUILD), (passed, MandateStop(100, BUILD)))


def test_a_stop_before_a_slice_whose_design_exists_is_before_its_tasks() -> None:
    plan = plan_of(designed(100))
    step = steps_left(plan, order=SLICES, through=BUILD, last_slice=None)[0]

    assert step == Step(100, TASKS)
    assert is_stopped(step, (MandateStop(100, DESIGN),))


def test_a_stop_on_a_slice_completed_by_hand_is_passed_over() -> None:
    plan = plan_of(finished(100), untouched(101))
    step = steps_left(plan, order=SLICES, through=BUILD, last_slice=None)[0]

    assert step == Step(101, DESIGN)
    assert not is_stopped(step, (MandateStop(100, DESIGN),))


def test_a_number_that_is_named_and_not_in_the_plan_is_told() -> None:
    plan = plan_of(untouched(100), finished(101))
    stops = (MandateStop(140, DESIGN), MandateStop(101, DESIGN))

    assert not_in_plan(plan, stops=stops, last_slice=130) == (130, 140)
    assert not_in_plan(plan, stops=stops[1:], last_slice=None) == ()


def test_an_entry_with_an_index_below_the_initiatives_has_no_number() -> None:
    assert not has_number(100, 1)
    assert has_number(100, 100)
    assert has_number(100, 101)


def test_a_report_travels_as_json_and_comes_back_whole() -> None:
    waiting = PlanSlice(
        number=100,
        name="First",
        over=False,
        design=(Missing(kind=MissingKind.OPEN_DECISIONS, names=("D3", "D5")),),
        tasks=(Missing(kind=MissingKind.NOTHING_WRITTEN),),
        build=(Missing(kind=MissingKind.NOT_MERGED, names=("100-slice.first",)),),
    )
    plan = plan_of(waiting)

    assert PlanReport.model_validate_json(plan.model_dump_json()) == plan
