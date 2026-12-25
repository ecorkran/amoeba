"""The client part's read of the machine ``status`` runs on (261 D11, 269 D7).

``status`` needs its working directory's Context Forge project and five facts about
the machine's runs: the ``sq runs list`` listing, each run's directory's project, a
paused run's run file, the calls log, and (in the close sweep) whether a run missing
from the listing still has a run file. :func:`gather_runs` reads the project and the
first four and returns a :class:`MachineGather`; the hub part reads its
:class:`RunsDocument` and no disk. This is client-part code (it runs ``cf`` and ``sq``
and reads files), so the hub never imports it.

Time: the working directory's ``cf get`` and the listing run at the same time, each with
its own timeout; then the other run directories' lookups run together
(``operations.run_lookups``). Only those calls leave the calling thread: the
``open_runs`` step runs on it, because it holds the store connection. A machine's own
report (383 D6) looks no working directory up: :func:`gather_report_runs`.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Generator, Mapping, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.operations.deps import Deps, ListRuns
from amoeba.operations.here import caller_of
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.run_gather_document import machine_document
from amoeba.operations.run_lookups import look_up, lookup_of
from amoeba.operations.runs_document import (
    RunLookup,
    RunsDocument,
    listing_problem_document,
)
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.context_forge.project_of import project_of
from amoeba.upstream.squadron.run_list import (
    ListedRun,
    RunListProblem,
)

#: How many ``cf`` and ``sq`` calls one gather runs at a time (269 D7).
GATHER_WORKERS: Final = 8


@dataclass(frozen=True)
class MachineGather:
    """What ``status`` gathers on its machine."""

    here: HereCaller | HereNotAProject
    #: The hub's reply, which the prune after ``status`` reuses (262 D12).
    open_runs: OpenRunsReply
    runs: RunsDocument


def gather_runs(  # noqa: PLR0913 - the edges the gather reads, each a value
    *,
    directory: Path,
    list_runs: ListRuns,
    run: CfRun,
    runs_dir: Path,
    calls_dir: Path,
    scratch_dirs: Sequence[Path],
    clock: Callable[[], float],
    open_runs: Callable[[], OpenRunsReply],
    workers: int,
) -> MachineGather:
    """Read ``directory``'s project and the machine's runs, on ``workers`` threads.

    ``open_runs`` asks the hub which runs this machine's open questions name; it is
    called once, while the listing runs. Each of those the listing does not show and
    whose run file is gone is ``absent`` (262 D9). ``scratch_dirs`` are the answering
    scratch roots: a run in one is left out. ``clock`` is a monotonic clock in seconds,
    for the time limit on the lookups.

    Raises:
        ContextForgeError: ``cf`` gave no usable answer for ``directory``;
            ``open_runs`` is not called.
        HubUnreachableError, HubRefusedError: ``open_runs`` got no reply or was
            refused. No run directory is looked up after either error.
    """
    with _gather_pool(workers) as pool:
        own = pool.submit(project_of, directory=directory, run=run)
        listing = pool.submit(list_runs)
        outcome = own.result()
        here = caller_of(outcome)
        opened = open_runs()
        runs = _runs_from(
            listing,
            opened,
            pool,
            run=run,
            runs_dir=runs_dir,
            calls_dir=calls_dir,
            scratch_dirs=scratch_dirs,
            clock=clock,
            known={directory: lookup_of(outcome)},
        )
    return MachineGather(here, opened, runs)


def _runs_from(  # noqa: PLR0913 - the edges the gather reads, each a value
    listing: Future[list[ListedRun] | RunListProblem],
    opened: OpenRunsReply,
    pool: ThreadPoolExecutor,
    *,
    run: CfRun,
    runs_dir: Path,
    calls_dir: Path,
    scratch_dirs: Sequence[Path],
    clock: Callable[[], float],
    known: Mapping[Path, RunLookup],
) -> RunsDocument:
    """The runs document once ``listing`` is read. ``known`` holds the directories
    already looked up."""
    listed = listing.result()
    if isinstance(listed, RunListProblem):
        return listing_problem_document(listed.reason)
    open_items = [
        item
        for item in listed
        if not item.is_completed and not _is_scratch(item, scratch_dirs)
    ]
    found = look_up(
        _directories(open_items), pool=pool, run=run, clock=clock, known=known
    )
    return machine_document(
        listed,
        open_items,
        found,
        runs_dir=runs_dir,
        calls_dir=calls_dir,
        open_run_ids=opened.run_ids,
    )


def gather_machine_runs(
    directory: Path, deps: Deps, open_runs: Callable[[], OpenRunsReply]
) -> MachineGather:
    """:func:`gather_runs` through the edges ``deps`` holds."""
    return gather_runs(
        directory=directory,
        list_runs=deps.list_runs,
        run=deps.cf_run,
        runs_dir=deps.squadron_runs_dir,
        calls_dir=deps.calls_log_dir,
        scratch_dirs=(deps.answering_dir,),
        clock=time.monotonic,
        open_runs=open_runs,
        workers=GATHER_WORKERS,
    )


def gather_report_runs(
    deps: Deps, open_runs: Callable[[], OpenRunsReply]
) -> RunsDocument:
    """The machine's runs for its own report (383 D6): no working directory's project.

    ``open_runs`` is called on this thread while the listing runs, so the two waits
    overlap, which the shortest report interval counts on
    (``tests/operations/test_report_bound.py``).

    Raises:
        HubUnreachableError, HubRefusedError: ``open_runs`` got no reply or was refused.
    """
    with _gather_pool(GATHER_WORKERS) as pool:
        listing = pool.submit(deps.list_runs)
        opened = open_runs()
        return _runs_from(
            listing,
            opened,
            pool,
            run=deps.cf_run,
            runs_dir=deps.squadron_runs_dir,
            calls_dir=deps.calls_log_dir,
            scratch_dirs=(deps.answering_dir,),
            clock=time.monotonic,
            known={},
        )


@contextmanager
def _gather_pool(workers: int) -> Generator[ThreadPoolExecutor]:
    """One gather's pool. When the calling thread raises, the calls not yet started are
    cancelled and those running are waited for; each ends at its own timeout."""
    pool = ThreadPoolExecutor(max_workers=workers)
    try:
        yield pool
    finally:
        pool.shutdown(wait=True, cancel_futures=True)


def _is_scratch(item: ListedRun, scratch_dirs: Sequence[Path]) -> bool:
    """Whether the run started in an answering scratch directory (never listed)."""
    directory = item.working_directory
    if directory is None or not directory.exists():
        return False
    resolved = directory.resolve()
    return any(resolved.is_relative_to(root.resolve()) for root in scratch_dirs)


def _directories(items: Sequence[ListedRun]) -> list[Path]:
    """The runs' directories, paused runs' first, so a spent gather time costs the runs
    that matter least."""
    ordered = sorted(items, key=lambda item: not item.is_paused)
    return [
        item.working_directory for item in ordered if item.working_directory is not None
    ]
