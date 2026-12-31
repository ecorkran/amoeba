"""What of an initiative's plan is done, and which steps a mandate has left in it
(slice 325, D1 and D4).

The machine reads its checkout (``operations.plan_gather``) and sends a
:class:`PlanReport`; the hub, which has no checkout, works from that. Everything here is
plain data and pure functions: this module imports nothing from ``upstream``, so the hub
reaches it without reaching the code that runs ``cf``, ``sq`` or ``git``.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

from pydantic import BaseModel, ConfigDict

from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_values import StepPhase, WorkOrder

#: The phases of a slice in the order of work.
PHASES: Final = tuple(StepPhase)


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class MissingKind(StrEnum):
    """What keeps a phase from being done (D4)."""

    #: No design, or no task file with tasks in it.
    NOTHING_WRITTEN = "nothing_written"
    #: Context Forge would not let the next phase begin.
    GATE_REFUSED = "gate_refused"
    #: The design leaves decisions to the user.
    OPEN_DECISIONS = "open_decisions"
    #: The slice is not complete.
    TASKS_OPEN = "tasks_open"
    #: A branch of the slice is not merged into the target.
    NOT_MERGED = "not_merged"


class Missing(_Frozen):
    """One thing that is missing. ``names`` says which: the decisions, the branches, the
    gate's own message, or how many tasks are done; empty when nothing is written."""

    kind: MissingKind
    names: tuple[str, ...] = ()


class PlanSlice(_Frozen):
    """One numbered slice of the plan. A phase with nothing missing is done."""

    number: int
    name: str
    #: Complete and merged, deferred or deprecated: it has no step left.
    over: bool
    design: tuple[Missing, ...] = ()
    tasks: tuple[Missing, ...] = ()
    build: tuple[Missing, ...] = ()

    def missing(self, phase: StepPhase) -> tuple[Missing, ...]:
        """What keeps ``phase`` from being done; nothing for a slice that is over."""
        if self.over:
            return ()
        return {
            StepPhase.DESIGN: self.design,
            StepPhase.TASKS: self.tasks,
            StepPhase.BUILD: self.build,
        }[phase]


class PlanRun(_Frozen):
    """A run of the initiative on this machine, in any worktree of the repo."""

    run_id: str
    #: The slice it works on, or ``plan`` for one that works through an initiative.
    slice: int | None
    plan: int | None
    #: Squadron's status, liveness and kind of pause, raw.
    status: str
    liveness: str | None = None
    pause: str | None = None


class UnreadPart(StrEnum):
    """What the machine could not read."""

    PLAN = "plan"
    RUNS = "runs"


class Unread(_Frozen):
    """A read that failed twice, or that the time did not reach."""

    part: UnreadPart
    detail: str


class NoPlan(StrEnum):
    """Why there is no plan to read."""

    NO_SUCH_INITIATIVE = "no_such_initiative"
    NO_SLICE_PLAN = "no_slice_plan"


class PlanReport(_Frozen):
    """What the machine sends about one initiative in one checkout. With anything in
    ``unread`` the rest is not whole, and nothing is decided from it."""

    initiative: int
    #: By number, which is the order of execution.
    slices: tuple[PlanSlice, ...] = ()
    #: The names of the entries that have no number.
    unnumbered: tuple[str, ...] = ()
    no_plan: NoPlan | None = None
    #: Those that are not completed, and the one that was asked for by its id.
    runs: tuple[PlanRun, ...] = ()
    unread: tuple[Unread, ...] = ()

    def slice(self, number: int) -> PlanSlice | None:
        """The slice with that number, or ``None`` when the plan has none."""
        return next((one for one in self.slices if one.number == number), None)


@dataclass(frozen=True)
class Step:
    """One phase of one slice: what one pipeline run does."""

    slice: int
    phase: StepPhase


def has_number(initiative: int, index: int) -> bool:
    """Whether a plan entry has a number of its own. Context Forge counts those without
    one from 1, so theirs is below the initiative's."""
    return index >= initiative


def is_done(plan: PlanReport, step: Step) -> bool:
    """Whether the plan shows ``step`` done. A slice that is not in the plan shows
    nothing."""
    found = plan.slice(step.slice)
    return found is not None and not found.missing(step.phase)


def steps_left(
    plan: PlanReport, *, order: WorkOrder, through: StepPhase, last_slice: int | None
) -> tuple[Step, ...]:
    """The steps that are not done, in ``order``, up to the phase ``through`` of the
    slice ``last_slice`` (of every slice when it is ``None``)."""
    numbers = sorted(
        one.number
        for one in plan.slices
        if last_slice is None or one.number <= last_slice
    )
    phases = PHASES[: PHASES.index(through) + 1]
    if order is WorkOrder.SLICES:
        steps = [Step(number, phase) for number in numbers for phase in phases]
    else:
        steps = [Step(number, phase) for phase in phases for number in numbers]
    return tuple(step for step in steps if not is_done(plan, step))


def is_stopped(step: Step, stops: Iterable[MandateStop]) -> bool:
    """Whether a stop that was not passed comes before ``step``: one of its slice, at
    its phase or an earlier one."""
    return any(
        stop.slice == step.slice
        and stop.passed_at is None
        and PHASES.index(stop.phase) <= PHASES.index(step.phase)
        for stop in stops
    )


def not_in_plan(
    plan: PlanReport, *, stops: Collection[MandateStop], last_slice: int | None
) -> tuple[int, ...]:
    """The numbers that a mandate names and the plan does not have, in order."""
    named = {stop.slice for stop in stops}
    if last_slice is not None:
        named.add(last_slice)
    return tuple(sorted(named - {one.number for one in plan.slices}))
