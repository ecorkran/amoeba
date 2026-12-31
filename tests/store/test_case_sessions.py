"""Which session a case belongs to, in both directions (slice 324, D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_session_reports
from amoeba.store.case_sessions import conversation_of, live_session_of
from amoeba.store.programs import remove_member
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import delete_session, get_session
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ReportSource, SessionState
from store.message_support import ADDRESSEE, NOW, SENDER, seed_members
from store.user_message_support import (
    OTHER_SESSION,
    SESSION,
    STALE,
    STALE_SECONDS,
    beat,
)

OLD = "conversation-old"
NEW = "conversation-new"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
            beat(transaction)
            beat(transaction, OTHER_SESSION, member_id=SENDER)
        yield opened


def _report(
    transaction: Transaction, conversation_id: str | None, session_id: str = SESSION
) -> None:
    """A report of the hook's, or of the agent's own, which names no conversation."""
    session = get_session(transaction, session_id)
    assert session is not None
    by_hook = conversation_id is not None
    add_report(
        transaction,
        session,
        state=SessionState.WAITING,
        line=None,
        source=ReportSource.HOOK if by_hook else ReportSource.AGENT,
        hook_order=1 if by_hook else None,
        conversation_id=conversation_id,
        now=NOW,
    )


def _session_of(transaction: Transaction, conversation_id: str) -> str | None:
    found = live_session_of(transaction, conversation_id, NOW, STALE_SECONDS)
    return None if found is None else found.session_id


def test_a_session_and_its_conversation_name_each_other(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, NEW)
        # The agent's own reports name none and change nothing.
        _report(transaction, None)

        assert conversation_of(transaction, SESSION) == NEW
        assert _session_of(transaction, NEW) == SESSION


def test_after_clear_the_old_conversation_has_no_session(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, OLD)
        _report(transaction, NEW)

        assert conversation_of(transaction, SESSION) == NEW
        assert _session_of(transaction, OLD) is None
        assert _session_of(transaction, NEW) == SESSION


def test_a_session_that_named_no_conversation_has_none(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, None)

        assert conversation_of(transaction, SESSION) is None
        assert conversation_of(transaction, OTHER_SESSION) is None
        assert _session_of(transaction, NEW) is None


def test_the_newest_of_two_that_named_one_conversation_has_it(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, NEW, OTHER_SESSION)
        _report(transaction, NEW)

        assert _session_of(transaction, NEW) == SESSION


def test_a_session_that_ended_or_went_quiet_is_none(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, NEW)
        _report(transaction, OLD, OTHER_SESSION)

        assert live_session_of(transaction, NEW, NOW + STALE, STALE_SECONDS) is None
        delete_session(transaction, SESSION)
        assert _session_of(transaction, NEW) is None
        assert _session_of(transaction, OLD) == OTHER_SESSION


def test_a_removed_members_session_is_none(store: Store) -> None:
    with store.write() as transaction:
        _report(transaction, NEW)
        assert remove_member(transaction, ADDRESSEE, NOW + timedelta(seconds=1))

        assert _session_of(transaction, NEW) is None


@pytest.mark.parametrize(
    ("statement", "index"),
    [
        (
            sql_session_reports.SELECT_CONVERSATION_OF_SESSION,
            "session_reports_newest (session_id=?)",
        ),
        (
            sql_session_reports.SELECT_SESSION_NAMING,
            "session_reports_conversation (conversation_id=?)",
        ),
    ],
)
def test_each_statement_searches_its_index(
    store: Store, statement: str, index: str
) -> None:
    with store.read() as transaction:
        plan = " ".join(
            str(row[3])
            for row in transaction.execute(f"EXPLAIN QUERY PLAN {statement}", ("x",))
        )

    assert index in plan
    assert "SCAN session_reports" not in plan and "TEMP B-TREE" not in plan
