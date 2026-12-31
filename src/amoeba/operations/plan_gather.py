"""What a machine reads of one initiative's plan and its runs, for the next step of a
mandate (slice 325, D4 and D5). Client-part code: the hub never imports it.

The slices, their tasks, the branches and the runs are read at the same time; then, for
each slice that is not over and has a design, its gates and its open decisions, on as
many threads as :data:`GATHER_WORKERS`. A read that failed twice is named in the report,
which then is not whole.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    NoPlan,
    PlanReport,
    PlanSlice,
    Unread,
    UnreadPart,
    has_number,
)
from amoeba.operations.plan_reads import PlanReads, ReadFailedError, read_value
from amoeba.operations.plan_runs import runs_of
from amoeba.operations.run_gather import GATHER_WORKERS
from amoeba.upstream.bounded_text import cut_to_bound
from amoeba.upstream.context_forge.gate_read import GateOpen, GateRefused
from amoeba.upstream.context_forge.plan import (
    CFErrorDocument,
    CFSliceEntry,
    CFTaskCount,
)
from amoeba.upstream.context_forge.target_read import ReadFailure

#: Context Forge's word for a slice whose tasks are all done.
_COMPLETE: Final = "complete"
#: Its words for a slice that is left out of the plan.
_SET_ASIDE: Final = frozenset({"deferred", "deprecated"})
#: The process's phases whose gates say that a design, and a task breakdown, is done.
_TASKS_PHASE: Final = 5
_BUILD_PHASE: Final = 6


type _Gate = GateOpen | GateRefused | ReadFailure


@dataclass(frozen=True)
class _SliceReads:
    """What is asked about one slice with a design; ``None`` for what is not asked."""

    design: Future[_Gate]
    decisions: Future[tuple[str, ...] | ReadFailure]
    tasks: Future[_Gate] | None


@dataclass(frozen=True)
class _Plan:
    """The report without its runs, and the entries the runs are matched with."""

    report: PlanReport
    numbered: tuple[CFSliceEntry, ...]


def gather_plan(reads: PlanReads, initiative: int, named_run: str | None) -> PlanReport:
    """The report on ``initiative``. Its runs are those that are not completed, in any
    worktree of the checkout's repo, and ``named_run`` wherever it was started."""
    with ThreadPoolExecutor(max_workers=GATHER_WORKERS) as pool:
        listed = pool.submit(reads.runs)
        try:
            plan = _plan_part(reads, pool, initiative)
            if isinstance(plan, NoPlan):
                return PlanReport(initiative=initiative, no_plan=plan)
        except ReadFailedError as error:
            return PlanReport(
                initiative=initiative, unread=(_unread(UnreadPart.PLAN, error),)
            )
        try:
            runs = runs_of(
                reads,
                pool,
                read_value(listed.result()),
                plan.numbered,
                initiative,
                named_run,
            )
        except ReadFailedError as error:
            return plan.report.model_copy(
                update={"unread": (_unread(UnreadPart.RUNS, error),)}
            )
    return plan.report.model_copy(update={"runs": runs})


def _plan_part(
    reads: PlanReads, pool: ThreadPoolExecutor, initiative: int
) -> _Plan | NoPlan:
    """The plan's part of the report, or why there is no plan.

    Raises:
        ReadFailedError: Something of it could not be read.
    """
    listed = pool.submit(reads.slices, initiative)
    counts = pool.submit(reads.task_counts, initiative)
    branches = pool.submit(reads.unmerged)
    plan = read_value(listed.result())
    if isinstance(plan, CFErrorDocument):
        return _no_plan(reads, initiative)
    numbered = tuple(one for one in plan.entries if has_number(initiative, one.index))
    tasks = {one.index: one for one in read_value(counts.result())}
    unmerged = read_value(branches.result())
    report = PlanReport(
        initiative=initiative,
        slices=_slices(reads, pool, numbered, tasks, unmerged),
        unnumbered=tuple(
            one.name
            for one in plan.entries
            if not has_number(initiative, one.index) and not _is_settled(one)
        ),
    )
    return _Plan(report, numbered)


def _unread(part: UnreadPart, error: ReadFailedError) -> Unread:
    return Unread(part=part, detail=cut_to_bound(error.detail))


def _no_plan(reads: PlanReads, initiative: int) -> NoPlan:
    """Context Forge gives every error one code, so only its list of the initiatives
    says whether this one is there and merely has no plan."""
    known = read_value(reads.initiatives())
    is_there = any(one.index == initiative for one in known)
    return NoPlan.NO_SLICE_PLAN if is_there else NoPlan.NO_SUCH_INITIATIVE


# --- the slices -------------------------------------------------------------------


def _slices(
    reads: PlanReads,
    pool: ThreadPoolExecutor,
    entries: Sequence[CFSliceEntry],
    tasks: Mapping[int, CFTaskCount],
    unmerged: Mapping[int, tuple[str, ...]],
) -> tuple[PlanSlice, ...]:
    asked = {
        one.index: _ask(reads, pool, one.design_file, tasks.get(one.index))
        for one in entries
        if one.design_file is not None and not _is_settled(one)
    }
    return tuple(
        _slice(
            one,
            asked.get(one.index),
            tasks.get(one.index),
            unmerged.get(one.index, ()),
        )
        for one in sorted(entries, key=lambda one: one.index)
    )


def _is_settled(entry: CFSliceEntry) -> bool:
    """Whether nothing but its branches can keep a step of it open."""
    return entry.status == _COMPLETE or entry.status in _SET_ASIDE


def _ask(
    reads: PlanReads,
    pool: ThreadPoolExecutor,
    design_file: str,
    count: CFTaskCount | None,
) -> _SliceReads:
    stem = PurePosixPath(design_file).stem
    has_tasks = count is not None and count.total > 0
    return _SliceReads(
        design=pool.submit(reads.gate, _TASKS_PHASE, stem),
        decisions=pool.submit(reads.open_decisions, design_file),
        tasks=pool.submit(reads.gate, _BUILD_PHASE, stem) if has_tasks else None,
    )


def _slice(
    entry: CFSliceEntry,
    asked: _SliceReads | None,
    count: CFTaskCount | None,
    branches: tuple[str, ...],
) -> PlanSlice:
    not_merged = _missing(MissingKind.NOT_MERGED, branches)
    if _is_settled(entry):
        over = entry.status in _SET_ASIDE or not branches
        build = () if over else not_merged
        return PlanSlice(number=entry.index, name=entry.name, over=over, build=build)
    nothing = (Missing(kind=MissingKind.NOTHING_WRITTEN),)
    design, tasks = nothing, nothing
    if asked is not None:
        decisions = read_value(asked.decisions.result())
        design = (
            *_missing(MissingKind.OPEN_DECISIONS, decisions),
            *_refused(asked.design.result()),
        )
        tasks = nothing if asked.tasks is None else _refused(asked.tasks.result())
    done = () if count is None else (f"{count.completed} of {count.total}",)
    return PlanSlice(
        number=entry.index,
        name=entry.name,
        over=False,
        design=design,
        tasks=tasks,
        build=(Missing(kind=MissingKind.TASKS_OPEN, names=done), *not_merged),
    )


def _missing(kind: MissingKind, names: tuple[str, ...]) -> tuple[Missing, ...]:
    return (Missing(kind=kind, names=names),) if names else ()


def _refused(gate: _Gate) -> tuple[Missing, ...]:
    answer = read_value(gate)
    if isinstance(answer, GateOpen):
        return ()
    return (Missing(kind=MissingKind.GATE_REFUSED, names=(answer.message,)),)
