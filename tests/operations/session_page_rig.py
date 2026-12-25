"""What the tests of ``session`` seed and call (slice 382)."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from hub.call_support import machine_with_token
from store.decision_support import CORE, seed_programs
from store.question_support import NOW
from store.seed import insert_question
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.runs_document import (
    LookupKind,
    OpenRun,
    RunLookup,
    RunsDocument,
)
from amoeba.operations.session_models import SessionResult
from amoeba.operations.session_view import session
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.machines import ActingMachine, machine_id_by_name, the_owner
from amoeba.store.models import QuestionKey, Session
from amoeba.store.said import NewSaid, record_said
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import QuestionState, ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION

CONFIG = user_config()
#: The first two start with the same short id.
ONE = "aaaaaaaa" + "1" * 24
ONES_TWIN = "aaaaaaaa" + "2" * 24
TWO = "bbbbbbbb" + "3" * 24


@contextmanager
def seeded_store(root: Path) -> Generator[Store]:
    with open_local_store(root / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        yield opened


def tick(
    store: Store,
    session_id: str = ONE,
    *,
    member_id: str = CORE,
    directory: str | None = None,
    beat_ago: float = 0,
    now: datetime = NOW,
) -> None:
    """The session's row, its last heartbeat ``beat_ago`` seconds before ``now``."""
    place = directory or f"/work/{member_id}"
    row = _row(session_id, member_id, place, now, beat_ago)
    with store.write() as transaction:
        upsert_session(transaction, row)


def _row(
    session_id: str,
    member_id: str,
    directory: str,
    now: datetime,
    beat_ago: float = 0,
) -> Session:
    return Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory=directory,
        started_at=now - timedelta(hours=1),
        heartbeat_at=now - timedelta(seconds=beat_ago),
        push_confirmed_at=now,
        client_version="9.9.9",
        door_version=DOOR_VERSION,
    )


def report(
    store: Store,
    line: str | None = "Reading the plan",
    *,
    session_id: str = ONE,
    member_id: str = CORE,
    conversation: str | None = None,
    times: int = 1,
    state: SessionState = SessionState.WORKING,
    now: datetime = NOW,
) -> None:
    """Reports of one session; with no ``conversation``, as the tool makes them."""
    made_by = _row(session_id, member_id, "/work", now)
    with store.write() as transaction:
        for _ in range(times):
            add_report(
                transaction,
                made_by,
                state=state,
                line=line,
                source=ReportSource.HOOK if conversation else ReportSource.AGENT,
                hook_order=None,
                conversation_id=conversation,
                now=now,
            )


def say(
    store: Store,
    conversation: str,
    *texts: str,
    expires_in_days: int = 30,
    now: datetime = NOW,
) -> None:
    """Words of the user's, each written after the one before it."""
    with store.write() as transaction:
        for text in texts:
            record_said(
                transaction,
                NewSaid(conversation, text, None, "/work", text, False, None, False),
                now=now,
                expires_at=now + timedelta(days=expires_in_days),
            )


def page(store: Store, asked: str = ONE, *, now: datetime = NOW) -> SessionResult:
    return session(store, {"session": asked}, CONFIG, lambda: now, DOOR_VERSION)


def words_on(result: SessionResult) -> list[str]:
    return [word.text for word in result.words]


def lines_on(result: SessionResult) -> list[str | None]:
    return [line.line for line in result.reports]


def ask(
    store: Store,
    run_id: str,
    *,
    state: QuestionState = QuestionState.WAITING_ON_PM,
    checkout: str = f"/work/{CORE}",
    minutes: int = 0,
) -> QuestionKey:
    """A question of ``CORE``'s, last changed ``minutes`` after ``NOW``."""
    key = QuestionKey(run_id, "2026-11-10T11:00:00Z")
    waits = state is QuestionState.WAITING_ON_PM
    with store.write() as transaction:
        insert_question(
            transaction,
            run_id=key.run_id,
            paused_at=key.paused_at,
            member_id=CORE,
            question=f"{run_id}?",
            checkout=checkout,
            state=state,
            answering_run_id=None,
            waiting_reason="answer_limit_reached" if waits else None,
            claimed_at=NOW,
            updated_at=NOW + timedelta(minutes=minutes),
        )
    return key


def open_run(run_id: str, directory: str | None) -> OpenRun:
    return OpenRun(
        run_id=run_id,
        pipeline="p6-implement",
        status="running",
        working_directory=directory,
        checkpoint=None,
        lookup=RunLookup(kind=LookupKind.PROJECT, project_id=CORE),
    )


def report_runs(store: Store, *runs: OpenRun) -> None:
    """The acting machine's stored report."""
    put_runs_text(store, RunsDocument(open_runs=runs).model_dump_json())


def put_runs_text(store: Store, document: str) -> None:
    with store.write() as transaction:
        put_machine_runs(transaction, document, NOW)


def become_beta(store: Store) -> None:
    """Act as a second machine from here on."""
    with store.write() as transaction:
        machine_with_token(transaction, "beta", "b" * 64, NOW)
        machine_id = machine_id_by_name(transaction, "beta")
        assert machine_id is not None
        beta = ActingMachine(machine_id, the_owner(transaction))
    store.act_as(beta)


def runs_on(result: SessionResult) -> list[str]:
    return [run.run_id for run in result.runs]


def questions_on(result: SessionResult) -> list[str]:
    return [question.run_id for question in result.questions]
