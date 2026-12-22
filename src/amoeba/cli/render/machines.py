"""Machines in the text of ``status`` (slice 263, D12; slice 269, D2, D4): the **Runs
on other machines** section, and how a door version other than the hub's is shown.

Another machine's runs are shown as that machine last reported them, in a table with
the age of the report. A session or machine on another door version has ``behind`` or
``ahead`` in its Version cell, and the lines under the table say what to do. Neither is
something the PM must answer, so neither sets a notice or changes ``Nothing needs
you.``
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Final

from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.table import Cell, table
from amoeba.cli.render.text import EVERY_PROGRAM, how_long, indented, section_title
from amoeba.operations.list_registry import MachinesView
from amoeba.operations.status_machine_models import MachineEntry, MachineRunLine
from amoeba.operations.status_machines import is_ahead_of_hub
from amoeba.operations.status_models import SessionEntry, StatusResult
from amoeba.wire.protocol import UPGRADE_COMMAND, UPGRADE_THE_HUB

#: Machines and their runs are not a program's, so they are every program's (269 D3).
RUNS_ON_OTHER_MACHINES: Final = section_title("Runs on other machines", EVERY_PROGRAM)
MACHINE_HEADERS: Final = (
    "Machine",
    "Version",
    "Reported",
    "Run",
    "Pipeline",
    "Status",
    "Directory",
)
#: The Reported cell of a machine that has sent no run list.
NEVER_REPORTED: Final = "never"
RUNS_UNREADABLE: Final = "runs unreadable"
#: The ``list machines`` table (every machine, the calling one marked).
MACHINES_TITLE: Final = section_title("Machines", EVERY_PROGRAM)
MACHINES_HEADERS: Final = ("Machine", "Version", "Last call")
THIS_MACHINE: Final = "(this one)"
NEVER_CALLED: Final = "never"
#: The run cells of a machine with no runs: each empty, so each prints the empty mark.
_NO_RUN_CELLS: Final = ("", "", "", "")
#: What to do when a session, or only a machine, is behind. The command follows each,
#: last on its line so it can be selected to the end.
RESTART_SESSIONS_ADVICE: Final = "Upgrade, then restart the sessions marked"
UPGRADE_MACHINES_ADVICE: Final = "Upgrade the machines marked"
UPGRADE_HUB_NOTE: Final = (
    f"A version marked ahead means {UPGRADE_THE_HUB[0].lower()}{UPGRADE_THE_HUB[1:]}."
)


class VersionMark(StrEnum):
    """How a door version differs from the hub's."""

    BEHIND = "behind"
    AHEAD = "ahead"


def version_mark(
    door_version: int | None, differs: bool | None, hub_door_version: int | None
) -> VersionMark | None:
    """The mark for a session or machine; ``differs`` is its entry's ``behind``, true
    for any door version other than the hub's. With no hub version there is nothing to
    compare against, so there is no mark."""
    if not differs or hub_door_version is None:
        return None
    if is_ahead_of_hub(door_version, hub_door_version):
        return VersionMark.AHEAD
    return VersionMark.BEHIND


def version_cell(client_version: str | None, mark: VersionMark | None) -> Cell:
    """The Version cell: the client version, with its mark in the attention tone."""
    text = " ".join(part for part in (client_version, mark) if part)
    return Cell(text, None if mark is None else Tone.ATTENTION)


def upgrade_lines(result: StatusResult) -> list[str]:
    """The lines under the last table with a marked version (269 D4), or nothing."""
    hub = result.hub_door_version
    if hub is None:
        return []  # no row is marked without the hub's version
    sessions = {
        version_mark(entry.door_version, entry.behind, hub)
        for entry in _sessions(result)
    }
    machines = {
        version_mark(entry.door_version, entry.behind, hub)
        for entry in other_machines(result)
    }
    return advice_lines(hub, sessions, machines)


def advice_lines(
    hub: int, sessions: set[VersionMark | None], machines: set[VersionMark | None]
) -> list[str]:
    """The lines under a table, saying what to do about the marks shown on sessions
    and on machines."""
    lines: list[str] = []
    if VersionMark.BEHIND in sessions:
        lines.append(_behind_line(hub, RESTART_SESSIONS_ADVICE))
    elif VersionMark.BEHIND in machines:
        lines.append(_behind_line(hub, UPGRADE_MACHINES_ADVICE))
    if VersionMark.AHEAD in sessions | machines:
        lines.append(indented(UPGRADE_HUB_NOTE))
    return lines


def render_machines(view: MachinesView, *, now: datetime, paint: Painter) -> str:
    """``list machines``: name, version and last call of each."""
    hub = view.hub_door_version
    marks = {
        line.name: version_mark(line.door_version, line.behind, hub)
        for line in view.machines
    }
    rows: list[list[str | Cell]] = [
        [
            f"{line.name} {THIS_MACHINE}" if line.calling else line.name,
            version_cell(line.client_version, marks[line.name]),
            NEVER_CALLED
            if line.last_called_at is None
            else f"{how_long(line.last_called_at, now)} ago",
        ]
        for line in view.machines
    ]
    lines = table(MACHINES_HEADERS, rows, paint).lines
    return "\n".join(
        [MACHINES_TITLE, *lines, *advice_lines(hub, set(), set(marks.values()))]
    )


def _behind_line(hub_door_version: int, advice: str) -> str:
    return indented(
        f"Behind the hub's door {hub_door_version}. {advice}: {UPGRADE_COMMAND}"
    )


def _sessions(result: StatusResult) -> list[SessionEntry]:
    return [
        session
        for program in result.programs
        for member in program.members
        for session in member.sessions
    ]


def other_machines(result: StatusResult) -> list[MachineEntry]:
    """Every machine but the one that made the call."""
    return [machine for machine in result.machines if not machine.calling]


def runs_on_other_machines_section(
    result: StatusResult, now: datetime, paint: Painter
) -> list[str]:
    """One row per run another machine reported, or one for a machine with none, then
    a line for each machine whose report cannot be read."""
    machines = other_machines(result)
    if not machines:
        return []
    hub = result.hub_door_version
    rows = [row for machine in machines for row in _machine_rows(machine, hub, now)]
    problems = [
        indented(f"{machine.name}: {RUNS_UNREADABLE}: {machine.runs_problem}")
        for machine in machines
        if machine.runs_problem is not None
    ]
    lines = table(MACHINE_HEADERS, rows, paint).lines
    return [RUNS_ON_OTHER_MACHINES, *lines, *problems]


def _machine_rows(
    machine: MachineEntry, hub_door_version: int | None, now: datetime
) -> list[list[str | Cell]]:
    mark = version_mark(machine.door_version, machine.behind, hub_door_version)
    reported = (
        NEVER_REPORTED
        if machine.runs_reported_at is None
        else f"{how_long(machine.runs_reported_at, now)} ago"
    )
    first: list[str | Cell] = [
        machine.name,
        version_cell(machine.client_version, mark),
        reported,
    ]
    if not machine.runs:
        # The machine is still shown, with when it reported.
        return [[*first, *_NO_RUN_CELLS]]
    return [[*first, *_run_cells(run)] for run in machine.runs]


def _run_cells(run: MachineRunLine) -> tuple[str, str, str, str]:
    """Run, Pipeline, Status and Directory, which is that machine's and so whole."""
    return (run.run_id, run.pipeline, run.status, run.directory or "")
