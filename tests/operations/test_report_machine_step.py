"""``machine_report``: what it stores, what it refuses and what it closes
(slice 383, D6, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from report_hold import let_reports_be_due
from store.question_support import NOW, seed_members, waiting_question

from amoeba.operations.resume_run import run_resume
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.status_machines import store_calling_runs
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.steps.models import CLAIM_WORK, MACHINE_REPORT
from amoeba.operations.steps.models_report_machine import (
    MachineReportOutcome,
    MachineReportRequest,
)
from amoeba.operations.steps.models_work import (
    ClaimWorkRequest,
    ReportMachineItem,
    ResumeItem,
)
from amoeba.operations.store_steps import Steps
from amoeba.store.answers import add_pm_answer, get_answer
from amoeba.store.machine_runs import MachineRuns, get_machine_runs
from amoeba.store.models import QuestionKey, QuestionRecord
from amoeba.store.questions import get_question, insert_question
from amoeba.store.store import Store
from amoeba.store.vocabulary import ClosedReason, QuestionState, ResumeOutcome
from operations.handle_rig import KEY as WORLD_KEY
from operations.handle_rig import RUNNING_DOC, World, world
from operations.held_support import steps_for
from operations.runs_doc_support import document_of
from operations.status_support import recorded_run
from operations.ways import DOOR, LOCAL, steps_on, store_for
from operations.work_support import CONFIG, LOGS, Rig, key_n, open_rig

STORED = MachineReportOutcome.STORED
SUPERSEDED = MachineReportOutcome.SUPERSEDED
SECOND = timedelta(seconds=1)
RUNNING = "run-20261111-p6-fe470d63"


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    let_reports_be_due(opened.store)
    yield opened
    opened.store.close()


def _going(run_id: str) -> RunsDocument:
    """A document in which ``run_id`` runs again, so its old pause is over."""
    return document_of(
        replace(recorded_run(RUNNING), run_id=run_id, working_directory=None)
    )


def _claimed(steps: Steps) -> str:
    items = steps.run(CLAIM_WORK, ClaimWorkRequest(logs_dir=LOGS)).items
    (claim_id,) = [i.claim_id for i in items if isinstance(i, ReportMachineItem)]
    return claim_id


def _report(steps: Steps, claim_id: str, runs: RunsDocument) -> MachineReportOutcome:
    request = MachineReportRequest(claim_id=claim_id, runs=runs)
    return steps.run(MACHINE_REPORT, request).outcome


def _waiting(rig: Rig, number: int) -> QuestionKey:
    """A question waiting on the PM, recorded at the rig's present time."""
    key = key_n(number)
    with rig.store.write() as transaction:
        insert_question(transaction, waiting_question(key), now=rig.now)
    return key


def _question(store: Store, key: QuestionKey) -> QuestionRecord:
    with store.read() as transaction:
        row = get_question(transaction, key)
    assert row is not None
    return row


def _stored(rig: Rig) -> MachineRuns | None:
    with rig.store.read() as transaction:
        return get_machine_runs(transaction, rig.local.machine_id)


def _problem(rig: Rig) -> object:
    with rig.store.read() as transaction:
        row = transaction.execute(
            "SELECT report_problem FROM machines WHERE machine_id = ?",
            (rig.local.machine_id,),
        ).fetchone()
    return row[0]


@pytest.mark.parametrize("way", [LOCAL, DOOR])
def test_a_question_whose_run_was_resumed_by_hand_is_closed_with_no_status(
    tmp_path: Path, way: str
) -> None:
    clock = [NOW]
    with store_for(way, tmp_path) as (store, hub_rig):
        if hub_rig is not None:
            hub_rig.follows = lambda: clock[0]
        else:
            seed_members(store)
        let_reports_be_due(store)
        member_id = _any_member(store)
        with store.write() as transaction:
            insert_question(
                transaction,
                waiting_question(key_n(1), member_id=member_id),
                now=clock[0],
            )
        clock[0] += SECOND
        steps = steps_on(way, store, StepEdges(lambda: clock[0], lambda: CONFIG))

        assert _report(steps, _claimed(steps), _going("run-1")) is STORED

        row = _question(store, key_n(1))
        assert (row.state, row.closed_reason) == (
            QuestionState.CLOSED,
            ClosedReason.RUN_MOVED_ON,
        )


def _any_member(store: Store) -> str:
    with store.read() as transaction:
        row = transaction.execute("SELECT project_id FROM members").fetchone()
    return str(row[0])


def test_a_question_recorded_while_the_runs_were_being_read_stays_open(
    rig: Rig,
) -> None:
    before = _waiting(rig, 1)
    rig.advance(SECOND)
    claim_id = _claimed(rig.steps())
    at_the_claim = _waiting(rig, 2)
    rig.advance(SECOND)
    after = _waiting(rig, 3)
    runs = RunsDocument(absent_runs=("run-1", "run-2", "run-3"))

    assert _report(rig.steps(), claim_id, runs) is STORED

    assert _question(rig.store, before).state is QuestionState.CLOSED
    assert _question(rig.store, before).closed_reason is ClosedReason.RUN_GONE
    assert _question(rig.store, at_the_claim).state is QuestionState.WAITING_ON_PM
    assert _question(rig.store, after).state is QuestionState.WAITING_ON_PM


def test_a_run_the_listing_missed_whose_file_is_there_closes_nothing(rig: Rig) -> None:
    key = _waiting(rig, 1)
    rig.advance(SECOND)

    assert _report(rig.steps(), _claimed(rig.steps()), RunsDocument()) is STORED

    assert _question(rig.store, key).state is QuestionState.WAITING_ON_PM


def test_status_storing_the_runs_while_a_child_reads_supersedes_the_child(
    rig: Rig,
) -> None:
    key = _waiting(rig, 1)
    rig.advance(SECOND)
    claim_id = _claimed(rig.steps())
    rig.advance(SECOND)
    assert store_calling_runs(rig.store, _going("run-9"), rig.now) is None
    stored = _stored(rig)

    assert _report(rig.steps(), claim_id, _going("run-1")) is SUPERSEDED

    assert _stored(rig) == stored
    assert _question(rig.store, key).state is QuestionState.WAITING_ON_PM


def test_a_repeat_of_a_stored_report_is_superseded(rig: Rig) -> None:
    claim_id = _claimed(rig.steps())

    assert _report(rig.steps(), claim_id, RunsDocument()) is STORED
    assert _report(rig.steps(), claim_id, _going("run-1")) is SUPERSEDED


def test_a_claim_id_that_was_never_given_is_superseded(rig: Rig) -> None:
    assert _report(rig.steps(), "nobody", RunsDocument()) is SUPERSEDED
    assert _stored(rig) is None


def test_a_problem_keeps_the_last_good_report_and_the_next_good_one_clears_it(
    rig: Rig,
) -> None:
    interval = timedelta(seconds=CONFIG.machine_report_seconds)
    key = _waiting(rig, 1)
    rig.advance(SECOND)
    good = document_of(replace(recorded_run(RUNNING), working_directory=None))
    assert _report(rig.steps(), _claimed(rig.steps()), good) is STORED
    stored = _stored(rig)
    rig.advance(interval)
    missing = RunsDocument(listing_problem="`sq` was not found on PATH")

    assert _report(rig.steps(), _claimed(rig.steps()), missing) is STORED

    assert _stored(rig) == stored
    assert _problem(rig) == "`sq` was not found on PATH"
    assert _question(rig.store, key).state is QuestionState.WAITING_ON_PM
    rig.advance(interval)
    assert _report(rig.steps(), _claimed(rig.steps()), good) is STORED
    assert _problem(rig) is None


def test_an_answer_for_a_run_resumed_by_hand_is_left_to_its_machines_first_call(
    tmp_path: Path,
) -> None:
    """The machine was off; its run was resumed by hand. The report leaves the answer,
    and the resume the same call claimed records it ``not_delivered``."""
    with world(tmp_path, paused_polls=(RUNNING_DOC,)) as w:
        let_reports_be_due(w.store)
        seq = _answered(w)
        items = steps_for(w).run(CLAIM_WORK, ClaimWorkRequest(logs_dir=LOGS)).items
        resume, report = items
        assert isinstance(resume, ResumeItem)
        assert isinstance(report, ReportMachineItem)

        assert (
            _report(steps_for(w), report.claim_id, _going(WORLD_KEY.run_id)) is STORED
        )

        assert _outcome(w, seq) is None
        run_resume(steps_for(w), w.deps, resume.answer_seq, resume.claim_id)
        assert _outcome(w, seq) is ResumeOutcome.NOT_DELIVERED


def _answered(w: World) -> int:
    earlier = w.deps.clock() - timedelta(hours=1)
    with w.store.write() as transaction:
        insert_question(
            transaction,
            waiting_question(WORLD_KEY, member_id=w.member.project_id),
            now=earlier,
        )
        return add_pm_answer(transaction, WORLD_KEY, "teal", now=earlier, via=None)


def _outcome(w: World, seq: int) -> ResumeOutcome | None:
    with w.store.read() as transaction:
        answer = get_answer(transaction, seq)
    assert answer is not None
    return answer.resume_outcome
