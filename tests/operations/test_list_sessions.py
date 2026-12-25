"""``list sessions``: every live session of an active member (slice 380, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from store.decision_support import CORE, LINT, NAMES, TOOLS, TRADING, seed_programs
from store.question_support import NOW
from store.seed import insert_membership
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.list_sessions import (
    BOARD_STATE_ORDER,
    BoardState,
    SessionRow,
    SessionsView,
    board_state,
    list_sessions,
)
from amoeba.operations.list_view import ListRequest, ListSubject, list_view
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.served import result_document
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.status_models import StatusResult
from amoeba.store.models import Session
from amoeba.store.programs import remove_member
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION

CONFIG = user_config()
LOCAL_MACHINE = "local"
OTHER_DOOR = DOOR_VERSION + 1


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        yield opened


def _session(
    session_id: str,
    member_id: str,
    *,
    started: int,
    directory: str = "/work/somewhere",
    door_version: int = DOOR_VERSION,
    confirmed: bool = True,
) -> Session:
    """A fresh session that started ``started`` minutes before ``NOW``."""
    return Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory=directory,
        started_at=NOW - timedelta(minutes=started),
        heartbeat_at=NOW,
        push_confirmed_at=NOW if confirmed else None,
        client_version="9.9.9",
        door_version=door_version,
    )


def _put(store: Store, *sessions: Session) -> None:
    with store.write() as transaction:
        for session in sessions:
            upsert_session(transaction, session)


def _list(store: Store) -> SessionsView:
    return list_sessions(store, CONFIG, lambda: NOW, DOOR_VERSION)


def test_rows_hold_every_field(store: Store) -> None:
    _put(
        store,
        _session("newer", LINT, started=5, confirmed=False),
        _session(
            "older", CORE, started=60, directory="/work/a b", door_version=OTHER_DOOR
        ),
    )

    view = _list(store)

    assert view.hub_door_version == DOOR_VERSION
    assert [row.session_id for row in view.sessions] == ["older", "newer"]
    older, newer = view.sessions
    assert older == SessionRow(
        client="claude-code",
        directory="/work/a b",
        started_at=NOW - timedelta(minutes=60),
        heartbeat_at=NOW,
        push_confirmed_at=NOW,
        machine=LOCAL_MACHINE,
        client_version="9.9.9",
        door_version=OTHER_DOOR,
        behind=True,
        session_id="older",
        member_id=CORE,
        member_name=NAMES[CORE],
        programs=(TRADING,),
        report=None,
    )
    assert newer.report is None
    assert newer.push_confirmed_at is None
    assert newer.behind is False


def test_a_row_carries_its_newest_report_and_the_silent_limit(store: Store) -> None:
    session = _session("one", CORE, started=200)
    _put(store, session)
    reported_at = NOW - timedelta(seconds=CONFIG.session_silent_seconds + 1)
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=SessionState.WORKING,
            line="Reading the plan",
            source=ReportSource.AGENT,
            hook_order=None,
            conversation_id=None,
            now=reported_at,
        )

    (row,) = _list(store).sessions

    assert row.report == ReportView(
        state=SessionState.WORKING,
        line="Reading the plan",
        reported_at=reported_at,
        source=ReportSource.AGENT,
        silent=True,
    )


def test_a_session_back_from_sleep_is_listed_with_its_last_report(store: Store) -> None:
    slept = timedelta(seconds=CONFIG.session_stale_seconds + 1)
    session = replace(_session("one", CORE, started=200), heartbeat_at=NOW - slept)
    _put(store, session)
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=SessionState.WAITING,
            line="Merge now?",
            source=ReportSource.HOOK,
            hook_order=1,
            conversation_id=None,
            now=NOW - slept,
        )
    asleep = _list(store).sessions

    _put(store, replace(session, heartbeat_at=NOW))

    (row,) = _list(store).sessions
    assert asleep == ()
    assert row.report is not None
    assert (row.report.state, row.report.line) == (SessionState.WAITING, "Merge now?")


def test_a_member_in_two_programs_lists_both(store: Store) -> None:
    with store.write() as transaction:
        insert_membership(transaction, member_id=CORE, program_id=TOOLS, added_at=NOW)
    _put(store, _session("one", CORE, started=1))

    (row,) = _list(store).sessions

    assert row.programs == (TOOLS, TRADING)


def test_a_member_removed_while_its_session_runs_is_not_listed(store: Store) -> None:
    _put(store, _session("kept", LINT, started=2), _session("gone", CORE, started=3))
    with store.write() as transaction:
        assert remove_member(transaction, CORE, NOW)

    assert [row.session_id for row in _list(store).sessions] == ["kept"]


def test_a_stale_session_is_not_listed(store: Store) -> None:
    beat = NOW - timedelta(seconds=CONFIG.session_stale_seconds + 1)
    _put(store, replace(_session("stale", CORE, started=600), heartbeat_at=beat))

    assert _list(store).sessions == ()


def test_an_empty_store_gives_no_sessions(store: Store) -> None:
    assert result_document(_list(store)) == {
        "hub_door_version": DOOR_VERSION,
        "sessions": [],
    }


@pytest.mark.parametrize("extra", [{"all": True}, {"program": TRADING}])
def test_all_and_program_are_refused(store: Store, extra: dict[str, object]) -> None:
    result = list_view(
        store,
        CONFIG,
        {"subject": "sessions", **extra},
        here=None,
        clock=lambda: NOW,
        door_version=DOOR_VERSION,
    )

    assert isinstance(result, StatusResult)
    assert result.rejection is RejectCode.MALFORMED


def test_the_singular_names_the_subject() -> None:
    assert ListRequest.model_validate({"subject": "session"}).subject is (
        ListSubject.SESSIONS
    )


def _report(
    store: Store, session: Session, state: SessionState, minutes_ago: float
) -> None:
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=state,
            line=None,
            source=ReportSource.AGENT,
            hook_order=None,
            conversation_id=None,
            now=NOW - timedelta(minutes=minutes_ago),
        )


def _order(store: Store) -> list[str]:
    return [row.session_id for row in _list(store).sessions]


def test_the_states_come_in_the_boards_order(store: Store) -> None:
    silent_minutes = CONFIG.session_silent_seconds / 60 + 1
    reports = {
        BoardState.NO_REPORT: None,
        BoardState.IDLE: (SessionState.IDLE, 1),
        BoardState.SILENT: (SessionState.WORKING, silent_minutes),
        BoardState.WORKING: (SessionState.WORKING, 1),
        BoardState.WAITING: (SessionState.WAITING, 1),
    }
    for started, (name, report) in enumerate(reports.items()):
        # The last state is the last to start.
        session = _session(name.value, CORE, started=200 - started)
        _put(store, session)
        if report is not None:
            _report(store, session, *report)

    view = _list(store)

    assert [row.session_id for row in view.sessions] == list(BOARD_STATE_ORDER)
    assert [board_state(row.report) for row in view.sessions] == list(BOARD_STATE_ORDER)
    assert set(BOARD_STATE_ORDER) == set(BoardState)


def test_the_session_waiting_longest_is_first_whichever_started_first(
    store: Store,
) -> None:
    long_open = _session("started-first", CORE, started=300)
    newer = _session("waits-longest", LINT, started=30)
    _put(store, long_open, newer)
    _report(store, newer, SessionState.WAITING, 20)
    _report(store, long_open, SessionState.WAITING, 5)

    assert _order(store) == ["waits-longest", "started-first"]


def test_working_sessions_are_by_member_then_start_whatever_they_report(
    store: Store,
) -> None:
    lint = _session("lint", LINT, started=300)
    late = _session("core-late", CORE, started=10)
    early = _session("core-early", CORE, started=20)
    twin = _session("core-early-2", CORE, started=20)
    _put(store, lint, late, twin, early)
    for minutes, session in enumerate((late, twin, early, lint), start=1):
        _report(store, session, SessionState.WORKING, minutes)

    assert _order(store) == ["core-early", "core-early-2", "core-late", "lint"]
