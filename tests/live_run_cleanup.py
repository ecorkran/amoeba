"""Remove the Squadron run records a live test leaves behind (issue #51).

The live tier hands the real ``HOME`` to ``sq`` (see ``live_environment``), so every
pipeline it starts is recorded in the real run folder and stays in ``sq runs list``
after the test's own directory is gone. A run belongs to the test session when it
was started under the session's temporary directory; those are pruned by id, so a
real run is never touched. Amoeba resumes an answered run in a detached ``sq``, which
can still be running (and spending) when the test ends; Squadron will not prune a
live run, so every process naming one of the runs is killed first.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Final

from process_containment import stop_processes_naming

from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem, list_runs
from amoeba.upstream.squadron.run_outcome import SQ_EXECUTABLE

#: ``sq runs prune <run_id>... --yes``: named runs of any state except a live one.
RUNS_PRUNE_ARGUMENTS: Final = ("runs", "prune")
RUNS_PRUNE_CONFIRM_FLAG: Final = "--yes"
SQ_CALL_TIMEOUT_SECONDS: Final = 60.0


class RunCleanupError(RuntimeError):
    """The test's run records could not be listed or removed."""


def runs_under(directory: Path, listing: list[ListedRun]) -> list[str]:
    """The ids of the listed runs started in ``directory`` or anywhere below it."""
    root = directory.resolve()
    return [
        run.run_id
        for run in listing
        if run.working_directory is not None
        and run.working_directory.resolve().is_relative_to(root)
    ]


def prune_runs_under(directory: Path) -> list[str]:
    """Stop and prune every run started under ``directory``; returns the ids removed."""
    listing = list_runs(timeout_seconds=SQ_CALL_TIMEOUT_SECONDS)
    if isinstance(listing, RunListProblem):
        raise RunCleanupError(f"cannot list runs to clean up: {listing.reason}")
    run_ids = runs_under(directory, listing)
    if not run_ids:
        return []
    stop_processes_naming(run_ids)
    command = [SQ_EXECUTABLE, *RUNS_PRUNE_ARGUMENTS, *run_ids, RUNS_PRUNE_CONFIRM_FLAG]
    completed = subprocess.run(  # noqa: S603 - fixed arguments and listed run ids
        command,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=SQ_CALL_TIMEOUT_SECONDS,
        check=False,
    )
    if completed.returncode != 0:
        raise RunCleanupError(
            f"`{' '.join(command)}` exited {completed.returncode}: "
            f"{completed.stderr.strip()} {completed.stdout.strip()}"
        )
    return run_ids
