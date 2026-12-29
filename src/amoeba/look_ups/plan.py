"""The look-up on Context Forge's plan (slice 322, D2)."""

from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path

from amoeba.look_ups import programs
from amoeba.look_ups.models import Found, LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.programs import checkout, require_live
from amoeba.look_ups.words import counted
from amoeba.upstream.context_forge.plan import (
    CFErrorDocument,
    CFInitiative,
    CFSliceEntry,
    CFTaskCount,
)
from amoeba.upstream.context_forge.plan_read import (
    read_initiatives,
    read_slice_list,
    read_task_counts,
)
from amoeba.upstream.context_forge.target_read import ReadFailure

#: For an entry to which ``cf`` gives no status.
_NO_STATUS = "of no status"


def plan(
    sources: LookUpSources, repo: LookUpRepo | None, *, initiative: int | None = None
) -> Found:
    """The project's initiatives, or the slices of one with their tasks."""
    require_live(sources)
    root = checkout(repo)
    if repo is None or repo.project_id is None:
        raise NotKnown("Context Forge has no project for this repo")
    if initiative is None:
        return _initiatives(root, repo.project_id)
    return _slices(root, repo.project_id, initiative)


def _initiatives(root: Path, project_id: str) -> Found:
    seconds = programs.PROGRAM_SECONDS
    read = read_initiatives(root, project_id, subprocess.run, seconds)
    if isinstance(read, ReadFailure):
        raise NotKnown("`cf` could not list the initiatives")
    if not read:
        return Found("The project has no initiative.", "it has no initiative")
    lines = [f"{one.index} {one.name}: {_status(one)}" for one in read]
    fact = f"{counted(len(read), 'initiative')}: {_tally(read)}"
    return Found("\n".join(lines), fact)


def _slices(root: Path, project_id: str, initiative: int) -> Found:
    seconds = programs.PROGRAM_SECONDS
    read = read_slice_list(root, project_id, initiative, subprocess.run, seconds)
    if isinstance(read, ReadFailure):
        raise NotKnown("`cf` could not list the slices")
    if isinstance(read, CFErrorDocument):
        # `cf` gives every error one code, so only its list of the initiatives says
        # whether this one is there and merely has no plan.
        known = read_initiatives(root, project_id, subprocess.run, seconds)
        if isinstance(known, ReadFailure):
            raise NotKnown("`cf` could not list the slices")
        if all(one.index != initiative for one in known):
            return Found(
                f"There is no initiative {initiative}.", "there is no such initiative"
            )
        return Found(
            f"Initiative {initiative} has no slice plan.", "it has no slice plan"
        )
    if not read.entries:
        return Found(f"The plan of {initiative} has no slice.", "its plan has no slice")
    tasks = read_task_counts(root, project_id, initiative, subprocess.run, seconds)
    known_tasks = not isinstance(tasks, ReadFailure)
    counts = {one.index: one for one in tasks} if known_tasks else {}
    lines = [
        f"{one.index} {one.name}: {_status(one)}"
        + (f"; {_tasks(counts.get(one.index))}" if known_tasks else "")
        for one in read.entries
    ]
    if not known_tasks:
        lines.insert(0, "How many tasks are done is not known: `cf` could not say.\n")
    fact = f"{counted(len(read.entries), 'slice')} of {initiative}: "
    return Found("\n".join(lines), fact + _tally(read.entries), known=known_tasks)


def _status(one: CFInitiative | CFSliceEntry) -> str:
    return one.status.replace("_", " ") if one.status else _NO_STATUS


def _tasks(count: CFTaskCount | None) -> str:
    if count is None:
        return "no tasks"
    return f"{count.completed} of {counted(count.total, 'task')} done"


def _tally(entries: list[CFInitiative] | tuple[CFSliceEntry, ...]) -> str:
    counts = Counter(_status(one) for one in entries)
    return ", ".join(f"{count} {status}" for status, count in counts.items())
