"""The store reads behind ``needs_you`` (slice 383, D1): each with rows in and out."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.machines import acting_machine_id
from amoeba.store.models import QuestionKey, Session
from amoeba.store.programs import remove_member
from amoeba.store.questions import (
    add_pm_answer,
    insert_question,
    record_resume,
    refused_questions,
    waiting_questions,
)
from amoeba.store.session_reports import add_report, waiting_live_sessions
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door, ReportSource, ResumeOutcome, SessionState
from amoeba.store.work import resume_work
from amoeba.wire.times import DOOR_VERSION
from store.question_support import (
    MEMBER_ID,
    NOW,
    OTHER_MEMBER_ID,
    claimed_question,
    seed_members,
    waiting_question,
)

STALE_SECONDS = 90.0
CLAIM_SECONDS = 600.0
ANSWERED_AT = NOW + timedelta(minutes=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_members(opened)
        yield opened


def _key(run_id: str) -> QuestionKey:
    return QuestionKey(run_id, "2026-11-10T08:00:00+00:00")


def _answer(store: Store, key: QuestionKey, outcome: ResumeOutcome | None) -> int:
    with store.write() as transaction:
        seq = add_pm_answer(transaction, key, "teal", now=ANSWERED_AT, via=Door.CLI)
        if outcome is not None:
            assert record_resume(
                transaction,
                seq,
                outcome,
                detail="why",
                log=None,
                at=ANSWERED_AT,
                claim_id=None,
            )
    return seq


def test_waiting_questions_are_every_members_and_no_other_state(store: Store) -> None:
    with store.write() as transaction:
        insert_question(
            transaction, waiting_question(_key("late")), now=NOW + timedelta(minutes=1)
        )
        insert_question(
            transaction,
            waiting_question(_key("early"), member_id=OTHER_MEMBER_ID),
            now=NOW,
        )
        insert_question(transaction, claimed_question(_key("claimed")), now=NOW)
        insert_question(transaction, waiting_question(_key("answered")), now=NOW)
    _answer(store, _key("answered"), None)

    with store.read() as transaction:
        found = waiting_questions(transaction)

    assert [item.key.run_id for item in found] == ["early", "late"]


def test_refused_questions_go_by_the_latest_answer(store: Store) -> None:
    runs = ("refused", "again", "resumed", "pending", "waiting")
    with store.write() as transaction:
        for run_id in runs:
            insert_question(transaction, waiting_question(_key(run_id)), now=NOW)
    seq = _answer(store, _key("refused"), ResumeOutcome.REFUSED)
    _answer(store, _key("again"), ResumeOutcome.REFUSED)
    _answer(store, _key("again"), None)
    _answer(store, _key("resumed"), ResumeOutcome.RESUMED)
    _answer(store, _key("pending"), None)

    with store.read() as transaction:
        found = refused_questions(transaction)

    assert [(question.key.run_id, answer.seq) for question, answer in found] == [
        ("refused", seq)
    ]
    assert found[0][0].member_id == MEMBER_ID
    assert found[0][1].resume_detail == "why"


def _serve(
    store: Store,
    session_id: str,
    *states: SessionState,
    member_id: str = MEMBER_ID,
    beat_seconds_ago: float = 0,
) -> None:
    session = Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory="/work/a",
        started_at=NOW,
        heartbeat_at=NOW - timedelta(seconds=beat_seconds_ago),
        push_confirmed_at=None,
        client_version="9.9.9",
        door_version=DOOR_VERSION,
    )
    with store.write() as transaction:
        upsert_session(transaction, session)
        for state in states:
            add_report(
                transaction,
                session,
                state=state,
                line=f"{state} line",
                source=ReportSource.AGENT,
                hook_order=None,
                conversation_id=None,
                now=NOW,
            )


def test_waiting_live_sessions_go_by_the_newest_report_of_a_live_one(
    store: Store,
) -> None:
    waiting, working = SessionState.WAITING, SessionState.WORKING
    _serve(store, "waits", working, waiting)
    _serve(store, "went-on", waiting, working)
    _serve(store, "never-said")
    _serve(store, "gone", waiting, beat_seconds_ago=STALE_SECONDS)

    with store.read() as transaction:
        found = waiting_live_sessions(transaction, NOW, STALE_SECONDS)

    assert [(session.session_id, report.line) for session, report in found] == [
        ("waits", "waiting line")
    ]


def test_a_removed_members_waiting_session_is_left_out(store: Store) -> None:
    _serve(store, "kept", SessionState.WAITING)
    _serve(store, "left", SessionState.WAITING, member_id=OTHER_MEMBER_ID)
    with store.write() as transaction:
        assert remove_member(transaction, OTHER_MEMBER_ID, NOW)

    with store.read() as transaction:
        found = waiting_live_sessions(transaction, NOW, STALE_SECONDS)

    assert [session.session_id for session, _ in found] == ["kept"]


def test_resume_work_names_the_question_and_when_it_was_answered(store: Store) -> None:
    with store.write() as transaction:
        insert_question(transaction, waiting_question(_key("run")), now=NOW)
    _answer(store, _key("run"), None)

    with store.read() as transaction:
        (work,) = resume_work(
            transaction, acting_machine_id(transaction), NOW, CLAIM_SECONDS
        )

    assert QuestionKey(work.run_id, work.paused_at) == _key("run")
    assert (work.member_id, work.recorded_at) == (MEMBER_ID, ANSWERED_AT)
