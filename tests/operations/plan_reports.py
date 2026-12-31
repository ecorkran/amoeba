"""Plans as a machine reports them, for the tests of what a mandate does next."""

from __future__ import annotations

from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    PlanReport,
    PlanSlice,
)

NOTHING = (Missing(kind=MissingKind.NOTHING_WRITTEN),)
TASKS_OPEN = (Missing(kind=MissingKind.TASKS_OPEN, names=("0 of 3",)),)


def untouched(number: int) -> PlanSlice:
    """A slice of which nothing is written."""
    return PlanSlice(
        number=number,
        name=f"Slice {number}",
        over=False,
        design=NOTHING,
        tasks=NOTHING,
        build=TASKS_OPEN,
    )


def designed(number: int) -> PlanSlice:
    return untouched(number).model_copy(update={"design": ()})


def broken_down(number: int) -> PlanSlice:
    """Its design and its tasks are done."""
    return designed(number).model_copy(update={"tasks": ()})


def finished(number: int) -> PlanSlice:
    return PlanSlice(number=number, name=f"Slice {number}", over=True)


def plan_of(*slices: PlanSlice, initiative: int = 100) -> PlanReport:
    return PlanReport(initiative=initiative, slices=slices)
