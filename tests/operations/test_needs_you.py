"""``needs_you``: questions, sessions, refused resumes and what waits for a machine
(slice 383, D1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from report_hold import let_reports_be_due
from store.question_support import MEMBER_ID, NOW, OTHER_MEMBER_ID

from amoeba.operations.answer import record_answer
from amoeba.operations.dismiss import DismissOutcome
from amoeba.operations.needs_you import needs_you
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouOutcome,
    NeedsYouPart,
    NeedsYouSession,
    Stalls,
    WaitingWorkKind,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.runs_document import listing_problem_document
from amoeba.operations.shown_commands import (
    answer_command,
    dismiss_command,
    handle_pause_command,
)
from amoeba.operations.steps.limits import MAX_AUTOMATIC_STARTS
from amoeba.store.answer_values import DeclineReason
from amoeba.store.answers import latest_answer
from amoeba.store.machine_runs import record_report_problem
from amoeba.store.machines import ActingMachine, acting_machine_id, the_owner
from amoeba.store.memberships import leave_program
from amoeba.store.models import QuestionKey
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door, ResumeOutcome, SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.dismiss_support import dismiss_from_cli
from operations.handle_rig import KEY as WORLD_KEY
from operations.handle_rig import world
from operations.needs_you_rig import (
    DIRECTORY,
    REFUSED_DETAIL,
    answer_it,
    entries_in,
    machine_in,
    remove_the_machine,
    reports,
    reports_text,
    result_in,
    session_says,
    wait_on_pm,
)
from operations.test_answer import waiting_row
from operations.work_support import (
    CONFIG,
    PAUSE_LIMIT,
    RESUME_LIMIT,
    START_WAIT,
    Rig,
    claimed_row,
    key_n,
    open_rig,
)

LINE = "Ship 0.18?"


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _document(key: QuestionKey) -> dict[str, str]:
    return {"run_id": key.run_id, "paused_at": key.paused_at}


def _rig_of(store: Store, now: datetime) -> Rig:
    """``store`` as the rig the helpers take; its one machine stands for both."""
    with store.read() as transaction:
        machine = ActingMachine(acting_machine_id(transaction), the_owner(transaction))
    return Rig(store, now, machine, machine)


def _give_to_beta(rig: Rig, key: QuestionKey) -> None:
    with rig.store.write() as transaction:
        transaction.execute(
            "UPDATE questions SET machine_id = ? WHERE run_id = ?",
            (rig.beta.machine_id, key.run_id),
        )


def _dismiss(rig: Rig, key: QuestionKey) -> None:
    document = {**_document(key), "reason": "not needed"}
    result = dismiss_from_cli(rig.store, document, rig.now)
    assert result.outcome is DismissOutcome.DISMISSED


# --- the entries --------------------------------------------------------------


def test_each_kind_is_listed_in_order_with_its_machine_and_member(rig: Rig) -> None:
    refused, late, early = key_n(1), key_n(2), key_n(3)
    wait_on_pm(rig, refused, machine=rig.beta)
    answer_it(rig, refused, ResumeOutcome.REFUSED, text="teal")
    session_says(rig, "session-1", SessionState.WAITING, LINE)
    wait_on_pm(rig, late, at=NOW + timedelta(minutes=1), member_id=OTHER_MEMBER_ID)
    wait_on_pm(rig, early, machine=rig.beta)

    result = result_in(rig)

    resume, first, second, session = result.entries
    assert result.notice == QUOTED_DATA_NOTICE
    assert [entry.kind for entry in result.entries] == [
        NeedsYouKind.REFUSED_RESUME,
        NeedsYouKind.QUESTION,
        NeedsYouKind.QUESTION,
        NeedsYouKind.SESSION,
    ]
    assert {entry.part for entry in result.entries} == {NeedsYouPart.DECIDE}
    assert [entry.stalls for entry in result.entries] == [
        Stalls.RUN,
        Stalls.RUN,
        Stalls.RUN,
        Stalls.SESSION,
    ]
    assert [entry.machine for entry in result.entries] == [
        "beta",
        "beta",
        "local",
        "local",
    ]
    assert first.run is not None and second.run is not None
    assert [first.run.run_id, second.run.run_id] == [early.run_id, late.run_id]
    assert first.member is not None and second.member is not None
    assert [first.member.id, second.member.id] == [MEMBER_ID, OTHER_MEMBER_ID]
    assert first.programs == ("demo",)
    assert first.since == NOW
    assert first.text == "What is the file length limit?"
    assert first.commands == (answer_command(early), dismiss_command(early))
    assert first.run_on is None
    assert first.run.directory == DIRECTORY
    assert first.run.waiting_reason is DeclineReason.ANSWER_LIMIT_REACHED
    assert first.run.waiting_detail == "limit 3"

    assert (session.text, session.commands, session.run) == (LINE, (), None)
    assert session.session == NeedsYouSession(
        session_id="session-1", client="claude-code", directory=DIRECTORY
    )

    assert resume.commands == (handle_pause_command(refused.run_id, Path(DIRECTORY)),)
    assert resume.run_on == "beta"
    assert resume.since == rig.now
    assert resume.run is not None
    assert (resume.run.answer, resume.run.resume_detail) == ("teal", REFUSED_DETAIL)


@pytest.mark.parametrize("clear", ["answer", "dismiss"])
def test_a_question_goes_when_it_is_answered_or_dismissed(rig: Rig, clear: str) -> None:
    key = key_n(1)
    wait_on_pm(rig, key)

    if clear == "answer":
        document = {**_document(key), "text": "teal"}
        record_answer(
            rig.store,
            CONFIG,
            document,
            now=rig.now,
            via=Door.CLI,
            door_version=DOOR_VERSION,
        )
    else:
        _dismiss(rig, key)

    result = result_in(rig)
    assert (result.entries, result.notice) == ((), None)


def test_a_session_goes_with_its_next_report(rig: Rig) -> None:
    session_says(rig, "session-1", SessionState.WAITING, LINE)
    assert len(entries_in(rig)) == 1

    session_says(rig, "session-1", SessionState.WORKING)

    assert entries_in(rig) == ()


def test_a_refused_resume_goes_when_handle_pause_resumes_the_run(
    tmp_path: Path,
) -> None:
    with world(tmp_path) as w:
        waiting_row(w)
        rig = _rig_of(w.store, w.deps.clock())
        answer_it(rig, WORLD_KEY, ResumeOutcome.REFUSED)
        (entry,) = entries_in(rig)
        assert entry.kind is NeedsYouKind.REFUSED_RESUME

        w.handle()

        assert len(w.spawned.resumes) == 1
        assert entries_in(rig) == ()


def test_a_dismissed_refused_resume_closes_and_its_answer_is_not_delivered(
    rig: Rig,
) -> None:
    key = key_n(1)
    wait_on_pm(rig, key)
    answer_it(rig, key, ResumeOutcome.REFUSED)

    _dismiss(rig, key)

    assert entries_in(rig) == ()
    with rig.store.read() as transaction:
        latest = latest_answer(transaction, key)
    assert latest is not None
    assert latest.resume_outcome is ResumeOutcome.NOT_DELIVERED


def test_a_session_whose_member_is_in_no_program_is_listed(rig: Rig) -> None:
    session_says(rig, "session-1", SessionState.WAITING, LINE)
    with rig.store.write() as transaction:
        assert leave_program(transaction, MEMBER_ID, "demo")

    (entry,) = entries_in(rig)

    assert entry.programs == ()
    assert entry.member is not None
    assert entry.member.id == MEMBER_ID


# --- what waits for a machine ---------------------------------------------------


def test_an_answer_and_a_stale_claim_of_a_machine_that_is_off_wait_there(
    rig: Rig,
) -> None:
    answered = key_n(1)
    wait_on_pm(rig, answered, machine=rig.beta)
    answer_it(rig, answered)
    claimed = claimed_row(rig, 2)
    _give_to_beta(rig, claimed)
    rig.advance(PAUSE_LIMIT)

    assert entries_in(rig) == ()
    assert machine_in(rig, "local").waiting_work == ()
    answer, question = machine_in(rig, "beta").waiting_work
    assert (answer.run_id, answer.paused_at) == (answered.run_id, answered.paused_at)
    assert (answer.kind, answer.since) == (WaitingWorkKind.ANSWER, NOW)
    assert answer.member.id == MEMBER_ID
    assert answer.commands == (dismiss_command(answered),)
    assert (question.run_id, question.kind) == (
        claimed.run_id,
        WaitingWorkKind.QUESTION,
    )

    _dismiss(rig, answered)
    _dismiss(rig, claimed)
    assert machine_in(rig, "beta").waiting_work == ()


def test_work_handed_out_too_often_with_no_outcome_becomes_an_entry(rig: Rig) -> None:
    answered = key_n(1)
    wait_on_pm(rig, answered)
    answer_it(rig, answered)
    claimed = claimed_row(rig, 2)
    rig.advance(PAUSE_LIMIT)
    for _ in range(MAX_AUTOMATIC_STARTS):
        assert len(rig.claim().items) == 2
        rig.advance(max(RESUME_LIMIT, PAUSE_LIMIT, START_WAIT))
        assert entries_in(rig) == ()
    assert len(machine_in(rig, "local").waiting_work) == 2

    assert rig.claim().items == ()

    question, resume = entries_in(rig)
    assert question.run is not None and resume.run is not None
    assert (question.kind, question.run.run_id) == (
        NeedsYouKind.QUESTION,
        claimed.run_id,
    )
    assert question.run.waiting_reason is DeclineReason.STARTS_EXHAUSTED
    assert (resume.kind, resume.run.run_id) == (
        NeedsYouKind.REFUSED_RESUME,
        answered.run_id,
    )
    assert machine_in(rig, "local").waiting_work == ()


# --- the machines ---------------------------------------------------------------


def test_each_machine_says_when_it_reported_and_why_it_gave_no_runs(rig: Rig) -> None:
    assert machine_in(rig, "beta").runs_reported_at is None
    assert machine_in(rig, "beta").runs_problem is None

    reports(rig, rig.beta)
    assert machine_in(rig, "beta").runs_reported_at == rig.now
    assert [each.name for each in result_in(rig).machines] == ["beta", "local"]

    let_reports_be_due(rig.store)
    with rig.store.write() as transaction:
        record_report_problem(transaction, rig.beta.machine_id, "sq is missing")
    assert machine_in(rig, "beta").runs_reported_at == rig.now
    assert machine_in(rig, "beta").runs_problem == "sq is missing"

    reports(rig, rig.beta)
    assert machine_in(rig, "beta").runs_problem is None


@pytest.mark.parametrize(
    ("document", "expected"),
    [
        ('{"open_runs": "none"}', "open_runs"),
        (listing_problem_document("sq is missing").model_dump_json(), "sq is missing"),
    ],
)
def test_a_stored_report_with_no_runs_to_read_is_the_machines_problem(
    rig: Rig, document: str, expected: str
) -> None:
    reports_text(rig, rig.beta, document)

    problem = machine_in(rig, "beta").runs_problem

    assert problem is not None
    assert expected in problem


def test_removing_a_machine_removes_its_entries_and_its_line(rig: Rig) -> None:
    refused = key_n(1)
    wait_on_pm(rig, refused, machine=rig.beta)
    answer_it(rig, refused, ResumeOutcome.REFUSED)
    wait_on_pm(rig, key_n(2), machine=rig.beta)
    assert len(entries_in(rig)) == 2

    remove_the_machine(rig, "beta")

    result = result_in(rig)
    assert result.entries == ()
    assert [each.name for each in result.machines] == ["local"]


# --- the request ----------------------------------------------------------------


def test_any_argument_is_malformed(rig: Rig) -> None:
    result = needs_you(
        rig.store, {"program": "demo"}, CONFIG, lambda: rig.now, DOOR_VERSION
    )

    assert result.outcome is NeedsYouOutcome.REJECTED
    assert result.rejection is RejectCode.MALFORMED
    assert "program" in result.problems[0]
