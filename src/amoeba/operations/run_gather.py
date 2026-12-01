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
``open_runs`` step runs on it, because it holds the store connection.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Generator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.config.home import ANSWERING_DIR_NAME
from amoeba.operations.calls_log import CallEntry, last_calls
from amoeba.operations.deps import Deps, ListRuns
from amoeba.operations.here import caller_of
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.run_lookups import look_up, lookup_of
from amoeba.operations.runs_document import (
    CallLine,
    CompletedRun,
    LookupKind,
    OpenRun,
    RunCheckpoint,
    RunFileFacts,
    RunLookup,
    RunsDocument,
    build_runs_document,
    listing_problem_document,
)
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.context_forge.project_of import project_of
from amoeba.upstream.squadron.run_file import (
    RunFacts,
    RunFileProblem,
    read_run_facts,
    run_file_exists,
)
from amoeba.upstream.squadron.run_list import (
    ListedCheckpoint,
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
        listed = listing.result()
        if isinstance(listed, RunListProblem):
            problem = listing_problem_document(listed.reason)
            return MachineGather(here, opened, problem)
        open_items = [
            item
            for item in listed
            if not item.is_completed and not _is_scratch(item, scratch_dirs)
        ]
        found = look_up(
            _directories(open_items),
            pool=pool,
            run=run,
            clock=clock,
            known={directory: lookup_of(outcome)},
        )
    runs = _document(
        listed,
        open_items,
        found,
        runs_dir=runs_dir,
        calls_dir=calls_dir,
        open_run_ids=opened.run_ids,
    )
    return MachineGather(here, opened, runs)


def scratch_roots(answering_dir: Path, legacy_home: Path | None) -> tuple[Path, ...]:
    """The directories whose runs are answering scratch: the answering directory and,
    for a paused answering run started before the state move, the legacy one (D12)."""
    if legacy_home is None:
        return (answering_dir,)
    return (answering_dir, legacy_home / ANSWERING_DIR_NAME)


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
        scratch_dirs=scratch_roots(deps.answering_dir, deps.legacy_home),
        clock=time.monotonic,
        open_runs=open_runs,
        workers=GATHER_WORKERS,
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


def _document(  # noqa: PLR0913 - what was read, and where the rest is
    listed: Sequence[ListedRun],
    open_items: Sequence[ListedRun],
    found: Mapping[Path, RunLookup],
    *,
    runs_dir: Path,
    calls_dir: Path,
    open_run_ids: Sequence[str],
) -> RunsDocument:
    """The runs document, reading the paused runs' files and the calls log."""
    paused_items = [item for item in open_items if item.is_paused]
    calls = last_calls(calls_dir, [item.run_id for item in paused_items])
    paused = [
        _paused_run(item, found, runs_dir, calls.entries.get(item.run_id))
        for item in paused_items
    ]
    other = [_open_run(item, found) for item in open_items if not item.is_paused]
    completed = [
        CompletedRun(run_id=item.run_id, status=item.status)
        for item in listed
        if item.is_completed
    ]
    shown = {item.run_id for item in listed}
    absent = [
        run_id
        for run_id in open_run_ids
        if run_id not in shown and not run_file_exists(runs_dir, run_id)
    ]
    return build_runs_document(
        paused=paused,
        other_open=other,
        completed=completed,
        call_problems=tuple(dict.fromkeys(calls.problems)),
        absent_runs=absent,
    )


def _checkpoint_of(checkpoint: ListedCheckpoint | None) -> RunCheckpoint | None:
    if checkpoint is None:
        return None
    return RunCheckpoint(
        kind=checkpoint.kind,
        paused_at=checkpoint.paused_at,
        question=checkpoint.question,
    )


def _open_run(item: ListedRun, found: Mapping[Path, RunLookup]) -> OpenRun:
    directory = item.working_directory
    lookup = (
        RunLookup(kind=LookupKind.NO_DIRECTORY)
        if directory is None
        else found[directory]
    )
    return OpenRun(
        run_id=item.run_id,
        pipeline=item.pipeline,
        status=item.status,
        working_directory=None if directory is None else str(directory),
        checkpoint=_checkpoint_of(item.checkpoint),
        lookup=lookup,
    )


def _paused_run(
    item: ListedRun,
    found: Mapping[Path, RunLookup],
    runs_dir: Path,
    last: CallEntry | None,
) -> OpenRun:
    """The run with its run file's facts (or why not) and its newest calls-log line."""
    base = _open_run(item, found)
    read = read_run_facts(runs_dir, item.run_id)
    call = None if last is None else _call_line(last)
    if isinstance(read, RunFileProblem):
        return base.model_copy(
            update={"run_file_problem": read.reason, "last_call": call}
        )
    return base.model_copy(update={"run_file": _facts_of(read), "last_call": call})


def _facts_of(facts: RunFacts) -> RunFileFacts:
    directory = facts.working_directory
    return RunFileFacts(
        params=dict(facts.params),
        execution_mode=facts.execution_mode.value,
        working_directory=None if directory is None else str(directory),
    )


def _call_line(entry: CallEntry) -> CallLine:
    return CallLine(
        at=entry.at,
        directory=entry.directory,
        outcome=entry.outcome,
        reason=entry.reason,
        error=entry.error,
        detail=entry.detail,
    )
