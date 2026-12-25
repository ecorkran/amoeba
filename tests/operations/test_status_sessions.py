"""Live sessions in ``status`` and ``list`` (slice 241, D6, D8, 10.2).

Kept apart from ``test_status_requests.py`` (240's), which is near its size guide;
the same seeding and deps.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store.decision_support import CORE, LINT, seed_programs
from store.seed import insert_member
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.deps import Deps
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.status import StatusResult
from amoeba.operations.status_models import MemberStatus
from amoeba.store.models import Session
from amoeba.store.programs import remove_member
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import live_member_ids, upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.list_support import ListCf, project_entry
from operations.release_support import SettableClock
from operations.status_placed import status
from operations.status_support import CfAnswer, status_deps

ELSEWHERE = Path("/work/elsewhere")
PROJECTS = [project_entry(CORE, "core-name"), project_entry(LINT, "lint-name")]
CONFIG = user_config()
STALE = timedelta(seconds=CONFIG.session_stale_seconds)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        yield opened


@pytest.fixture
def clock() -> SettableClock:
    return SettableClock()


@pytest.fixture
def deps(tmp_path: Path, clock: SettableClock) -> Deps:
    cf = ListCf(PROJECTS, {ELSEWHERE: CfAnswer.NOT_A_PROJECT})
    base = status_deps(tmp_path, cf=cf, runs=[])
    return replace(base, clock=clock)


def _session(
    session_id: str,
    member_id: str,
    now: datetime,
    *,
    started: timedelta = timedelta(minutes=10),
    beat: timedelta = timedelta(seconds=5),
    confirmed: bool = False,
) -> Session:
    return Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory=f"/work/{member_id}",
        started_at=now - started,
        heartbeat_at=now - beat,
        push_confirmed_at=now - beat if confirmed else None,
        client_version="9.9.9",
        door_version=DOOR_VERSION,
    )


def _write(store: Store, *sessions: Session) -> None:
    with store.write() as transaction:
        for session in sessions:
            upsert_session(transaction, session)


def _report(
    store: Store, session: Session, state: SessionState, line: str | None, at: datetime
) -> None:
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=state,
            line=line,
            source=ReportSource.HOOK,
            hook_order=1,
            conversation_id=None,
            now=at,
        )


def _status(store: Store, deps: Deps) -> StatusResult:
    return status(store, CONFIG, {}, directory=ELSEWHERE, deps=deps)


def _members(result: StatusResult) -> dict[str, MemberStatus]:
    return {m.member.id: m for p in result.programs for m in p.members}


def test_a_fresh_session_shows_with_its_fields(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    session = _session("s1", CORE, clock.now, confirmed=True)
    _write(store, session)

    (entry,) = _members(_status(store, deps))[CORE].sessions

    assert entry.client == session.client
    assert entry.directory == session.directory
    assert entry.started_at == session.started_at
    assert entry.heartbeat_at == session.heartbeat_at
    assert entry.push_confirmed_at == session.push_confirmed_at


def test_one_members_sessions_are_oldest_first(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    _write(
        store,
        _session("young", CORE, clock.now, started=timedelta(minutes=1)),
        _session("old", CORE, clock.now, started=timedelta(hours=2)),
    )

    entries = _members(_status(store, deps))[CORE].sessions

    assert [entry.started_at for entry in entries] == sorted(
        entry.started_at for entry in entries
    )
    assert entries[0].started_at == clock.now - timedelta(hours=2)


def test_a_stale_session_and_a_removed_members_session_do_not_show(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    _write(
        store,
        _session("stale", CORE, clock.now, beat=STALE),
        _session("of-removed", LINT, clock.now),
    )
    with store.write() as transaction:
        assert remove_member(transaction, LINT, clock.now)

    members = _members(_status(store, deps))

    assert members[CORE].sessions == ()
    assert LINT not in members


def test_sessions_alone_set_no_notice(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    _write(store, _session("s1", CORE, clock.now))

    result = _status(store, deps)

    assert result.notice is None
    assert _members(result)[CORE].sessions


def test_a_session_shows_its_newest_report_and_its_line_sets_the_notice(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    session = _session("s1", CORE, clock.now)
    _write(store, session, _session("s2", LINT, clock.now))
    _report(store, session, SessionState.WORKING, None, clock.now)
    before = _status(store, deps)
    _report(store, session, SessionState.WAITING, "Merge now?", clock.now)

    result = _status(store, deps)

    assert before.notice is None
    assert result.notice == QUOTED_DATA_NOTICE
    members = _members(result)
    assert members[CORE].sessions[0].report == ReportView(
        state=SessionState.WAITING,
        line="Merge now?",
        reported_at=clock.now,
        source=ReportSource.HOOK,
        silent=False,
    )
    assert members[LINT].sessions[0].report is None


def test_an_old_working_report_is_silent_and_an_old_waiting_one_is_not(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    working = _session("s1", CORE, clock.now)
    waiting = _session("s2", LINT, clock.now)
    _write(store, working, waiting)
    old = clock.now - timedelta(seconds=CONFIG.session_silent_seconds + 1)
    _report(store, working, SessionState.WORKING, None, old)
    _report(store, waiting, SessionState.WAITING, None, old)

    members = _members(_status(store, deps))

    shown = [members[each].sessions[0].report for each in (CORE, LINT)]
    assert [report.silent for report in shown if report is not None] == [True, False]


def test_a_session_back_from_sleep_shows_its_last_report(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    session = _session("s1", CORE, clock.now)
    _write(store, session)
    _report(store, session, SessionState.WAITING, "Merge now?", clock.now)
    clock.now += STALE * 3
    asleep = _members(_status(store, deps))[CORE].sessions

    _write(store, replace(session, heartbeat_at=clock.now))

    (entry,) = _members(_status(store, deps))[CORE].sessions
    assert asleep == ()
    assert entry.report is not None
    assert entry.report.line == "Merge now?"


def test_live_member_ids_matches_the_confirmed_fresh_sessions_status_shows(
    store: Store, deps: Deps, clock: SettableClock
) -> None:
    # 244's contract: one store, one clock, every kind of row.
    with store.write() as transaction:
        for member in ("member-unconfirmed", "member-stale", "member-removed"):
            insert_member(
                transaction,
                project_id=member,
                program_id="trading",
                rules_paths=(),
                authorize_allow=(),
                authorize_deny=(),
                registered_at=clock.now,
                updated_at=clock.now,
            )
    _write(
        store,
        _session("confirmed", CORE, clock.now, confirmed=True),
        _session("unconfirmed", "member-unconfirmed", clock.now),
        _session("stale", "member-stale", clock.now, beat=STALE, confirmed=True),
        _session("removed", "member-removed", clock.now, confirmed=True),
    )
    with store.write() as transaction:
        assert remove_member(transaction, "member-removed", clock.now)
    wide = deps

    shown = {
        member_id
        for member_id, member in _members(_status(store, wide)).items()
        if any(entry.push_confirmed_at is not None for entry in member.sessions)
    }
    with store.read() as transaction:
        live = live_member_ids(
            transaction, clock.now, CONFIG.session_stale_seconds, DOOR_VERSION
        )

    assert live == shown == {CORE}
