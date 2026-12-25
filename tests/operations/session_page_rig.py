"""What the tests of ``session`` seed and call (slice 382)."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path

from store.decision_support import CORE, seed_programs
from store.question_support import NOW
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.session_models import SessionResult
from amoeba.operations.session_view import session
from amoeba.store.models import Session
from amoeba.store.said import NewSaid, record_said
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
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
) -> None:
    """The session's row, its last heartbeat ``beat_ago`` seconds before ``NOW``."""
    row = _row(session_id, member_id, directory or f"/work/{member_id}", beat_ago)
    with store.write() as transaction:
        upsert_session(transaction, row)


def _row(session_id: str, member_id: str, directory: str, beat_ago: float) -> Session:
    return Session(
        session_id=session_id,
        member_id=member_id,
        client="claude-code",
        directory=directory,
        started_at=NOW - timedelta(hours=1),
        heartbeat_at=NOW - timedelta(seconds=beat_ago),
        push_confirmed_at=NOW,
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
) -> None:
    """Reports of one session; with no ``conversation``, as the tool makes them."""
    made_by = _row(session_id, member_id, "/work", 0)
    with store.write() as transaction:
        for _ in range(times):
            add_report(
                transaction,
                made_by,
                state=SessionState.WORKING,
                line=line,
                source=ReportSource.HOOK if conversation else ReportSource.AGENT,
                hook_order=None,
                conversation_id=conversation,
                now=NOW,
            )


def say(
    store: Store, conversation: str, *texts: str, expires_in_days: int = 30
) -> None:
    """Words of the user's, each written after the one before it."""
    with store.write() as transaction:
        for text in texts:
            record_said(
                transaction,
                NewSaid(conversation, text, None, "/work", text, False, None, False),
                now=NOW,
                expires_at=NOW + timedelta(days=expires_in_days),
            )


def page(store: Store, asked: str = ONE) -> SessionResult:
    return session(store, {"session": asked}, CONFIG, lambda: NOW, DOOR_VERSION)


def words_on(result: SessionResult) -> list[str]:
    return [word.text for word in result.words]


def lines_on(result: SessionResult) -> list[str | None]:
    return [line.line for line in result.reports]
