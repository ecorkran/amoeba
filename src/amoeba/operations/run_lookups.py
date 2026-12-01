"""The gather's ``cf get`` of each run directory, on its thread pool (slice 261, D11;
slice 269, D7). Client-part code, so the hub never imports it.

One call per distinct directory, all sharing :data:`RUNS_GATHER_SECONDS` from the moment
they are submitted. Once that is spent, a lookup not yet started is recorded as failed
and says so, so a paused run there shows as unplaced, as a failed lookup does.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import Executor
from pathlib import Path
from typing import Final

from amoeba.operations.runs_document import LookupKind, RunLookup
from amoeba.upstream.context_forge.cli_call import CfCallFailed, CfRun
from amoeba.upstream.context_forge.project_of import (
    CFProject,
    CFProjectNotFound,
    project_of,
)

#: Shared by every run directory's ``cf get`` (the listing has its own timeout).
RUNS_GATHER_SECONDS: Final = 60.0


def lookup_of(outcome: CFProject | CFProjectNotFound | CfCallFailed) -> RunLookup:
    """What ``cf`` said about a directory, as the runs document records it."""
    if isinstance(outcome, CFProject):
        return RunLookup(kind=LookupKind.PROJECT, project_id=outcome.id)
    if isinstance(outcome, CFProjectNotFound):
        return RunLookup(kind=LookupKind.NOT_A_PROJECT, detail=outcome.message)
    return RunLookup(kind=LookupKind.FAILED, detail=outcome.detail)


def look_up(
    directories: Iterable[Path],
    *,
    pool: Executor,
    run: CfRun,
    clock: Callable[[], float],
    known: Mapping[Path, RunLookup],
) -> dict[Path, RunLookup]:
    """The lookup of each of ``directories``, submitted to ``pool`` in the order given.

    A directory in ``known`` keeps that answer and one that is gone is recorded as
    missing; neither makes a ``cf`` call. ``clock`` is a monotonic clock in seconds.
    """
    started = clock()

    def one(directory: Path) -> RunLookup:
        if clock() - started >= RUNS_GATHER_SECONDS:
            return _ran_out()
        return lookup_of(project_of(directory=directory, run=run))

    found: dict[Path, RunLookup] = {}
    wanted: list[Path] = []
    for directory in dict.fromkeys(directories):
        if not directory.exists():
            found[directory] = RunLookup(kind=LookupKind.DIRECTORY_MISSING)
        elif directory in known:
            found[directory] = known[directory]
        else:
            wanted.append(directory)
    submitted = {directory: pool.submit(one, directory) for directory in wanted}
    found.update((directory, call.result()) for directory, call in submitted.items())
    return found


def _ran_out() -> RunLookup:
    return RunLookup(
        kind=LookupKind.FAILED,
        detail=(
            f"the {RUNS_GATHER_SECONDS:g} s allowed for looking up run "
            "directories ran out before this one"
        ),
    )
