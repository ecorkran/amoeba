"""**Other runs**, the section of ``status`` that ``--all`` adds as a table (slice 269,
D2, D6): every run that **Needs you** has no entry for (383, D3). Pure: no I/O.
"""

from __future__ import annotations

from typing import Final

from amoeba.cli.render.scope import StatusScope
from amoeba.cli.render.style import Painter
from amoeba.cli.render.table import table
from amoeba.operations.status_models import RunEntry, StatusResult, UnplacedRunEntry

OTHER_RUNS: Final = "Other runs"
#: The columns after the member's (and its program's).
OTHER_RUN_HEADERS: Final = ("Run", "Pipeline", "Status", "Pause")


def other_runs_section(
    result: StatusResult, scope: StatusScope, paint: Painter
) -> list[str]:
    """Every run with no entry: a member's, then each no member was found for."""
    entered = {entry.run.run_id for entry in result.needs_you if entry.run is not None}
    rows = [
        [*scope.member_cells(placed), *_run_cells(run)]
        for placed in scope.members
        for run in placed.status.runs
        if run.run_id not in entered
    ]
    no_member = [""] * len(scope.member_headers())
    rows += [
        [*no_member, *_unplaced_cells(run)]
        for run in result.unplaced_runs
        if run.run_id not in entered
    ]
    if not rows:
        return []
    headers = [*scope.member_headers(), *OTHER_RUN_HEADERS]
    return [scope.title(OTHER_RUNS), *table(headers, rows, paint).lines]


def _run_cells(run: RunEntry) -> list[str]:
    """The columns from Run to Pause."""
    pause = "" if run.pause is None else run.pause.value
    return [run.run_id, run.pipeline, run.status, pause]


def _unplaced_cells(run: UnplacedRunEntry) -> list[str]:
    """The same columns; why it has no member stands for its pause."""
    return [run.run_id, "", run.status, run.reason.value]
