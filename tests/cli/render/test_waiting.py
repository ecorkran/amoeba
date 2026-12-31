"""The text of ``status``, exact (slice 229, D3, task 8.3)."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from amoeba.cli.render.needs_you import NOTHING_NEEDS_YOU, needs_you_lines
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouRun,
    Stalls,
    WaitingWork,
    WaitingWorkKind,
)
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.status_machine_models import MachineEntry
from amoeba.operations.status_models import (
    ClosedNowEntry,
    HereEntry,
    HereKind,
    MemberStatus,
    NextAction,
    NextOperation,
    ProgramStatus,
    RejectedCall,
    RequestDirection,
    RequestEntry,
    RunEntry,
    SessionEntry,
    StatusOutcome,
    StatusResult,
    UnplacedReason,
    UnplacedRunEntry,
    WakeStatus,
)
from amoeba.store.vocabulary import ClosedReason, RequestState

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")
NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")
CHECKOUT = Path("/work/core")
PAUSED_AT = "2026-11-14T06:48:00+00:00"
MEMBER = MemberName(id="id-core", name="core")


def _needs(run_id: str = "run-1", **fields: object) -> NeedsYouEntry:
    values: dict[str, object] = {
        "kind": NeedsYouKind.QUESTION,
        "since": NOW - timedelta(hours=5, minutes=12),
        "member": MEMBER,
        "programs": ("trading",),
        "part": NeedsYouPart.DECIDE,
        "stalls": Stalls.RUN,
        "machine": "local",
        "text": "Which limit?",
        "commands": (f"amoeba answer {run_id}",),
        "run_on": None,
        "run": NeedsYouRun(run_id=run_id, paused_at=PAUSED_AT, directory=None),
    }
    return NeedsYouEntry.model_validate({**values, **fields})


def _unplaced(run_id: str) -> UnplacedRunEntry:
    return UnplacedRunEntry(
        run_id=run_id,
        status="paused",
        reason=UnplacedReason.NO_DIRECTORY,
        checkpoint_kind=None,
    )


def _machine(name: str, *work: WaitingWork) -> MachineEntry:
    return MachineEntry(
        name=name,
        last_called_at=NOW - timedelta(hours=2),
        client_version="0.2.14",
        door_version=5,
        behind=False,
        waiting_work=work,
    )


def _run(run_id: str, pause: PauseClass | None, **fields: object) -> RunEntry:
    handled = pause is not None and pause.value in {
        "unhandled",
        "claim_stale",
        "answered_unresumed",
    }
    values: dict[str, object] = {
        "run_id": run_id,
        "pipeline": "p6",
        "status": "paused" if pause else "running",
        "working_directory": CHECKOUT,
        "checkpoint": None,
        "pause": pause,
        "detail": None,
        "next": NextAction(
            operation=NextOperation.HANDLE_PAUSE,
            run_id=run_id,
            paused_at=PAUSED_AT,
            directory=CHECKOUT,
        )
        if handled
        else None,
    }
    return RunEntry.model_validate({**values, **fields})


def _status(
    *,
    needs_you: tuple[NeedsYouEntry, ...] = (),
    runs: tuple[RunEntry, ...] = (),
    **fields: object,
) -> StatusResult:
    member = MemberStatus(member=MEMBER, runs=runs, waiting_on_pm=())
    program = ProgramStatus(program="trading", members=(member,))
    values: dict[str, object] = {
        "outcome": StatusOutcome.LISTED,
        "programs": (program,),
        "needs_you": needs_you,
    }
    return StatusResult.model_validate({**values, **fields})


def _text(result: StatusResult, *, expand: bool = False) -> str:
    return render_waiting(result, now=NOW, home=HOME, expand=expand)


def test_an_entry_is_shown_as_needs_you_shows_it() -> None:
    entries = (_needs(),)

    text = _text(_status(needs_you=entries))

    assert text.splitlines() == needs_you_lines(
        entries, (), NOW, covered="program trading"
    )
    assert text.startswith(
        "Needs you: program trading\nYou decide\n  question · core · on local"
    )


def test_entries_elsewhere_are_counted_with_where_to_see_them() -> None:
    more = "  2 more in other programs: amoeba needs-you"

    without = _text(_status(needs_you_elsewhere=2))
    beside = _text(_status(needs_you=(_needs(),), needs_you_elsewhere=2))

    assert without == f"{NOTHING_NEEDS_YOU}\n{more}\n"
    assert beside.splitlines()[-1] == more


def test_work_that_waits_for_a_machine_is_under_what_needs_the_pm() -> None:
    work = WaitingWork(
        run_id="run-2",
        paused_at=PAUSED_AT,
        member=MEMBER,
        kind=WaitingWorkKind.ANSWER,
        since=NOW,
        commands=("amoeba dismiss run-2",),
    )

    text = _text(_status(machines=(_machine("beta", work),)))

    assert text.startswith(
        f"{NOTHING_NEEDS_YOU}\n"
        "  waits for beta (last called 2h 0m ago): your answer is not handed back yet "
        "· core · run-2\n"
        "    amoeba dismiss run-2\n"
        "\n"
    )


def test_problems_list_each_kind() -> None:
    result = _status(
        sweep_problem="the store was busy",
        file_problems=("calls log 2026-11-01 unreadable",),
        problems=("something else",),
    )

    assert _text(result) == (
        f"{NOTHING_NEEDS_YOU}\n\n"
        "Problems\n"
        "  the store was busy\n"
        "  calls log 2026-11-01 unreadable\n"
        "  something else\n"
    )


def test_nothing_waiting_says_so() -> None:
    assert _text(_status()) == NOTHING_NEEDS_YOU + "\n"


def test_problems_come_after_what_needs_the_pm() -> None:
    text = _text(_status(needs_you=(_needs(),), sweep_problem="busy"))

    headings = [line for line in text.splitlines() if line and not line.startswith(" ")]
    assert headings == ["Needs you: program trading", "You decide", "Problems"]
    assert "\n\nProblems\n" in text


def test_what_this_call_closed_is_listed_after_the_sections() -> None:
    closed = ClosedNowEntry(
        programs=("trading",),
        member=MEMBER,
        run_id="run-4",
        paused_at=PAUSED_AT,
        question="Which?",
        closed_reason=ClosedReason.RUN_MOVED_ON,
        closed_detail="completed",
    )

    text = _text(_status(closed_now=(closed,)))

    assert text == (
        f"{NOTHING_NEEDS_YOU}\n\n"
        "Closed by this check: program trading\n"
        "  core · run-4 · run_moved_on: completed\n"
    )


def test_expand_adds_every_run_with_no_entry() -> None:
    """A member's, then those no member was found for (383 D3)."""
    result = _status(
        needs_you=(_needs("run-9"), _needs("run-a", member=None)),
        runs=(
            _run("run-9", PauseClass.UNHANDLED),
            _run("run-3", None),
            _run("run-5", PauseClass.CLAIM_STALE),
        ),
        unplaced_runs=(_unplaced("run-a"), _unplaced("run-b")),
    )

    text = _text(result, expand=True)

    assert text.split("\n\nOther runs: program trading\n")[1] == (
        "  Member  Run    Pipeline  Status   Pause\n"
        "  ──────  ─────  ────────  ───────  ────────────\n"
        "  core    run-3  p6        running  —\n"
        "  core    run-5  p6        paused   claim_stale\n"
        "  —       run-b  —         paused   no_directory\n"
    )


def test_other_runs_of_two_programs_have_a_program_column() -> None:
    programs = tuple(
        ProgramStatus(
            program=program,
            members=(
                MemberStatus(
                    member=MemberName(id=f"id-{program}", name=f"{program}-core"),
                    runs=(_run(f"run-{program}", None),),
                    waiting_on_pm=(),
                ),
            ),
        )
        for program in ("trading", "tools")
    )

    text = _text(_status(programs=programs), expand=True)

    assert text.split("\n\nOther runs: every program\n")[1].splitlines() == [
        "  Member        Program  Run          Pipeline  Status   Pause",
        "  ────────────  ───────  ───────────  ────────  ───────  ─────",
        "  trading-core  trading  run-trading  p6        running  —",
        "  tools-core    tools    run-tools    p6        running  —",
    ]


def test_a_member_with_nothing_has_no_empty_sections() -> None:
    text = _text(_status(), expand=True)

    assert text == f"{NOTHING_NEEDS_YOU}\n"


def test_without_expand_there_is_no_other_runs_section() -> None:
    text = _text(_status(runs=(_run("run-3", None),)))

    assert "Other runs" not in text


def test_a_rejected_result_prints_its_problems() -> None:
    result = StatusResult(
        outcome=StatusOutcome.REJECTED,
        rejection=RejectCode.UNKNOWN_PROGRAM,
        problems=("unknown program 'x'; known programs: trading",),
    )

    assert _text(result) == (
        "rejected: unknown_program: unknown program 'x'; known programs: trading\n"
    )


def test_the_notice_comes_before_the_entries() -> None:
    text = _text(_status(needs_you=(_needs(),), notice=QUOTED_DATA_NOTICE))

    assert text.startswith(f"{QUOTED_DATA_NOTICE}\n\nNeeds you: program trading\n")
    assert text.count(QUOTED_DATA_NOTICE) == 1


def test_the_waiting_view_paints_headings_and_keeps_the_text() -> None:
    result = _status(needs_you=(_needs(),))
    painter = Painter(enabled=True)

    painted = render_waiting(result, now=NOW, home=HOME, paint=painter)
    plain = render_waiting(result, now=NOW, home=HOME)

    assert painted != plain
    assert ANSI_ESCAPE.sub("", painted) == plain
    assert painted.startswith("\x1b[")  # the heading is the first thing printed


def test_nothing_needs_you_is_painted_as_ok() -> None:
    painted = render_waiting(_status(), now=NOW, home=HOME, paint=Painter(enabled=True))

    assert painted == Painter(enabled=True)(NOTHING_NEEDS_YOU, Tone.OK) + "\n"


def _full_member() -> MemberStatus:
    """A member with something in every section about members."""
    request = RequestEntry(
        id="ask",
        direction=RequestDirection.SENT,
        other_member="id-lint",
        other_name="lint",
        subject="Please add the flag",
        state=RequestState.OPEN,
        created_at=NOW,
        state_changed_at=NOW,
        parent_id=None,
        child_ids=(),
    )
    rejected = RejectedCall(
        operation="send",
        code="unknown_recipient",
        to_ref="nobody",
        message_id="id-1",
        parent_id=None,
        detail="no such member",
        created_at=NOW,
    )
    session = SessionEntry(
        client="claude-code",
        machine="local",
        client_version="0.2.14",
        door_version=5,
        behind=False,
        directory="/work/core",
        started_at=NOW,
        heartbeat_at=NOW,
        push_confirmed_at=None,
        report=None,
    )
    wake = WakeStatus(command="wake", running=None, stopped=None, last_problem=None)
    return MemberStatus(
        member=MEMBER,
        runs=(_run("run-9", PauseClass.UNHANDLED), _run("run-3", None)),
        waiting_on_pm=(),
        requests=(request,),
        rejected_calls=(rejected,),
        sessions=(session,),
        wake=wake,
    )


def _everything(*programs: str) -> StatusResult:
    first, *rest = programs
    entries = (
        ProgramStatus(program=first, members=(_full_member(),)),
        *(ProgramStatus(program=name, members=()) for name in rest),
    )
    closed = ClosedNowEntry(
        programs=(first,),
        member=MEMBER,
        run_id="run-4",
        paused_at=PAUSED_AT,
        question="Which?",
        closed_reason=ClosedReason.RUN_MOVED_ON,
        closed_detail="completed",
    )
    return StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=entries,
        closed_now=(closed,),
        needs_you=(_needs("run-9"),),
        unplaced_runs=(_unplaced("run-b"),),
        sweep_problem="busy",
        machines=(_machine("other"),),
        hub_door_version=5,
        here=HereEntry(kind=HereKind.NOT_A_PROJECT),
    )


def test_color_changes_nothing_but_color_in_the_whole_view() -> None:
    result = _everything("trading", "empty")

    painted = render_waiting(
        result, now=NOW, home=HOME, expand=True, paint=Painter(enabled=True)
    )
    plain = _text(result, expand=True)

    assert painted != plain
    assert ANSI_ESCAPE.sub("", painted) == plain


@pytest.mark.parametrize(
    ("programs", "scope"),
    [
        (("trading",), "program trading"),
        (("trading", "empty"), "every program"),
    ],
)
def test_each_section_title_says_what_it_covers(
    programs: tuple[str, ...], scope: str
) -> None:
    text = _text(_everything(*programs), expand=True)

    lines = text.splitlines()
    headings = [line for line in lines if line and not line.startswith(" ")]
    assert headings[0].startswith("Here: ")
    assert headings[1:] == [
        f"Needs you: {scope}",
        "You decide",
        "Problems",
        f"Closed by this check: {scope}",
        f"Requests: {scope}",
        f"Rejected calls: {scope}",
        f"Live sessions: {scope}",
        "Runs on other machines: every program",
        f"Waking: {scope}",
        f"Other runs: {scope}",
    ]
