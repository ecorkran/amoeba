"""``work_waiting``: each row of D10's table, true and false (slice 262, 6.1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from report_hold import let_reports_be_due, store_rules, store_whole_report
from store.question_support import MEMBER_ID, insert_held_row
from store.seed import mark_wake_wanted
from store.user_message_support import SESSION, beat, end_message, write_message

from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.status_machines import store_calling_runs
from amoeba.operations.steps.resume import ResumeClaimed, claim_resume
from amoeba.store.answers import record_resume
from amoeba.store.held_questions import mark_start_attempted
from amoeba.store.vocabulary import QuestionState, ResumeOutcome, UserMessageState
from operations.work_support import (
    CONFIG,
    PAUSE_LIMIT,
    RESUME_LIMIT,
    START_WAIT,
    Rig,
    answered_question,
    claimed_row,
    held_row,
    key_n,
    open_rig,
    seed_as,
    wakeable_member,
)

SECOND = timedelta(seconds=1)
REPORT_INTERVAL = timedelta(seconds=CONFIG.machine_report_seconds)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    yield opened
    opened.store.close()


def test_a_store_with_no_work_has_none(rig: Rig) -> None:
    assert not rig.waiting()


def test_an_answer_with_no_outcome_and_no_claim_is_a_resume_waiting(rig: Rig) -> None:
    answered_question(rig, 1)

    assert rig.waiting()


def test_a_resume_claim_blocks_the_flag_until_it_is_the_limit_old(rig: Rig) -> None:
    seq = answered_question(rig, 1)
    with rig.store.write() as transaction:
        claim = claim_resume(transaction, seq, rig.now, RESUME_LIMIT.total_seconds())
    assert isinstance(claim, ResumeClaimed)

    rig.advance(RESUME_LIMIT - SECOND)
    assert not rig.waiting()
    rig.advance(SECOND)

    assert rig.waiting()


def test_a_refused_resume_is_not_work(rig: Rig) -> None:
    seq = answered_question(rig, 1)
    with rig.store.write() as transaction:
        record_resume(
            transaction,
            seq,
            ResumeOutcome.REFUSED,
            detail="why",
            log=None,
            at=rig.now,
            claim_id=None,
        )

    assert not rig.waiting()


@pytest.mark.parametrize("final", [ResumeOutcome.RESUMED, ResumeOutcome.NOT_DELIVERED])
def test_a_resume_with_a_final_outcome_is_not_work(
    rig: Rig, final: ResumeOutcome
) -> None:
    seq = answered_question(rig, 1)
    with rig.store.write() as transaction:
        record_resume(
            transaction, seq, final, detail=None, log=None, at=rig.now, claim_id=None
        )

    assert not rig.waiting()


def test_a_held_question_whose_request_is_done_is_work_and_an_open_one_is_not(
    rig: Rig,
) -> None:
    held_row(rig, 1, "request-open", done=False)
    assert not rig.waiting()

    held_row(rig, 2, "request-done", done=True)

    assert rig.waiting()


def test_a_held_question_started_within_the_wait_is_not_work_until_it_has_passed(
    rig: Rig,
) -> None:
    key = held_row(rig, 1, "request-done", done=True)
    with rig.store.write() as transaction:
        assert mark_start_attempted(
            transaction, key, rig.now, None, QuestionState.WAITING_ON_REQUEST
        )

    rig.advance(START_WAIT - SECOND)
    assert not rig.waiting()
    rig.advance(SECOND)

    assert rig.waiting()


def test_a_held_question_whose_request_is_gone_is_work(rig: Rig) -> None:
    held_row(rig, 1, "request-gone", done=False)
    with rig.store.write() as transaction:
        transaction.execute("PRAGMA foreign_keys = OFF")
        transaction.execute("DELETE FROM messages WHERE message_id = 'request-gone'")

    assert rig.waiting()


@pytest.mark.parametrize("state", list(UserMessageState))
def test_a_held_question_that_names_a_message_of_the_users_is_work(
    rig: Rig, state: UserMessageState
) -> None:
    """It names no request, whatever became of the message (386, D3)."""
    with rig.store.write() as transaction:
        beat(transaction, SESSION, member_id=MEMBER_ID, now=rig.now)
        named = write_message(transaction, member_id=MEMBER_ID, now=rig.now)
        if state is not UserMessageState.OPEN:
            end_message(transaction, named, state, rig.now)
        insert_held_row(transaction, key_n(1), request_id=named)

    assert rig.waiting()


def test_a_claim_is_work_once_stale_and_not_before(rig: Rig) -> None:
    claimed_row(rig, 1)

    rig.advance(PAUSE_LIMIT - SECOND)
    assert not rig.waiting()
    rig.advance(SECOND)

    assert rig.waiting()


def test_a_stale_claim_started_within_the_wait_is_not_work(rig: Rig) -> None:
    key = claimed_row(rig, 1)
    rig.advance(PAUSE_LIMIT)
    with rig.store.write() as transaction:
        assert mark_start_attempted(
            transaction, key, rig.now, None, QuestionState.CLAIMED
        )

    assert not rig.waiting()
    rig.advance(START_WAIT)
    assert rig.waiting()


def test_a_wake_due_for_a_member_with_a_wakeable_checkout_here_is_work(
    rig: Rig,
) -> None:
    wakeable_member(rig)

    assert rig.waiting()


def test_no_mark_or_a_wake_command_elsewhere_is_no_wake_work(rig: Rig) -> None:
    with rig.store.write() as transaction:
        mark_wake_wanted(transaction, "member-b", rig.now)
    assert not rig.waiting()  # a mark, but no wakeable checkout on this machine


def test_another_machines_rows_are_not_this_machines_work(rig: Rig) -> None:
    seed_as(rig, rig.beta, lambda: answered_question(rig, 1))
    seed_as(rig, rig.beta, lambda: claimed_row(rig, 2))
    rig.advance(PAUSE_LIMIT)

    assert not rig.waiting()
    assert rig.waiting(rig.beta)


# --- the machine's report, due for its runs or its rules (385 D3) ------------------


def test_a_report_is_due_for_either_part_that_is_an_interval_old(rig: Rig) -> None:
    let_reports_be_due(rig.store)
    store_whole_report(rig.store, rig.now)
    assert not rig.waiting(), "both parts are fresh"

    rig.advance(REPORT_INTERVAL)
    assert store_calling_runs(rig.store, RunsDocument(), rig.now) is None
    assert rig.waiting(), "the rules are an interval old"

    store_rules(rig.store, rig.now)
    assert not rig.waiting()

    rig.advance(REPORT_INTERVAL)
    store_rules(rig.store, rig.now)
    assert rig.waiting(), "the runs are an interval old"


def test_a_claim_within_the_interval_holds_off_both_parts(rig: Rig) -> None:
    let_reports_be_due(rig.store)
    rig.claim()

    rig.advance(REPORT_INTERVAL - SECOND)
    assert not rig.waiting(), "neither part ever arrived, but the claim is fresh"
    rig.advance(SECOND)

    assert rig.waiting(), "a claim whose child sent nothing runs out"


def test_status_run_every_half_interval_does_not_hold_the_rules_off(rig: Rig) -> None:
    let_reports_be_due(rig.store)
    due: list[bool] = []

    for _ in range(6):
        assert store_calling_runs(rig.store, RunsDocument(), rig.now) is None
        due.append(rig.waiting())
        if due[-1]:
            rig.claim()
            store_rules(rig.store, rig.now)
        rig.advance(REPORT_INTERVAL / 2)

    assert due == [True, False] * 3, "once an interval, for the rules"
