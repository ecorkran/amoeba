"""The **Live sessions** section of ``status`` (slice 241, D8; slice 269, D2).

One row per live ``amoeba-mcp`` session: its member, client, machine, how long it has
served, how long since its last beat, whether push is confirmed, so the PM can see
which sessions hold off waking, its version and its directory. Left out when no member
has one. Sessions are not other agents' text and wait on nobody: they set no
notice and do not change ``Nothing needs you.``

A directory on the calling machine is written from ``~``; another machine's is whole.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.cli.render.machines import advice_lines, version_cell, version_mark
from amoeba.cli.render.scope import PlacedMember, StatusScope
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.table import OPEN_MARK, YES_MARK, Cell, short_path, table
from amoeba.cli.render.text import EVERY_PROGRAM, how_long, section_title
from amoeba.operations.list_sessions import SessionsView
from amoeba.operations.status_models import SessionEntry, StatusResult

LIVE_SESSIONS: Final = "Live sessions"
#: The columns after the member's (and its program's).
SESSION_HEADERS: Final = (
    "Client",
    "Machine",
    "Up",
    "Last beat",
    "Push",
    "Version",
    "Directory",
)
#: ``list sessions``: every program's sessions, with the member's programs in a column.
LIST_SESSIONS_TITLE: Final = section_title(LIVE_SESSIONS, EVERY_PROGRAM)
LIST_SESSIONS_HEADERS: Final = ("Member", "Programs", *SESSION_HEADERS)
NO_LIVE_SESSIONS: Final = "No live sessions."
PUSH_CONFIRMED: Final = f"{YES_MARK} confirmed"
PUSH_UNCONFIRMED: Final = f"{OPEN_MARK} unconfirmed"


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
    """The columns from Client to Version."""
    push = (
        Cell(PUSH_UNCONFIRMED)
        if entry.push_confirmed_at is None
        else Cell(PUSH_CONFIRMED, Tone.OK)
    )
    mark = version_mark(entry.door_version, entry.behind, hub_door_version)
    return [
        entry.client,
        entry.machine,
        how_long(entry.started_at, now),
        f"{how_long(entry.heartbeat_at, now)} ago",
        push,
        version_cell(entry.client_version, mark),
    ]


def render_sessions(view: SessionsView, *, now: datetime, paint: Painter) -> str:
    """``list sessions``: the **Live sessions** table with a Programs column. Every
    directory is whole: the same text for every caller, so none is shortened."""
    if not view.sessions:
        return NO_LIVE_SESSIONS + "\n"
    hub = view.hub_door_version
    rows = [
        [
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
