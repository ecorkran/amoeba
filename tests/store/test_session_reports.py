"""Session reports: the newest per session, and the pruning by age (slice 381, D9)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_session_reports
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.message_sweep import sweep, sweep_due
from amoeba.store.models import Session, SessionReport
from amoeba.store.session_reports import (
    add_report,
    highest_hook_order,
    newest_reports,
)
from amoeba.store.sessions import delete_session, upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
from store.message_support import ADDRESSEE, NOW, SENDER, seed_members
from store.user_message_support import STALE_SECONDS

RETENTION_DAYS = 30
LONG_AFTER = NOW + timedelta(days=RETENTION_DAYS + 1)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
        yield opened


def _session(session_id: str, member_id: str = ADDRESSEE) -> Session:
    return Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory=f"/work/{member_id}",
        started_at=NOW,
        heartbeat_at=NOW,
        push_confirmed_at=None,
        client_version="9.9.9",
        door_version=DOOR_VERSION,
    )


def _serve(store: Store, *sessions: Session) -> None:
    with store.write() as transaction:
        for session in sessions:
            upsert_session(transaction, session)


def _report(
    store: Store,
    session: Session,
    state: SessionState,
    line: str | None = None,
    *,
    hook_order: int | None = None,
    now: datetime = NOW,
) -> None:
    source = ReportSource.AGENT if hook_order is None else ReportSource.HOOK
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=state,
            line=line,
            source=source,
            hook_order=hook_order,
            conversation_id=None,
            now=now,
        )


def _newest(store: Store, *session_ids: str) -> dict[str, SessionReport]:
    with store.read() as transaction:
        return newest_reports(transaction, session_ids)


def _lines(store: Store) -> list[str | None]:
    with store.read() as transaction:
        rows = transaction.execute(
            "SELECT line FROM session_reports ORDER BY report_id"
        ).fetchall()
    return [row[0] for row in rows]


def _sweep(store: Store, when: datetime) -> None:
    with store.write() as transaction:
        sweep(transaction, when, RETENTION_DAYS, STALE_SECONDS)


def test_the_newest_report_of_each_session_is_read(store: Store) -> None:
    one, two, silent = _session("one"), _session("two", SENDER), _session("silent")
    _serve(store, one, two, silent)
    _report(store, one, SessionState.WORKING, "first")
    _report(store, two, SessionState.IDLE)
    # At the same time as the first: the number decides, not the time.
    _report(store, one, SessionState.WAITING, "Merge it?", hook_order=7)

    newest = _newest(store, "one", "two", "silent")

    assert set(newest) == {"one", "two"}
    assert newest["one"] == SessionReport(
        report_id=3,
        session_id="one",
        member_id=ADDRESSEE,
        machine=LOCAL_MACHINE_NAME,
        state=SessionState.WAITING,
        line="Merge it?",
        source=ReportSource.HOOK,
        reported_at=NOW,
        hook_order=7,
    )
    assert (newest["two"].member_id, newest["two"].line) == (SENDER, None)
    assert newest["two"].source is ReportSource.AGENT


def test_the_highest_hook_order_is_the_sessions_own(store: Store) -> None:
    one, two = _session("one"), _session("two")
    _serve(store, one, two)
    _report(store, one, SessionState.WORKING, hook_order=9)
    _report(store, one, SessionState.IDLE)
    _report(store, two, SessionState.WORKING)

    with store.read() as transaction:
        assert highest_hook_order(transaction, "one") == 9
        assert highest_hook_order(transaction, "two") is None


def test_a_report_keeps_its_member_and_machine_when_its_session_is_gone(
    store: Store,
) -> None:
    session = _session("one")
    _serve(store, session)
    _report(store, session, SessionState.WAITING, "Merge it?")
    before = _newest(store, "one")

    with store.write() as transaction:
        delete_session(transaction, "one")

    assert _newest(store, "one") == before
    assert (before["one"].member_id, before["one"].machine) == (
        ADDRESSEE,
        LOCAL_MACHINE_NAME,
    )


def test_a_session_that_waited_past_the_retention_keeps_its_state_until_it_ends(
    store: Store,
) -> None:
    session = _session("one")
    _serve(store, session)
    _report(store, session, SessionState.WAITING, "Merge it?")

    _sweep(store, LONG_AFTER)
    assert _lines(store) == ["Merge it?"]

    with store.write() as transaction:
        delete_session(transaction, "one")
    _sweep(store, LONG_AFTER)
    assert _lines(store) == []


def test_an_old_report_is_pruned_once_its_session_has_a_newer_one(store: Store) -> None:
    session = _session("one")
    _serve(store, session)
    _report(store, session, SessionState.WORKING, "older")
    _report(store, session, SessionState.WAITING, "old")
    _sweep(store, LONG_AFTER)
    assert _lines(store) == ["old"]

    _report(store, session, SessionState.WORKING, "young", now=LONG_AFTER)
    _sweep(store, LONG_AFTER)

    assert _lines(store) == ["young"]


def test_the_sweep_is_due_when_only_reports_are(store: Store) -> None:
    session = _session("one")
    _serve(store, session)
    _report(store, session, SessionState.WAITING, "the state")
    with store.read() as transaction:
        assert not sweep_due(transaction, LONG_AFTER, RETENTION_DAYS, STALE_SECONDS)

    _report(store, session, SessionState.WORKING, "newer")

    with store.read() as transaction:
        assert not sweep_due(
            transaction, NOW + timedelta(days=1), RETENTION_DAYS, STALE_SECONDS
        )
        assert sweep_due(transaction, LONG_AFTER, RETENTION_DAYS, STALE_SECONDS)


@pytest.mark.parametrize(
    "statement",
    [sql_session_reports.DELETE_OLD_REPORTS, sql_session_reports.SELECT_REPORTS_DUE],
)
def test_the_prune_starts_from_the_index_on_the_time(
    store: Store, statement: str
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(f"EXPLAIN QUERY PLAN {statement}", ("x",))
        ]

    assert any("session_reports_reported (reported_at<?)" in step for step in plan)
    assert not any(step.startswith("SCAN session") for step in plan), plan
