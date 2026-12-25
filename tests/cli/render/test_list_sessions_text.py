"""The text of ``list sessions`` (slice 380, D7): ``status``'s Live sessions table with
a Programs column, whole directories, and the upgrade advice under a marked version."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from amoeba.cli.render.machines import RESTART_SESSIONS_ADVICE, UPGRADE_HUB_NOTE
from amoeba.cli.render.sessions import (
    LIST_SESSIONS_HEADERS,
    LIST_SESSIONS_TITLE,
    NO_LIVE_SESSIONS,
    SESSION_HEADERS,
    render_sessions,
)
from amoeba.cli.render.style import PLAIN
from amoeba.operations.list_sessions import SessionRow, SessionsView
from amoeba.operations.session_models import SHORT_SESSION_ID_CHARS
from amoeba.wire.protocol import UPGRADE_COMMAND

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
HUB = 7
LONG_DIRECTORY = "/Users/someone/source/repos/a/very/long/directory/of/a/checkout"


def _row(
    member: str,
    *,
    programs: tuple[str, ...] = ("trading",),
    door: int = HUB,
    **more: object,
) -> SessionRow:
    fields: dict[str, object] = {
        "client": "claude-code",
        "directory": LONG_DIRECTORY,
        "started_at": NOW - timedelta(hours=2),
        "heartbeat_at": NOW - timedelta(seconds=5),
        "push_confirmed_at": NOW,
        "machine": "alpha",
        "client_version": "0.5.0",
        "door_version": door,
        "behind": door != HUB,
        "report": None,
        "session_id": f"session-{member}",
        "member_id": f"id-{member}",
        "member_name": member,
        "programs": programs,
    }
    return SessionRow.model_validate({**fields, **more})


def _text(*rows: SessionRow) -> str:
    view = SessionsView(hub_door_version=HUB, sessions=rows)
    return render_sessions(view, now=NOW, paint=PLAIN)


def test_the_headers_are_the_id_member_and_programs_then_the_shared_columns() -> None:
    assert LIST_SESSIONS_HEADERS == (
        "Session",
        "Member",
        "Programs",
        *SESSION_HEADERS,
    )


def test_the_first_column_is_the_short_id_the_session_command_takes() -> None:
    session_id = "0123456789abcdef" * 2

    row = _text(_row("core", session_id=session_id)).splitlines()[-1]

    assert row.split()[0] == session_id[:SHORT_SESSION_ID_CHARS]


def test_the_table_has_a_programs_column_and_whole_directories() -> None:
    text = _text(_row("core", programs=("tools", "trading")))

    title, header, *rows = text.splitlines()
    row = rows[-1]
    assert title == LIST_SESSIONS_TITLE
    assert header.split()[:3] == ["Session", "Member", "Programs"]
    assert "tools, trading" in row
    assert row.endswith(LONG_DIRECTORY)


def test_a_member_name_holding_markup_is_printed_as_text() -> None:
    name = "[bold red]core[/] <b>x</b>"

    assert name in _text(_row(name))


def test_a_session_on_another_door_version_is_marked_with_its_advice() -> None:
    text = _text(_row("core", door=HUB - 1))

    assert "behind" in text
    assert f"{RESTART_SESSIONS_ADVICE}: {UPGRADE_COMMAND}" in text


def test_a_session_ahead_of_the_hub_says_the_hub_is_the_one_to_upgrade() -> None:
    assert UPGRADE_HUB_NOTE in _text(_row("core", door=HUB + 1))


def test_no_session_says_so() -> None:
    assert _text() == NO_LIVE_SESSIONS + "\n"
