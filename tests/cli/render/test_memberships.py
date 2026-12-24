"""The text for a member in several programs (slice 267, D7): the ``Here`` line, the
members and dependencies tables, and ``status``."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from amoeba.answering.values import DeclineReason
from amoeba.cli.render.here import here_line
from amoeba.cli.render.registry import render_dependencies, render_members
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.list_registry import (
    DependenciesView,
    DependencyRow,
    MemberRow,
    MembersView,
)
from amoeba.operations.status_models import (
    HereEntry,
    HereKind,
    MemberStatus,
    ProgramStatus,
    SessionEntry,
    StatusOutcome,
    StatusResult,
    WaitingEntry,
    WaitingRunState,
)
from amoeba.store.vocabulary import ConsumedMode, RulesFrom

HOME = Path("/home/pm")
NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("programs", "expected"),
    [
        (("trading",), "Here: linter, a member of program trading"),
        (("tools", "trading"), "Here: linter, a member of programs tools, trading"),
    ],
    ids=["one", "two"],
)
def test_the_here_line_names_every_program(
    programs: tuple[str, ...], expected: str
) -> None:
    here = HereEntry(kind=HereKind.MEMBER, member="linter", programs=programs)

    assert here_line(here) == expected


def _member(name: str, *programs: str) -> MemberRow:
    return MemberRow(
        project_id=f"id-{name}",
        name=name,
        path=None,
        in_context_forge=False,
        programs=programs,
        rules_from=RulesFrom.NAMED,
        rules_paths=("CLAUDE.md",),
        authorize_allow=(),
        authorize_deny=(),
        wake_command=None,
        depends_on=(),
        origin=None,
        checkouts=(),
    )


def test_the_members_table_lists_every_program_of_a_member_in_one_cell() -> None:
    view = MembersView(
        members=(
            _member("linter", "tools", "trading"),
            _member("trading-data", "trading"),
        )
    )

    lines = render_members(view, program=None, home=HOME).splitlines()

    assert lines[0] == "Members: every program"
    assert lines[1].split()[:2] == ["Member", "Programs"]
    assert lines[3].startswith("  linter        tools, trading  CLAUDE.md")
    assert lines[4].startswith("  trading-data  trading         CLAUDE.md")


def _pair(consumer: str, program: str) -> DependencyRow:
    return DependencyRow(
        provider_id="id-core",
        provider_name="core",
        consumer_id=f"id-{consumer}",
        consumer_name=consumer,
        consumed=ConsumedMode.FROM_SOURCE,
        program=program,
    )


def test_the_dependencies_of_one_program_have_no_program_column() -> None:
    view = DependenciesView(
        dependencies=(_pair("linter", "trading"), _pair("ui", "trading"))
    )

    text = render_dependencies(view, program=None)

    assert text.splitlines()[1].split() == ["Provider", "Consumer", "Consumed"]


def test_the_dependencies_of_two_programs_name_each_rows_program() -> None:
    view = DependenciesView(
        dependencies=(_pair("linter", "tools"), _pair("linter", "trading"))
    )

    lines = render_dependencies(view, program=None).splitlines()

    assert lines[1].split() == ["Provider", "Consumer", "Consumed", "Program"]
    assert [line.split()[-1] for line in lines[3:5]] == ["tools", "trading"]


def _shared_member() -> MemberStatus:
    waiting = WaitingEntry(
        run_id="run-1",
        paused_at="2026-11-14T06:48:00+00:00",
        question="Which limit?",
        slice_label=None,
        waiting_reason=DeclineReason.ANSWER_LIMIT_REACHED,
        waiting_detail="limit 3",
        since=NOW - timedelta(hours=5),
        run_state=WaitingRunState.AT_PAUSE,
        detail=None,
        next=None,
    )
    session = SessionEntry(
        client="claude-code",
        directory="/home/pm/repos/linter",
        started_at=NOW - timedelta(hours=2),
        heartbeat_at=NOW,
        push_confirmed_at=None,
        machine="alpha",
        client_version="0.2.14",
        door_version=6,
        behind=False,
        report=None,
    )
    return MemberStatus(
        member=MemberName(id="id-linter", name="linter"),
        runs=(),
        waiting_on_pm=(waiting,),
        sessions=(session,),
    )


def test_status_has_one_row_per_program_for_a_shared_members_question_and_session() -> (
    None
):
    shared = _shared_member()
    result = StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=(
            ProgramStatus(program="tools", members=(shared,)),
            ProgramStatus(program="trading", members=(shared,)),
        ),
    )

    text = render_waiting(result, now=NOW, home=HOME)

    lines = text.splitlines()
    rows = [line.split()[:2] for line in lines]
    for program in ("tools", "trading"):
        # Its question is one block under each program, headed by the program.
        assert f"  linter · {program} · run-1 · 5h 0m" in lines
        # Its live session is one row under each, the program in its column.
        assert rows.count(["linter", program]) == 1


def test_a_member_listed_under_one_program_has_no_program_in_its_blocks() -> None:
    result = StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=(
            ProgramStatus(program="tools", members=()),
            ProgramStatus(program="trading", members=(_shared_member(),)),
        ),
    )

    text = render_waiting(result, now=NOW, home=HOME)

    assert "  linter · run-1 · 5h 0m" in text.splitlines()
