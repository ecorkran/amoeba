"""Live sessions in the text of ``status`` (slice 241, D8; slice 269, D2, D4)."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from amoeba.cli.render.machines import (
    RESTART_SESSIONS_ADVICE,
    UPGRADE_HUB_NOTE,
    VersionMark,
)
from amoeba.cli.render.needs_you import NOTHING_NEEDS_YOU
from amoeba.cli.render.sessions import (
    DOING_COLUMNS,
    LIVE_SESSIONS,
    NO_REPORT,
    PUSH_CONFIRMED,
    PUSH_UNCONFIRMED,
)
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.table import EMPTY_MARK
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.status_machine_models import MachineEntry
from amoeba.operations.status_models import (
    MemberStatus,
    ProgramStatus,
    SessionEntry,
    StatusOutcome,
    StatusResult,
)
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.protocol import UPGRADE_COMMAND

NOW = datetime(2026, 11, 16, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")
HUB = 5
CORE = MemberName(id="id-core", name="core")
LINT = MemberName(id="id-lint", name="lint")
HERE = "alpha"
CHECKOUT = "/home/pm/repos/core"
UPGRADE_LINE = (
    f"  Behind the hub's door {HUB}. {RESTART_SESSIONS_ADVICE}: {UPGRADE_COMMAND}"
)


def _session(
    *,
    confirmed: bool = False,
    directory: str = CHECKOUT,
    machine: str = HERE,
    door: int = HUB,
    report: ReportView | None = None,
) -> SessionEntry:
    return SessionEntry(
        client="claude-code",
        machine=machine,
        client_version="0.2.14",
        door_version=door,
        behind=door != HUB,
        directory=directory,
        started_at=NOW - timedelta(hours=2, minutes=5),
        heartbeat_at=NOW - timedelta(minutes=1),
        push_confirmed_at=NOW - timedelta(minutes=30) if confirmed else None,
        report=report,
    )


def _report(
    state: SessionState,
    minutes: int,
    line: str | None = None,
    *,
    silent: bool = False,
) -> ReportView:
    return ReportView(
        state=state,
        line=line,
        reported_at=NOW - timedelta(minutes=minutes),
        source=ReportSource.HOOK,
        silent=silent,
    )


def _result(
    *members: tuple[MemberName, tuple[SessionEntry, ...]],
    programs: tuple[str, ...] = (),
) -> StatusResult:
    """``members`` in program ``trading``, ``programs`` empty beside it, from a call
    made on :data:`HERE`."""
    statuses = tuple(
        MemberStatus(member=name, runs=(), waiting_on_pm=(), sessions=sessions)
        for name, sessions in members
    )
    calling = MachineEntry(
        name=HERE,
        last_called_at=NOW,
        client_version="0.2.14",
        door_version=HUB,
        behind=False,
        calling=True,
    )
    return StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=(
            ProgramStatus(program="trading", members=statuses),
            *(ProgramStatus(program=name, members=()) for name in programs),
        ),
        machines=(calling,),
        hub_door_version=HUB,
    )


def _text(*members: tuple[MemberName, tuple[SessionEntry, ...]]) -> str:
    return render_waiting(_result(*members), now=NOW, home=HOME)


def _section(text: str, title: str = f"{LIVE_SESSIONS}: program trading") -> list[str]:
    """The lines under ``title``, up to the next blank line."""
    lines = text.rstrip("\n").splitlines()
    start = lines.index(title)
    end = next(
        (index for index in range(start, len(lines)) if lines[index] == ""),
        len(lines),
    )
    return lines[start + 1 : end]


def _cells(line: str) -> list[str]:
    return re.split(r" {2,}", line.strip())


def test_each_session_is_a_row_naming_its_member() -> None:
    text = _text((CORE, (_session(confirmed=True),)), (LINT, (_session(),)))

    header, _rule, core, lint = _section(text)
    assert _cells(header) == [
        "Member",
        "State",
        "Client",
        "Machine",
        "Up",
        "Last beat",
        "Push",
        "Version",
        "Doing",
        "Directory",
    ]
    assert _cells(core) == [
        "core",
        NO_REPORT,
        "claude-code",
        HERE,
        "2h 5m",
        "1m ago",
        PUSH_CONFIRMED,
        "0.2.14",
        EMPTY_MARK,
        "~/repos/core",
    ]
    assert _cells(lint)[0] == "lint"
    assert PUSH_UNCONFIRMED in lint
    assert "Behind the hub" not in text


def test_a_directory_on_another_machine_is_whole() -> None:
    text = _text((CORE, (_session(machine="beta"),)))

    assert _section(text)[-1].endswith(f"  {CHECKOUT}")


def test_a_member_with_no_sessions_has_no_row_and_none_means_no_section() -> None:
    some = _text((CORE, (_session(),)), (LINT, ()))
    none = _text((CORE, ()), (LINT, ()))

    section = "\n".join(_section(some))
    assert "core" in section and "lint" not in section
    assert LIVE_SESSIONS not in none


def test_nothing_needs_you_still_prints_with_only_sessions_present() -> None:
    text = _text((CORE, (_session(confirmed=True),)))

    assert text.splitlines()[0] == NOTHING_NEEDS_YOU
    assert LIVE_SESSIONS in text


def test_a_session_behind_is_marked_and_told_to_upgrade_and_restart() -> None:
    text = _text((CORE, (_session(door=HUB - 1), _session())))

    _header, _rule, behind, current, line = _section(text)
    assert f"0.2.14 {VersionMark.BEHIND}" in behind
    assert VersionMark.BEHIND not in current
    assert line == UPGRADE_LINE
    assert UPGRADE_HUB_NOTE not in text


def test_a_session_ahead_says_to_upgrade_the_hub_and_gives_no_command() -> None:
    text = _text((CORE, (_session(door=HUB + 1),)))

    _header, _rule, row, note = _section(text)
    assert f"0.2.14 {VersionMark.AHEAD}" in row
    assert note.strip() == UPGRADE_HUB_NOTE
    assert UPGRADE_COMMAND not in text


def test_sessions_behind_and_ahead_get_both_lines() -> None:
    text = _text((CORE, (_session(door=HUB - 1), _session(door=HUB + 1))))

    *_, behind, ahead = _section(text)
    assert behind == UPGRADE_LINE
    assert ahead.strip() == UPGRADE_HUB_NOTE


def test_two_programs_in_scope_add_a_program_column() -> None:
    result = _result((CORE, (_session(),)), programs=("empty",))

    text = render_waiting(result, now=NOW, home=HOME)

    header, _rule, row = _section(text, f"{LIVE_SESSIONS}: every program")
    assert _cells(header)[:4] == ["Member", "Program", "State", "Client"]
    assert _cells(row)[:4] == ["core", "trading", NO_REPORT, "claude-code"]


def test_confirmed_push_and_marks_are_colored_and_the_text_is_unchanged() -> None:
    result = _result((CORE, (_session(confirmed=True, door=HUB - 1),)))
    paint = Painter(enabled=True)

    painted = render_waiting(result, now=NOW, home=HOME, paint=paint)
    plain = render_waiting(result, now=NOW, home=HOME)

    assert paint(PUSH_CONFIRMED, Tone.OK) in painted
    assert paint(f"0.2.14 {VersionMark.BEHIND}", Tone.ATTENTION) in painted
    assert re.sub(r"\x1b\[[0-9;]*m", "", painted) == plain


@pytest.mark.parametrize(
    ("report", "state"),
    [
        (_report(SessionState.WAITING, 4, "Merge now?"), "waiting on you 4m"),
        (_report(SessionState.WORKING, 12, "Reading the plan"), "working 12m"),
        (_report(SessionState.WORKING, 125, silent=True), "silent 2h 5m"),
        (_report(SessionState.IDLE, 60, "Done."), "idle 1h 0m"),
        (None, "no report"),
    ],
)
def test_each_of_the_five_states_is_in_words(
    report: ReportView | None, state: str
) -> None:
    *_, row = _section(_text((CORE, (_session(report=report),))))

    cells = _cells(row)
    assert cells[1] == state
    line = None if report is None else report.line
    assert cells[-2] == (EMPTY_MARK if line is None else line)


def test_a_long_line_is_cut_and_markup_is_text() -> None:
    line = "[bold]<b>Pick</b>[/bold] one of the three ways to store the report"
    waiting = _report(SessionState.WAITING, 1, line)

    *_, row = _section(_text((CORE, (_session(report=waiting),))))

    doing = _cells(row)[-2]
    assert doing.startswith("[bold]<b>Pick</b>[/bold] one")
    assert doing.endswith("…") and len(doing) <= DOING_COLUMNS


def test_a_waiting_session_stands_out() -> None:
    session = _session(report=_report(SessionState.WAITING, 4))
    paint = Painter(enabled=True)

    painted = render_waiting(
        _result((CORE, (session,))), now=NOW, home=HOME, paint=paint
    )

    assert paint("waiting on you 4m", Tone.ATTENTION) in painted
