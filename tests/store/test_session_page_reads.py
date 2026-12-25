"""The store reads behind one session's page (slice 382, D1, D3, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from hub.call_support import machine_with_token
from store_open import open_local_store

from amoeba.store.machines import ActingMachine, the_owner
from amoeba.store.models import Session
from amoeba.store.questions import member_questions_on_machine
from amoeba.store.said import NewSaid, record_said, said_of_reported_conversations
from amoeba.store.session_reports import add_report, reports_of_session
from amoeba.store.sessions import session_machine_id, upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import QuestionState, ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
from store.message_support import ADDRESSEE, NOW, SENDER, seed_members
from store.seed import insert_question

LATER = NOW + timedelta(days=30)
MANY = 100


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
        yield opened


def _session(session_id: str = "one") -> Session:
    return Session(
        session_id=session_id,
        member_id=ADDRESSEE,
        client="claude-code",
        directory="/work",
        started_at=NOW,
        heartbeat_at=NOW,
        push_confirmed_at=None,
        client_version="9.9.9",
        door_version=DOOR_VERSION,
    )


def _report(
    store: Store, line: str, conversation: str | None = None, session_id: str = "one"
) -> None:
    with store.write() as transaction:
        add_report(
            transaction,
            _session(session_id),
            state=SessionState.WORKING,
            line=line,
            source=ReportSource.HOOK,
            hook_order=1,
            conversation_id=conversation,
            now=NOW,
        )


def _say(store: Store, conversation: str, entry: str, *, expired: bool = False) -> None:
    new = NewSaid(conversation, entry, None, "/work", entry, False, None, False)
    expires_at = NOW if expired else LATER
    with store.write() as transaction:
        record_said(transaction, new, now=NOW, expires_at=expires_at)


def _words(store: Store, session_id: str = "one", limit: int = MANY) -> list[str]:
    with store.read() as transaction:
        found = said_of_reported_conversations(transaction, session_id, NOW, limit)
    return [record.text for record in found]


def _ask(
    store: Store,
    run_id: str,
    state: QuestionState,
    minutes: int,
    member_id: str = ADDRESSEE,
) -> None:
    waits = state is QuestionState.WAITING_ON_PM
    with store.write() as transaction:
        insert_question(
            transaction,
            run_id=run_id,
            paused_at="2026-11-09T11:00:00Z",
            member_id=member_id,
            question="Which?",
            checkout="/work",
            state=state,
            answering_run_id="answering-1" if state is QuestionState.CLAIMED else None,
            waiting_reason="answer_limit_reached" if waits else None,
            claimed_at=NOW,
            updated_at=NOW + timedelta(minutes=minutes),
        )


def _become_beta(store: Store) -> int:
    """Act as a second machine from here on; its id."""
    with store.write() as transaction:
        machine_with_token(transaction, "beta", "b" * 64, NOW)
        (machine_id,) = transaction.execute(
            "SELECT machine_id FROM machines WHERE name = 'beta'"
        ).fetchone()
        beta = ActingMachine(int(machine_id), the_owner(transaction))
    store.act_as(beta)
    return beta.machine_id


def _local_id(store: Store) -> int:
    with store.read() as transaction:
        return transaction.acting("machines").machine_id


# --- reports ------------------------------------------------------------------------


def test_reports_come_newest_first_and_stop_at_the_limit(store: Store) -> None:
    for line in ("first", "second", "third"):
        _report(store, line)
    _report(store, "another session's", session_id="two")

    with store.read() as transaction:
        found = reports_of_session(transaction, "one", 2)
        none = reports_of_session(transaction, "unknown", 2)

    assert [report.line for report in found] == ["third", "second"]
    assert none == ()


# --- words --------------------------------------------------------------------------


def test_words_of_every_conversation_the_reports_name_come_back(store: Store) -> None:
    _report(store, "before /clear", "talk-1")
    for number in range(5):
        _report(store, f"after {number}", "talk-2")
    _report(store, "the agent's own")
    _report(store, "another session's", "talk-3", session_id="two")
    for conversation in ("talk-1", "talk-2", "talk-3", "talk-4"):
        _say(store, conversation, f"said in {conversation}")

    assert _words(store) == ["said in talk-2", "said in talk-1"]
    assert _words(store, limit=1) == ["said in talk-2"]
    assert _words(store, "two") == ["said in talk-3"]


def test_a_report_with_no_conversation_ties_no_words(store: Store) -> None:
    _report(store, "the agent's own")
    _say(store, "talk-1", "said")

    assert _words(store) == []


def test_an_expired_word_is_left_out_and_not_deleted(store: Store) -> None:
    _report(store, "working", "talk-1")
    _say(store, "talk-1", "expired", expired=True)
    _say(store, "talk-1", "kept")

    assert _words(store) == ["kept"]

    with store.read() as transaction:
        rows = transaction.execute("SELECT text FROM said_records").fetchall()
    assert [row[0] for row in rows] == ["expired", "kept"]


# --- questions ----------------------------------------------------------------------


def test_open_questions_come_before_newer_ended_ones(store: Store) -> None:
    _ask(store, "old-waiting", QuestionState.WAITING_ON_PM, 0)
    _ask(store, "claimed", QuestionState.CLAIMED, 5)
    _ask(store, "answered", QuestionState.ANSWERED, 10)
    _ask(store, "closed", QuestionState.CLOSED, 20)

    local = _local_id(store)
    with store.read() as transaction:
        found = member_questions_on_machine(transaction, ADDRESSEE, local)

    assert [question.key.run_id for question in found] == [
        "claimed",
        "old-waiting",
        "closed",
        "answered",
    ]


def test_another_members_and_another_machines_questions_are_left_out(
    store: Store,
) -> None:
    local = _local_id(store)
    _ask(store, "mine", QuestionState.ANSWERED, 0)
    _ask(store, "another-members", QuestionState.ANSWERED, 0, SENDER)
    beta = _become_beta(store)
    _ask(store, "on-beta", QuestionState.ANSWERED, 0)

    with store.read() as transaction:
        here = member_questions_on_machine(transaction, ADDRESSEE, local)
        there = member_questions_on_machine(transaction, ADDRESSEE, beta)

    assert [question.key.run_id for question in here] == ["mine"]
    assert [question.key.run_id for question in there] == ["on-beta"]


# --- the machine --------------------------------------------------------------------


def test_the_machine_of_a_session_is_its_rows(store: Store) -> None:
    beta = _become_beta(store)
    with store.write() as transaction:
        upsert_session(transaction, _session())

    with store.read() as transaction:
        assert session_machine_id(transaction, "one") == beta
        assert session_machine_id(transaction, "unknown") is None
