"""The sweep and Amoeba's notices: one for each question that closes by age, and the
prune (slice 324, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.case_values import CaseClosedReason, CaseNeeds, CaseState
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.message_sweep import sweep, sweep_due
from amoeba.store.row_values import encode_timestamp
from amoeba.store.session_notices import NewNotice, SessionNotice, notices_of_session
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import delete_session, get_session
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import NoticeEvent, ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
from store.case_support import CONVERSATION, case_row, insert_case_row
from store.message_support import ADDRESSEE, NOW, SENDER, count, seed_members
from store.sweep_support import TIMES
from store.user_message_support import SESSION, STALE, beat

RETENTION_DAYS = 30
TICK = timedelta(microseconds=1)
QUESTION = "Teal or red for the button?"
ASKED = "Which one should I take?"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
            _session_in(transaction, CONVERSATION)
        yield opened


def _session_in(
    transaction: Transaction, conversation: str, *, door_version: int = DOOR_VERSION
) -> None:
    beat(transaction, door_version=door_version)
    session = get_session(transaction, SESSION)
    assert session is not None
    add_report(
        transaction,
        session,
        state=SessionState.WAITING,
        line=None,
        source=ReportSource.HOOK,
        hook_order=1,
        conversation_id=conversation,
        now=NOW,
    )


def _case(store: Store, state: CaseState = CaseState.FOR_PM, **columns: object) -> int:
    """A case that closes by age now, unless ``columns`` say otherwise."""
    row = {"asked": ASKED, "closes_at": encode_timestamp(NOW), **columns}
    with store.write() as transaction:
        return insert_case_row(transaction, case_row(state, **row))


def _sweep(store: Store, now: datetime = NOW) -> None:
    with store.write() as transaction:
        sweep(transaction, now, RETENTION_DAYS, TIMES)


def _due(store: Store, now: datetime) -> bool:
    with store.read() as transaction:
        return sweep_due(transaction, now, RETENTION_DAYS, TIMES)


def _notices(store: Store) -> tuple[SessionNotice, ...]:
    with store.read() as transaction:
        return notices_of_session(transaction, SESSION, None)


def _closed_reasons(store: Store) -> list[str]:
    with store.read() as transaction:
        rows = transaction.execute("SELECT closed_reason FROM cases ORDER BY case_id")
        return [str(row[0]) for row in rows]


def test_a_question_that_closes_by_age_is_told_to_its_session_once(
    store: Store,
) -> None:
    number = _case(store, needs=CaseNeeds.DECISION.value, question=QUESTION)

    _sweep(store)
    _sweep(store)

    told = NewNotice(
        case_id=number,
        event=NoticeEvent.AGED,
        member_id=ADDRESSEE,
        session_id=SESSION,
        machine=LOCAL_MACHINE_NAME,
        question=QUESTION,
        words="",
    )
    assert _notices(store) == (SessionNotice(f"case:{number}:aged", told, NOW),)
    assert _closed_reasons(store) == [CaseClosedReason.AGED.value]


def test_a_judgement_that_lapsed_and_aged_in_one_pass_is_told_with_its_line(
    store: Store,
) -> None:
    due = encode_timestamp(NOW)
    number = _case(store, CaseState.JUDGING, judge_by=due)

    _sweep(store)

    (notice,) = _notices(store)
    assert (notice.notice.case_id, notice.notice.question) == (number, ASKED)


def test_a_case_that_asked_nothing_or_is_not_due_tells_nobody(store: Store) -> None:
    _case(store, needs=CaseNeeds.NOTHING.value)
    _case(store, closes_at=encode_timestamp(NOW + TICK))

    _sweep(store)

    assert _notices(store) == ()


def test_a_case_whose_session_is_not_there_tells_nobody(store: Store) -> None:
    _case(store, conversation_id="conversation-of-none")
    _sweep(store)
    assert _notices(store) == ()

    _case(store)
    _sweep(store, NOW + STALE)
    assert _notices(store) == ()

    _case(store)
    with store.write() as transaction:
        delete_session(transaction, SESSION)
    _sweep(store)
    assert _notices(store) == ()
    assert _closed_reasons(store) == [CaseClosedReason.AGED.value] * 3


def test_a_session_on_another_door_version_has_a_notice_that_ends_by_age(
    store: Store,
) -> None:
    """The hub refuses that session's calls, so nobody reads it."""
    with store.write() as transaction:
        _session_in(transaction, CONVERSATION, door_version=DOOR_VERSION - 1)
    _case(store)

    _sweep(store)
    assert len(_notices(store)) == 1

    _sweep(store, NOW + timedelta(days=RETENTION_DAYS) + TICK)
    assert _notices(store) == ()


def test_a_notice_is_pruned_with_its_delivery_and_not_before(store: Store) -> None:
    _case(store, expires_at=encode_timestamp(NOW + timedelta(days=365)))
    _sweep(store)
    kept_until = NOW + timedelta(days=RETENTION_DAYS)
    # The session's old reports would be due too.
    with store.write() as transaction:
        transaction.execute("DELETE FROM session_reports")

    assert not _due(store, kept_until)
    _sweep(store, kept_until)
    assert len(_notices(store)) == 1

    assert _due(store, kept_until + TICK)
    _sweep(store, kept_until + TICK)
    with store.read() as transaction:
        assert count(transaction, "messages") == 0
        assert count(transaction, "deliveries") == 0
