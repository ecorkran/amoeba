"""Which of the machine's Squadron runs are an initiative's (slice 325, D5). Client-part
code, as ``operations.plan_gather``, which asks it.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from concurrent.futures import Executor
from pathlib import Path, PurePosixPath
from typing import Final

from amoeba.operations.mandate_plan import PlanRun
from amoeba.operations.plan_reads import PlanReads, read_value
from amoeba.upstream.context_forge.plan import CFSliceEntry
from amoeba.upstream.squadron.run_list import ListedRun

_LEADING_NUMBER: Final = re.compile(r"\s*(\d+)(?=$|[\s\-.])")
_NOT_IN_A_FILE_NAME: Final = re.compile(r"[^a-z0-9]+")


def runs_of(  # noqa: PLR0913 - what decides whether a run is the initiative's
    reads: PlanReads,
    pool: Executor,
    listed: Iterable[ListedRun],
    entries: Sequence[CFSliceEntry],
    initiative: int,
    named_run: str | None,
) -> tuple[PlanRun, ...]:
    """Those of ``listed`` that work on the initiative or on a slice of its plan, that
    are not completed and were started in a worktree of the checkout's repo, and
    ``named_run`` wherever and however it is.

    Raises:
        ReadFailedError: Which repo a run belongs to could not be read.
    """
    mine: list[tuple[ListedRun, PlanRun]] = []
    for run in listed:
        slice_number = _slice_of(run.slice, entries)
        plan_number = _number_in(run.plan)
        is_named = run.run_id == named_run
        works_here = slice_number is not None or plan_number == initiative
        if is_named or (works_here and not run.is_completed):
            mine.append((run, _plan_run(run, slice_number, plan_number)))
    wanted = {
        run.working_directory
        for run, _ in mine
        if run.run_id != named_run and run.working_directory is not None
    }
    here = pool.submit(reads.shared_directory, reads.checkout)
    asked = {one: pool.submit(reads.shared_directory, one) for one in wanted}
    shared: dict[Path, Path | None] = {
        one: read_value(answer.result()) for one, answer in asked.items()
    }
    own = read_value(here.result())
    return tuple(
        found
        for run, found in mine
        if run.run_id == named_run
        or (
            run.working_directory is not None
            and own is not None
            and shared[run.working_directory] == own
        )
    )


def _plan_run(run: ListedRun, slice_number: int | None, plan: int | None) -> PlanRun:
    return PlanRun(
        run_id=run.run_id,
        slice=slice_number,
        plan=plan,
        status=run.status,
        liveness=run.liveness,
        pause=None if run.checkpoint is None else run.checkpoint.kind,
    )


def _slice_of(text: str | None, entries: Iterable[CFSliceEntry]) -> int | None:
    """The slice of the plan that a run's ``slice`` names: by its number, alone or at
    the start of a file's name, or by its name as its design's file or the plan has
    it."""
    if text is None:
        return None
    number = _number_in(text)
    wanted = _as_file_name(text)
    if not wanted:
        return None
    for entry in entries:
        named = {_as_file_name(entry.name)}
        if entry.design_file is not None:
            named.add(_as_file_name(PurePosixPath(entry.design_file).stem))
            named.add(
                _as_file_name(PurePosixPath(entry.design_file).stem.partition(".")[2])
            )
        if entry.index == number or wanted in named:
            return entry.index
    return None


def _number_in(text: str | None) -> int | None:
    found = None if text is None else _LEADING_NUMBER.match(text)
    return None if found is None else int(found[1])


def _as_file_name(text: str) -> str:
    return _NOT_IN_A_FILE_NAME.sub("-", text.casefold()).strip("-")
