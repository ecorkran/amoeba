"""The runs document from what a machine read (slice 261, D11; split out in 383).

``operations.run_gather`` lists the runs and looks their directories up; this module
turns the result into the :class:`RunsDocument` that travels, reading each paused run's
run file and the calls log. Client-part code, as ``run_gather`` is.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

from amoeba.operations.calls_log import CallEntry, last_calls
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
)
from amoeba.upstream.bounded_text import cut_to_bound
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from amoeba.upstream.squadron.run_file import (
    RunFacts,
    RunFileProblem,
    read_run_facts,
    run_file_exists,
)
from amoeba.upstream.squadron.run_list import ListedCheckpoint, ListedRun


def machine_document(  # noqa: PLR0913 - what was read, and where the rest is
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
        working_directory=_resolved_text(directory),
        checkpoint=_checkpoint_of(item.checkpoint),
        lookup=lookup,
        stopped_because=_listed_reason(item.checkpoint),
        liveness=item.liveness,
    )


def _listed_reason(checkpoint: ListedCheckpoint | None) -> str | None:
    """The listing's reason, except for a pause that waits on a person: there it is
    only the word ``checkpoint``, and the run file has the reason (383 D2)."""
    if checkpoint is None or checkpoint.reason is None:
        return None
    if checkpoint.kind == CheckpointKind.AWAITS_HUMAN:
        return None
    return cut_to_bound(checkpoint.reason)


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
    update: dict[str, object] = {"run_file": _facts_of(read), "last_call": call}
    if item.checkpoint and item.checkpoint.kind == CheckpointKind.AWAITS_HUMAN:
        update["stopped_because"] = read.stopped_because
    return base.model_copy(update=update)


def _facts_of(facts: RunFacts) -> RunFileFacts:
    directory = facts.working_directory
    return RunFileFacts(
        params=dict(facts.params),
        execution_mode=facts.execution_mode.value,
        working_directory=_resolved_text(directory),
    )


def _resolved_text(directory: Path | None) -> str | None:
    """The directory as the hub is sent it: resolved, as a checkout's and a session's
    are, because the hub compares the text of the three (382, D3). A relative one is
    sent as it is: nothing says which directory it starts from."""
    if directory is None:
        return None
    return str(directory.resolve() if directory.is_absolute() else directory)


def _call_line(entry: CallEntry) -> CallLine:
    return CallLine(
        at=entry.at,
        directory=entry.directory,
        outcome=entry.outcome,
        reason=entry.reason,
        error=entry.error,
        detail=entry.detail,
    )
