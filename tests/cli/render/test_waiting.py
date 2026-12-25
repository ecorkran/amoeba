"""The text of ``status``, exact (slice 229, D3, task 8.3)."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from amoeba.answering.values import DeclineReason
from amoeba.cli.render.commands import CUT_TEXT_NOTE
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.text import COLUMNS
from amoeba.cli.render.waiting import (
    NOTHING_NEEDS_YOU,
    render_waiting,
)
from amoeba.operations.calls_log import CallEntry
from amoeba.operations.decisions_models import MemberName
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
    WaitingEntry,
    WaitingRunState,
    WakeStatus,
)
from amoeba.store.vocabulary import ClosedReason, RequestState

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")
NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")
CHECKOUT = Path("/work/core")
PAUSED_AT = "2026-11-14T06:48:00+00:00"
LOOKUP_NOTE = "lookup_failed: clears once `cf` answers; run this again:"
NO_RECORD = (
    "no_directory, directory_missing: no Amoeba record; leaves when Squadron stops "
    "listing it"
)
MEMBER = MemberName(id="id-core", name="core")


def _waiting(question: str = "Which limit?", **fields: object) -> WaitingEntry:
    values: dict[str, object] = {
        "run_id": "run-1",
        "paused_at": PAUSED_AT,
        "question": question,
        "slice_label": None,
        "waiting_reason": DeclineReason.ANSWER_LIMIT_REACHED,
        "waiting_detail": "limit 3",
        "since": NOW - timedelta(hours=5, minutes=12),
        "run_state": WaitingRunState.AT_PAUSE,
        "detail": None,
        "next": None,
    }
    return WaitingEntry.model_validate({**values, **fields})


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
    waiting: tuple[WaitingEntry, ...] = (),
    runs: tuple[RunEntry, ...] = (),
    **fields: object,
) -> StatusResult:
    member = MemberStatus(member=MEMBER, runs=runs, waiting_on_pm=waiting)
    program = ProgramStatus(program="trading", members=(member,))
    values: dict[str, object] = {
        "outcome": StatusOutcome.LISTED,
        "programs": (program,),
    }
    return StatusResult.model_validate({**values, **fields})


def _text(result: StatusResult, *, expand: bool = False) -> str:
    return render_waiting(result, now=NOW, home=HOME, expand=expand)


ANSWER = f'      amoeba answer run-1 --paused-at {PAUSED_AT} --text "<your answer>"'
DISMISS = (
    f'      amoeba dismiss run-1 --paused-at {PAUSED_AT} --reason "<why it is closed>"'
)
NOTES = (
    "  A fixed rules file or a raised size cap helps the next question, not these.\n"
    "  A waiting question clears with an answer or a dismiss, or closes when its run "
    "moves on.\n"
)


def test_a_waiting_question_alone() -> None:
    text = _text(_status(waiting=(_waiting(),)))

    assert text == (
        "Waiting on you: program trading\n"
        "  core · run-1 · 5h 12m\n"
        "    reason: answer_limit_reached: limit 3\n"
        "    question: Which limit?\n"
        "    answer it, or close it without an answer:\n"
        f"{ANSWER}\n"
        f"{DISMISS}\n" + NOTES
    )


def test_a_waiting_question_whose_run_moved_on_says_so() -> None:
    entry = _waiting(run_state=WaitingRunState.MOVED_ON, detail="completed")

    text = _text(_status(waiting=(entry,)))

    assert "    run: the run has moved on (completed)\n" in text


def test_a_300_character_question_is_cut_and_the_commands_are_whole() -> None:
    text = _text(_status(waiting=(_waiting("q " * 150),)))

    (question,) = [line for line in text.splitlines() if "question:" in line]
    assert len(question) <= COLUMNS
    assert question.endswith("…")
    assert ANSWER in text.splitlines()
    assert "…" not in ANSWER
    assert "  A question cut with … is whole in:\n    amoeba status -j\n" in text


def test_a_question_that_fits_has_no_pointer_to_the_full_text() -> None:
    text = _text(_status(waiting=(_waiting(),)))

    assert "is whole in" not in text


def test_paused_runs_the_hook_missed_show_the_last_call_and_the_command() -> None:
    call = CallEntry(
        at=NOW - timedelta(hours=1),
        run_id="run-9",
        directory="/work/core",
        outcome="skipped",
        reason="not_agent_question",
        detail="the pause was a gate",
    )
    run = _run("run-9", PauseClass.UNHANDLED, last_call=call)

    text = _text(_status(runs=(run,)))

    assert text == (
        "Paused, not handled: program trading\n"
        "  core · run-9 · the hook did not run\n"
        "    last call: 2026-11-14 11:00 skipped (not_agent_question) the pause was "
        "a gate\n"
        "    run it in the run's checkout:\n"
        "      cd /work/core && amoeba handle-pause run-9\n"
    )


def test_a_failed_call_shows_its_error() -> None:
    call = CallEntry(
        at=NOW, run_id="run-9", directory="/work/core", error="ContextForgeError",
        detail="cf exited 1",
    )  # fmt: skip
    run = _run("run-9", PauseClass.CLAIM_STALE, last_call=call)

    text = _text(_status(runs=(run,)))

    assert (
        "    last call: 2026-11-14 12:00 error ContextForgeError cf exited 1\n" in text
    )
    assert "answering stopped part-way" in text


def test_an_answer_not_delivered_has_the_command_but_no_last_call() -> None:
    run = _run("run-7", PauseClass.ANSWERED_UNRESUMED)

    text = _text(_status(runs=(run,)))

    assert text == (
        "Paused, not handled: program trading\n"
        "  core · run-7 · an answer was recorded but not delivered\n"
        "    run it in the run's checkout:\n"
        "      cd /work/core && amoeba handle-pause run-7\n"
    )


def test_unplaced_runs_say_how_each_clears() -> None:
    runs = (
        UnplacedRunEntry(
            run_id="run-a",
            status="paused",
            reason=UnplacedReason.LOOKUP_FAILED,
            checkpoint_kind="agent_question",
            detail="cf exited 1",
        ),
        UnplacedRunEntry(
            run_id="run-b",
            status="paused",
            reason=UnplacedReason.NO_DIRECTORY,
            checkpoint_kind=None,
        ),
        UnplacedRunEntry(
            run_id="run-c",
            status="paused",
            reason=UnplacedReason.DIRECTORY_MISSING,
            checkpoint_kind=None,
        ),
    )
    text = _text(_status(unplaced_runs=runs), expand=True)

    assert text == (
        "Unplaced runs: this machine\n"
        "  Run    Status  Reason             Detail\n"
        "  ─────  ──────  ─────────────────  ───────────\n"
        "  run-a  paused  lookup_failed      cf exited 1\n"
        "  run-b  paused  no_directory       —\n"
        "  run-c  paused  directory_missing  —\n"
        "  lookup_failed: clears once `cf` answers; run this again:\n"
        "    amoeba status\n"
        f"  {NO_RECORD}\n"
    )


@pytest.mark.parametrize(
    ("reason", "present", "absent"),
    [
        (UnplacedReason.LOOKUP_FAILED, LOOKUP_NOTE, NO_RECORD),
        (UnplacedReason.NO_DIRECTORY, NO_RECORD, LOOKUP_NOTE),
        (UnplacedReason.DIRECTORY_MISSING, NO_RECORD, LOOKUP_NOTE),
    ],
)
def test_the_all_table_says_how_only_its_own_reasons_clear(
    reason: UnplacedReason, present: str, absent: str
) -> None:
    run = UnplacedRunEntry(
        run_id="run-a", status="paused", reason=reason, checkpoint_kind=None
    )

    text = _text(_status(unplaced_runs=(run,)), expand=True)

    assert f"  run-a  paused  {reason.value}" in text
    assert present in text
    assert absent not in text


def test_a_long_unplaced_detail_is_cut_and_says_where_it_is_whole() -> None:
    run = UnplacedRunEntry(
        run_id="run-a",
        status="paused",
        reason=UnplacedReason.LOOKUP_FAILED,
        checkpoint_kind=None,
        detail="cf said " + "x" * 300,
    )

    lines = _text(_status(unplaced_runs=(run,)), expand=True).splitlines()

    (row,) = [line for line in lines if line.startswith("  run-a")]
    assert row.endswith("…")
    assert len(row) <= COLUMNS
    assert lines[lines.index(row) + 1] == f"  {CUT_TEXT_NOTE}"


def test_unplaced_runs_with_no_record_collapse_to_a_count_by_default() -> None:
    runs = (
        UnplacedRunEntry(
            run_id="run-a",
            status="paused",
            reason=UnplacedReason.LOOKUP_FAILED,
            checkpoint_kind="agent_question",
            detail="cf exited 1",
        ),
        *(
            UnplacedRunEntry(
                run_id=f"run-{index}",
                status="paused",
                reason=reason,
                checkpoint_kind=None,
            )
            for index, reason in enumerate(
                (UnplacedReason.NO_DIRECTORY, UnplacedReason.DIRECTORY_MISSING)
            )
        ),
    )

    text = _text(_status(unplaced_runs=runs))

    assert text == (
        "Unplaced runs: this machine\n"
        "  run-a · lookup_failed\n"
        "    detail: cf exited 1\n"
        "    clears once `cf` answers; run this again:\n"
        "      amoeba status\n"
        "  2 runs Amoeba has no record of; each leaves when Squadron stops listing it\n"
        "    to see each one:\n"
        "      amoeba status --all\n"
    )


def test_problems_list_each_kind() -> None:
    result = _status(
        sweep_problem="the store was busy",
        file_problems=("calls log 2026-11-01 unreadable",),
        problems=("something else",),
    )

    assert _text(result) == (
        "Problems\n"
        "  the store was busy\n"
        "  calls log 2026-11-01 unreadable\n"
        "  something else\n"
    )


def test_nothing_waiting_says_so() -> None:
    assert _text(_status()) == NOTHING_NEEDS_YOU + "\n"


def test_sections_come_in_order_separated_by_a_blank_line() -> None:
    result = _status(
        waiting=(_waiting(),),
        runs=(_run("run-9", PauseClass.UNHANDLED),),
        unplaced_runs=(
            UnplacedRunEntry(
                run_id="run-b",
                status="paused",
                reason=UnplacedReason.NO_DIRECTORY,
                checkpoint_kind=None,
            ),
        ),
        sweep_problem="busy",
    )

    text = _text(result)

    headings = [line for line in text.splitlines() if line and not line.startswith(" ")]
    assert headings == [
        "Waiting on you: program trading",
        "Paused, not handled: program trading",
        "Unplaced runs: this machine",
        "Problems",
    ]
    assert "\n\nPaused, not handled: program trading\n" in text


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


def test_expand_adds_every_other_run() -> None:
    result = _status(
        runs=(
            _run("run-9", PauseClass.UNHANDLED),
            _run("run-3", None),
            _run("run-5", PauseClass.WAITING_ON_PM),
        )
    )

    text = _text(result, expand=True)

    assert text.split("\n\nOther runs: program trading\n")[1] == (
        "  Member  Run    Pipeline  Status   Pause\n"
        "  ──────  ─────  ────────  ───────  ─────────────\n"
        "  core    run-3  p6        running  —\n"
        "  core    run-5  p6        paused   waiting_on_pm\n"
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


def test_the_notice_comes_first_when_a_waiting_reason_is_another_repos_text() -> None:
    entry = _waiting(waiting_detail="their reason text", request_id="guide-change")

    text = _text(_status(waiting=(entry,), notice=QUOTED_DATA_NOTICE))

    assert text.startswith(f"{QUOTED_DATA_NOTICE}\n\nWaiting on you: program trading\n")
    assert text.count(QUOTED_DATA_NOTICE) == 1


def test_the_waiting_view_paints_headings_and_keeps_the_text() -> None:
    result = _status(waiting=(_waiting(),))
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
        waiting_on_pm=(_waiting(),),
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
    unplaced = UnplacedRunEntry(
        run_id="run-b",
        status="paused",
        reason=UnplacedReason.NO_DIRECTORY,
        checkpoint_kind=None,
    )
    machine = MachineEntry(
        name="other",
        last_called_at=NOW,
        client_version="0.2.14",
        door_version=5,
        behind=False,
    )
    return StatusResult(
        outcome=StatusOutcome.LISTED,
        programs=entries,
        closed_now=(closed,),
        unplaced_runs=(unplaced,),
        sweep_problem="busy",
        machines=(machine,),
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
        f"Waiting on you: {scope}",
        f"Paused, not handled: {scope}",
        "Unplaced runs: this machine",
        "Problems",
        f"Closed by this check: {scope}",
        f"Requests: {scope}",
        f"Rejected calls: {scope}",
        f"Live sessions: {scope}",
        "Runs on other machines: every program",
        f"Waking: {scope}",
        f"Other runs: {scope}",
    ]
