"""The **Live sessions** section of ``status`` (slice 241, D8; slice 269, D2).

One row per live ``amoeba-mcp`` session: its member, what it last reported and how long
ago (slice 381), its client, machine, how long it has served, how long since its last
beat, whether push is confirmed, so the PM can see which sessions hold off waking, its
version, the line of its report and its directory. Left out when no member has one.
Sessions do not change ``Nothing needs you.``

A directory on the calling machine is written from ``~``; another machine's is whole.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.cli.render.machines import advice_lines, version_cell, version_mark
from amoeba.cli.render.scope import PlacedMember, StatusScope
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.table import (
    EMPTY_MARK,
    OPEN_MARK,
    YES_MARK,
    Cell,
    short_path,
    table,
)
from amoeba.cli.render.text import EVERY_PROGRAM, cut, how_long, section_title
from amoeba.operations.list_sessions import SessionsView
from amoeba.operations.session_models import SHORT_SESSION_ID_CHARS
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.status_models import SessionEntry, StatusResult
from amoeba.store.vocabulary import SessionState

LIVE_SESSIONS: Final = "Live sessions"
#: The columns after the member's (and its program's).
SESSION_HEADERS: Final = (
    "State",
    "Client",
    "Machine",
    "Up",
    "Last beat",
    "Push",
    "Version",
    "Doing",
    "Directory",
)
#: ``list sessions``: every program's sessions, each with the short id ``session``
#: takes and its member's programs.
LIST_SESSIONS_TITLE: Final = section_title(LIVE_SESSIONS, EVERY_PROGRAM)
LIST_SESSIONS_HEADERS: Final = ("Session", "Member", "Programs", *SESSION_HEADERS)
NO_LIVE_SESSIONS: Final = "No live sessions."
PUSH_CONFIRMED: Final = f"{YES_MARK} confirmed"
PUSH_UNCONFIRMED: Final = f"{OPEN_MARK} unconfirmed"


#: The words a report's state reads as, before its age.
STATE_WORDS: Final = {
    SessionState.WAITING: "waiting on you",
    SessionState.WORKING: "working",
    SessionState.IDLE: "idle",
}
#: A ``working`` report past the silent limit.
SILENT_WORD: Final = "silent"
NO_REPORT: Final = "no report"
#: The most of a report's line the table shows; ``-j`` has it whole.
DOING_COLUMNS: Final = 40


def sessions_section(
    result: StatusResult,
    scope: StatusScope,
    *,
    now: datetime,
    home: Path,
    paint: Painter,
) -> list[str]:
    """The section, or nothing when no member has a live session."""
    calling = {machine.name for machine in result.machines if machine.calling}
    rows = [
        [
            *scope.member_cells(placed),
            *session_cells(entry, result.hub_door_version, now),
            short_path(entry.directory, home)
            if entry.machine in calling
            else entry.directory,
        ]
        for placed, entry in _sessions(scope)
    ]
    if not rows:
        return []
    headers = [*scope.member_headers(), *SESSION_HEADERS]
    return [scope.title(LIVE_SESSIONS), *table(headers, rows, paint).lines]


def _sessions(scope: StatusScope) -> list[tuple[PlacedMember, SessionEntry]]:
    return [
        (placed, entry) for placed in scope.members for entry in placed.status.sessions
    ]


def session_cells(
    entry: SessionEntry, hub_door_version: int | None, now: datetime
) -> list[str | Cell]:
    """The columns from State to Doing."""
    push = (
        Cell(PUSH_UNCONFIRMED)
        if entry.push_confirmed_at is None
        else Cell(PUSH_CONFIRMED, Tone.OK)
    )
    mark = version_mark(entry.door_version, entry.behind, hub_door_version)
    return [
        state_cell(entry.report, now),
        entry.client,
        entry.machine,
        how_long(entry.started_at, now),
        f"{how_long(entry.heartbeat_at, now)} ago",
        push,
        version_cell(entry.client_version, mark),
        _doing(entry.report),
    ]


def state_cell(report: ReportView | None, now: datetime) -> Cell:
    """The state's words and its age; a session waiting on the PM stands out."""
    if report is None:
        return Cell(NO_REPORT)
    word = SILENT_WORD if report.silent else STATE_WORDS[report.state]
    tone = Tone.ATTENTION if report.state is SessionState.WAITING else None
    return Cell(f"{word} {how_long(report.reported_at, now)}", tone)


def _doing(report: ReportView | None) -> str:
    if report is None or report.line is None:
        return EMPTY_MARK
    return cut(report.line, DOING_COLUMNS)


def render_sessions(view: SessionsView, *, now: datetime, paint: Painter) -> str:
    """``list sessions``: the **Live sessions** table with a Session and a Programs
    column. Every directory is whole: the same text for every caller, so none is
    shortened."""
    if not view.sessions:
        return NO_LIVE_SESSIONS + "\n"
    hub = view.hub_door_version
    rows = [
        [
            row.session_id[:SHORT_SESSION_ID_CHARS],
            row.member_name,
            ", ".join(row.programs),
            *session_cells(row, hub, now),
            row.directory,
        ]
        for row in view.sessions
    ]
    marks = {version_mark(row.door_version, row.behind, hub) for row in view.sessions}
    lines = table(LIST_SESSIONS_HEADERS, rows, paint).lines
    shown = [LIST_SESSIONS_TITLE, *lines, *advice_lines(hub, marks, set())]
    return "\n".join(shown) + "\n"
