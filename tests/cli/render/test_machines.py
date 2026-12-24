"""The Runs on other machines section, the lines about a version other than the hub's,
and a question on another machine (slice 263, 7.3, D12; slice 269, D4)."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

from amoeba.cli.render.machines import (
    MACHINE_HEADERS,
    NEVER_REPORTED,
    RESTART_SESSIONS_ADVICE,
    RUNS_ON_OTHER_MACHINES,
    RUNS_UNREADABLE,
    UPGRADE_HUB_NOTE,
    UPGRADE_MACHINES_ADVICE,
    VersionMark,
)
from amoeba.cli.render.table import EMPTY_MARK
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.runs_document import RunCheckpoint
from amoeba.operations.status_machine_models import MachineEntry, MachineRunLine
from amoeba.operations.status_models import (
    MemberStatus,
    ProgramStatus,
    SessionEntry,
    StatusOutcome,
    StatusResult,
    WaitingEntry,
    WaitingRunState,
)
from amoeba.wire.protocol import UPGRADE_COMMAND

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")
HUB = 3
CORE = MemberName(id="id-core", name="core")


def _machine(name: str, **fields: object) -> MachineEntry:
    base: dict[str, object] = {
        "name": name,
        "last_called_at": NOW,
        "client_version": "0.2.3",
        "door_version": HUB,
        "behind": False,
    }
    return MachineEntry.model_validate({**base, **fields})


def _session(*, door: int = HUB, behind: bool = False) -> SessionEntry:
    return SessionEntry(
        client="claude-code",
        machine="beta",
        client_version="0.2.0",
        door_version=door,
        behind=behind,
        directory="/work/core",
        started_at=NOW - timedelta(hours=1),
        heartbeat_at=NOW - timedelta(minutes=1),
        push_confirmed_at=None,
        report=None,
    )


def _text(
    machines: tuple[MachineEntry, ...],
    sessions: tuple[SessionEntry, ...] = (),
    waiting: tuple[WaitingEntry, ...] = (),
    hub: int | None = HUB,
) -> str:
    member = MemberStatus(
        member=CORE, runs=(), waiting_on_pm=waiting, sessions=sessions
    )
    result = StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=(ProgramStatus(program="trading", members=(member,)),),
        hub_door_version=hub,
        machines=machines,
    )
    return render_waiting(result, now=NOW, home=HOME)


def _run() -> MachineRunLine:
    return MachineRunLine(
        run_id="run-a1",
        pipeline="p6",
        status="paused",
        directory="/work/alpha",
        checkpoint=RunCheckpoint(kind="gate", paused_at="t", question="q"),
    )


def _rows(text: str) -> dict[str, list[list[str]]]:
    """The table's rows as cells, by machine name."""
    lines = text.rstrip("\n").splitlines()
    start = lines.index(RUNS_ON_OTHER_MACHINES)
    rows: dict[str, list[list[str]]] = {}
    for line in lines[start + 3 :]:
        if not line:
            break
        cells = re.split(r" {2,}", line.strip())
        rows.setdefault(cells[0], []).append(cells)
    return rows


def test_each_run_another_machine_reported_is_a_row() -> None:
    reported = NOW - timedelta(minutes=5)
    second = _run().model_copy(update={"run_id": "run-a2", "directory": None})
    text = _text(
        (
            _machine("beta", calling=True),
            _machine("alpha", runs_reported_at=reported, runs=(_run(), second)),
        )
    )

    lines = text.splitlines()
    header = lines[lines.index(RUNS_ON_OTHER_MACHINES) + 1]
    assert re.split(r" {2,}", header.strip()) == list(MACHINE_HEADERS)
    machine = ["alpha", "0.2.3", "5m ago"]
    assert _rows(text) == {
        "alpha": [
            [*machine, "run-a1", "p6", "paused", "/work/alpha"],
            [*machine, "run-a2", "p6", "paused", EMPTY_MARK],
        ]
    }


def test_another_machines_directory_under_this_home_is_whole() -> None:
    run = _run().model_copy(update={"directory": f"{HOME}/repos/core"})

    text = _text((_machine("alpha", runs_reported_at=NOW, runs=(run,)),))

    assert f"{HOME}/repos/core" in text


def test_a_machine_with_nothing_reported_has_one_row_saying_never() -> None:
    text = _text((_machine("gamma"),))

    assert _rows(text)["gamma"] == [
        ["gamma", "0.2.3", NEVER_REPORTED, *([EMPTY_MARK] * 4)]
    ]


def test_an_unreadable_report_has_its_row_and_a_problem_line() -> None:
    reported = NOW - timedelta(minutes=5)

    text = _text((_machine("delta", runs_reported_at=reported, runs_problem="bad"),))

    assert _rows(text)["delta"] == [["delta", "0.2.3", "5m ago", *([EMPTY_MARK] * 4)]]
    assert text.rstrip("\n").splitlines()[-1] == f"  delta: {RUNS_UNREADABLE}: bad"


def test_no_runs_section_with_only_the_calling_machine() -> None:
    text = _text((_machine("local", calling=True, door_version=None, behind=None),))

    assert "Runs on other machines" not in text
    assert "Behind the hub" not in text
    assert text.strip() == "Nothing needs you."


def test_a_behind_machine_is_told_to_upgrade_with_no_session_line() -> None:
    text = _text((_machine("old", door_version=HUB - 1, behind=True),))

    assert _rows(text)["old"][0][1] == f"0.2.3 {VersionMark.BEHIND}"
    assert text.rstrip("\n").splitlines()[-1] == (
        f"  Behind the hub's door {HUB}. {UPGRADE_MACHINES_ADVICE}: {UPGRADE_COMMAND}"
    )
    assert RESTART_SESSIONS_ADVICE not in text
    assert UPGRADE_HUB_NOTE not in text


def test_a_behind_session_takes_the_session_line_even_beside_a_behind_machine() -> None:
    text = _text(
        (_machine("old", door_version=HUB - 1, behind=True),),
        (_session(door=HUB - 1, behind=True),),
    )

    assert f"Behind the hub's door {HUB}. {RESTART_SESSIONS_ADVICE}" in text
    assert UPGRADE_MACHINES_ADVICE not in text
    assert text.count(UPGRADE_COMMAND) == 1


def test_an_ahead_only_machine_gives_no_client_command() -> None:
    text = _text((_machine("new", door_version=HUB + 1, behind=True),))

    assert UPGRADE_HUB_NOTE in text
    assert UPGRADE_COMMAND not in text


def test_no_upgrade_line_stands_alone_with_neither_version_table() -> None:
    local = _machine("local", calling=True, door_version=HUB - 1, behind=True)

    assert _text((local,)).strip() == "Nothing needs you."


def test_a_machine_with_no_recorded_door_version_is_not_marked() -> None:
    text = _text((_machine("unknown", door_version=None, behind=None),))

    assert _rows(text)["unknown"][0][1] == "0.2.3"
    assert UPGRADE_COMMAND not in text
    assert UPGRADE_HUB_NOTE not in text


def test_with_no_hub_door_version_no_row_is_marked() -> None:
    text = _text(
        (_machine("old", door_version=HUB - 1, behind=True),),
        (_session(door=HUB - 1, behind=True),),
        hub=None,
    )

    assert _rows(text)["old"][0][1] == "0.2.3"
    assert VersionMark.BEHIND not in text
    assert UPGRADE_COMMAND not in text
    assert UPGRADE_HUB_NOTE not in text


def test_the_lines_follow_the_last_table_with_a_marked_row() -> None:
    session = _session(door=HUB - 1, behind=True)
    current = _text((_machine("other"),), (session,))
    old = _text((_machine("old", door_version=HUB - 1, behind=True),), (session,))

    line = f"Behind the hub's door {HUB}."
    assert current.index(line) < current.index(RUNS_ON_OTHER_MACHINES)
    assert old.index(line) > old.index(RUNS_ON_OTHER_MACHINES)


def test_a_question_on_another_machine_renders_with_the_suffix() -> None:
    waiting = WaitingEntry(
        run_id="run-a1",
        paused_at="t",
        question="Ship?",
        slice_label=None,
        waiting_reason=None,
        waiting_detail=None,
        since=NOW - timedelta(hours=1),
        run_state=WaitingRunState.OTHER_MACHINE,
        detail=None,
        next=None,
        request_id=None,
        machine="alpha",
        machine_last_called_at=None,
    )

    text = _text((), waiting=(waiting,))

    first = next(row for row in text.splitlines() if "run-a1" in row)
    assert first.endswith("on alpha")
    assert "the run is on another machine" in text
    assert "machine: alpha" in text
