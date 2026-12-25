"""The run sections of ``status`` that ``--all`` prints as tables (slice 269, D2, D6):
**Unplaced runs** and **Other runs**. Pure: no I/O.

By default an unplaced run whose lookup failed keeps its own lines, with the command to
run again, the runs Amoeba has no record of are one count, as nothing can be done about
them, and **Other runs** is left out. ``--all`` lists every run of both.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from amoeba.cli.render.commands import CUT_TEXT_NOTE
from amoeba.cli.render.scope import StatusScope
from amoeba.cli.render.style import Painter
from amoeba.cli.render.table import table
from amoeba.cli.render.text import SEPARATOR, command_line, indented, prose_line
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.shown_commands import status_command
from amoeba.operations.status_models import (
    RunEntry,
    UnplacedReason,
    UnplacedRunEntry,
)
from amoeba.operations.status_runs import HANDLED_BY_HANDLE_PAUSE

OTHER_RUNS: Final = "Other runs"
#: Unplaced runs are the calling machine's, whatever programs are asked for.
UNPLACED_RUNS: Final = "Unplaced runs: this machine"
UNPLACED_HEADERS: Final = ("Run", "Status", "Reason", "Detail")
#: The columns after the member's (and its program's).
OTHER_RUN_HEADERS: Final = ("Run", "Pipeline", "Status", "Pause")
#: The count line for the runs Amoeba has no record of, in the default view.
NO_RECORD_COUNT_TEXT: Final = (
    "Amoeba has no record of; each leaves when Squadron stops listing it"
)
CLEARS_ON_LOOKUP: Final = "clears once `cf` answers; run this again:"
#: Under the ``--all`` table, how each kind of run leaves it.
LOOKUP_FAILED_NOTE: Final = f"{UnplacedReason.LOOKUP_FAILED}: {CLEARS_ON_LOOKUP}"
NO_RECORD_NOTE: Final = (
    f"{UnplacedReason.NO_DIRECTORY}, {UnplacedReason.DIRECTORY_MISSING}: "
    "no Amoeba record; leaves when Squadron stops listing it"
)


def unplaced_section(
    runs: Sequence[UnplacedRunEntry], *, expand: bool, paint: Painter
) -> list[str]:
    """The section, or nothing when every paused run was placed. ``expand`` (``--all``)
    lists each run in a table."""
    if not runs:
        return []
    lines = _unplaced_table(runs, paint) if expand else _unplaced_summary(runs)
    return [UNPLACED_RUNS, *lines]


def _unplaced_summary(runs: Sequence[UnplacedRunEntry]) -> list[str]:
    """Each failed lookup on its own lines, then the other runs as one count."""
    failed = [run for run in runs if run.reason is UnplacedReason.LOOKUP_FAILED]
    lines = [line for run in failed for line in _failed_lookup(run)]
    no_record = len(runs) - len(failed)
    if no_record:
        noun = "run" if no_record == 1 else "runs"
        lines.append(indented(f"{no_record} {noun} {NO_RECORD_COUNT_TEXT}"))
        lines.append(indented("to see each one:", 2))
        lines.append(command_line(status_command(show_all=True), 3))
    return lines


def _failed_lookup(run: UnplacedRunEntry) -> list[str]:
    lines = [indented(SEPARATOR.join((run.run_id, run.reason.value)))]
    if run.detail:
        lines.append(prose_line(indented("detail: ", 2), run.detail))
    lines.append(indented(CLEARS_ON_LOOKUP, 2))
    lines.append(command_line(status_command(), 3))
    return lines


def _unplaced_table(runs: Sequence[UnplacedRunEntry], paint: Painter) -> list[str]:
    rows = [
        [run.run_id, run.status, run.reason.value, run.detail or ""] for run in runs
    ]
    shown = table(UNPLACED_HEADERS, rows, paint, prose_last=True)
    lines = list(shown.lines)
    if shown.was_cut:
        lines.append(indented(CUT_TEXT_NOTE))
    reasons = {run.reason for run in runs}
    if UnplacedReason.LOOKUP_FAILED in reasons:
        lines.append(indented(LOOKUP_FAILED_NOTE))
        lines.append(command_line(status_command()))
    if reasons - {UnplacedReason.LOOKUP_FAILED}:
        lines.append(indented(NO_RECORD_NOTE))
    return lines


def other_runs_section(scope: StatusScope, paint: Painter) -> list[str]:
    """Every run under a member that is not in **Paused, not handled**."""
    rows = [
        [*scope.member_cells(placed), *_other_run_cells(run)]
        for placed in scope.members
        for run in placed.status.runs
        if not is_unhandled(run)
    ]
    if not rows:
        return []
    headers = [*scope.member_headers(), *OTHER_RUN_HEADERS]
    return [scope.title(OTHER_RUNS), *table(headers, rows, paint).lines]


def _other_run_cells(run: RunEntry) -> list[str]:
    """The columns from Run to Pause."""
    pause = "" if run.pause is None else run.pause.value
    return [run.run_id, run.pipeline, run.status, pause]


def is_unhandled(run: RunEntry) -> bool:
    """Whether ``run`` is paused where ``handle-pause`` acts and nothing has."""
    return isinstance(run.pause, PauseClass) and run.pause in HANDLED_BY_HANDLE_PAUSE
