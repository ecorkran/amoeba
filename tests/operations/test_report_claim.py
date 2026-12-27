"""When a machine's report is due, for its runs or its rules, and who claims it (slice
383, D6; slice 385, D3)."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from report_hold import let_reports_be_due, store_whole_report
from store_open import open_local_store

from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.status_machines import store_calling_runs
from amoeba.operations.steps.dispatch import StepEdges, run_step
from amoeba.operations.steps.limits import MAX_WORK_PER_CLAIM
from amoeba.operations.steps.models import CLAIM_WORK
from amoeba.operations.steps.models_work import ClaimWorkReply, ReportMachineItem
from amoeba.store.machine_runs import ReportClaim, report_claim_of
from operations.work_support import CONFIG, LOGS, Rig, answered_question, open_rig

SECOND = timedelta(seconds=1)
INTERVAL = timedelta(seconds=CONFIG.machine_report_seconds)
SESSIONS = 5


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    let_reports_be_due(opened.store)
    yield opened
    opened.store.close()


def _claim(rig: Rig) -> ReportClaim | None:
    with rig.store.read() as transaction:
        return report_claim_of(transaction, rig.local.machine_id)


def _store_runs(rig: Rig) -> None:
    """What ``status`` stores: the runs, and no rules."""
    assert store_calling_runs(rig.store, RunsDocument(), rig.now) is None


def test_a_machine_that_never_reported_has_one_due_at_its_first_call(rig: Rig) -> None:
    assert rig.waiting()

    (item,) = rig.claim().items

    assert isinstance(item, ReportMachineItem)
    assert _claim(rig) == ReportClaim(claim_id=item.claim_id, claimed_at=rig.now)


def test_a_claim_holds_the_next_off_for_one_interval_and_a_killed_child_is_replaced(
    rig: Rig,
) -> None:
    (first,) = rig.claim().items
    assert not rig.waiting()

    rig.advance(INTERVAL - SECOND)
    assert not rig.waiting()
    assert rig.claim().items == ()
    rig.advance(SECOND)

    assert rig.waiting()
    (second,) = rig.claim().items
    assert second != first


def test_a_stored_report_is_due_again_one_interval_later(rig: Rig) -> None:
    store_whole_report(rig.store, rig.now)

    rig.advance(INTERVAL - SECOND)
    assert not rig.waiting()
    rig.advance(SECOND)

    assert rig.waiting()


def test_the_newer_of_the_report_and_the_claim_counts(rig: Rig) -> None:
    rig.claim()
    rig.advance(INTERVAL - SECOND)
    store_whole_report(rig.store, rig.now)
    rig.advance(SECOND)

    assert not rig.waiting(), "the claim is old but the report is not"


def test_status_storing_the_runs_ends_the_claim(rig: Rig) -> None:
    rig.claim()
    assert _claim(rig) is not None

    _store_runs(rig)

    assert _claim(rig) is None


def test_another_machines_report_does_not_count(rig: Rig) -> None:
    store_whole_report(rig.store, rig.now)

    assert not rig.waiting()
    assert rig.waiting(rig.beta)


def test_the_report_is_handed_out_after_everything_else(rig: Rig) -> None:
    for number in range(1, MAX_WORK_PER_CLAIM + 2):
        answered_question(rig, number)

    first, second = rig.claim().items, rig.claim().items

    assert [item.kind for item in first] == ["resume"] * MAX_WORK_PER_CLAIM
    assert [item.kind for item in second] == ["resume", "report_machine"]


def test_a_claim_with_no_room_leaves_the_report_due(rig: Rig) -> None:
    for number in range(1, MAX_WORK_PER_CLAIM + 1):
        answered_question(rig, number)

    assert len(rig.claim().items) == MAX_WORK_PER_CLAIM

    assert _claim(rig) is None
    assert rig.waiting()


def test_of_five_sessions_claiming_at_once_one_gets_the_report(tmp_path: Path) -> None:
    path = tmp_path / "amoeba.sqlite3"
    rig = open_rig(path)
    let_reports_be_due(rig.store)
    now = rig.now
    rig.store.close()
    barrier = threading.Barrier(SESSIONS)
    replies: list[ClaimWorkReply] = []

    def call() -> None:
        with open_local_store(path) as mine:
            barrier.wait()
            reply = run_step(
                CLAIM_WORK.name,
                mine,
                {"logs_dir": LOGS},
                StepEdges(lambda: now, lambda: CONFIG),
            )
            assert isinstance(reply, ClaimWorkReply)
            replies.append(reply)

    threads = [threading.Thread(target=call) for _ in range(SESSIONS)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(replies) == SESSIONS
    assert [item.kind for reply in replies for item in reply.items] == [
        "report_machine"
    ]
