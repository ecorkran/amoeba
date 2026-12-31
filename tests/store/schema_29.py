"""A schema-29 store, the last one whose cases are not answered (slice 324).

``schema_28``'s store migrated on to 29. It already has a case in each state, one
closed by age and one by the user's words, a request in each state and a note. This
adds a settled case with look-ups, orders and the check's model, a message of the
user's in each state with its deliveries, and a last case that was deleted: the next
case's number is above every row there is. The rows are plain SQL, so the fixture
depends on no store function a later migration changes.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.case_values import CaseState
from amoeba.store.migrations import migrate, migration_files
from store.case_support import OPENED, case_row, insert_case_row
from store.schema_19 import EXPIRES, MACHINE_NAME, MEMBER, OWNER, SESSIONS, STAMP
from store.schema_28 import DELETED_CASE as DELETED_BEFORE
from store.schema_28 import build_schema_28_store

SCHEMA_TWENTY_NINE: Final = 29
#: The number of the case with orders.
ORDERING_CASE: Final = DELETED_BEFORE + 1
#: The number of the case that was deleted: the highest one given.
DELETED_CASE: Final = ORDERING_CASE + 1
#: A message of the user's in each state one had at schema 29, and the event of the
#: delivery that told its session of its end; ``None`` when nothing did.
USER_MESSAGE_ENDS: Final[dict[str, str | None]] = {
    "open": None,
    "answered": None,
    "cancelled": "cancelled",
    "expired": "expired",
    "undelivered": None,
}
_LOOK_UP: Final[dict[str, object]] = {
    "number": 1,
    "name": "git_tags",
    "arguments": {"name": "0.9.0"},
    "known": True,
    "fact": "v0.9.0, tagged 2026-11-19",
    "answer": "v0.9.0 2026-11-19",
    "cut": False,
    "seconds": 0.2,
}
_ORDER: Final[dict[str, object]] = {
    "action": "release",
    "on": "version 0.9.0",
    "amount_usd": None,
    "limit_usd": None,
    "grant": {
        "kind": "said",
        "number": 1,
        "path": None,
        "commit": None,
        "words": "then release it",
    },
    "missing": None,
}


def migrate_to_twenty_nine(connection: sqlite3.Connection) -> None:
    """Bring a connection to schema 29 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_NINE]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_NINE)
        assert migrate(connection) == SCHEMA_TWENTY_NINE


def user_message_id(state: str) -> str:
    """The id of the fixture's message of the user's in ``state``."""
    return f"user-{state}"


def build_schema_29_store(path: Path) -> None:
    """Write a schema-29 store at ``path`` holding the rows described above."""
    build_schema_28_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_nine(connection)
        connection.execute("BEGIN")
        _insert_cases(connection)
        for state, end in USER_MESSAGE_ENDS.items():
            _insert_user_message(connection, state, end)
        connection.execute("COMMIT")


def _insert_cases(connection: sqlite3.Connection) -> None:
    ordering = case_row(
        CaseState.SETTLED,
        decision="Release 0.9.0.",
        decision_no=3,
        judged_at=OPENED,
        look_ups=json.dumps([_LOOK_UP]),
        orders=json.dumps([_ORDER]),
        check_model="opus",
    )
    assert insert_case_row(connection, ordering) == ORDERING_CASE
    last = insert_case_row(connection, case_row(CaseState.FOR_PM))
    assert last == DELETED_CASE
    connection.execute("DELETE FROM cases WHERE case_id = ?", (last,))


def _insert_user_message(
    connection: sqlite3.Connection, state: str, end: str | None
) -> None:
    """A message of the user's in ``state``, the record of its words, its ``sent``
    delivery, and the one of its end."""
    key, message_id = f"page-key-{state}", user_message_id(state)
    said = connection.execute(
        "INSERT INTO said_records (source, entry_uuid, text, text_cut, question, "
        "question_cut, written_at, expires_at, owner_id) "
        f"VALUES ('page', ?, 'Friday.', 0, 'Now or Friday?', 0, ?, ?, {OWNER})",
        (key, STAMP, EXPIRES),
    ).lastrowid
    session = SESSIONS[0][0]
    connection.execute(
        "INSERT INTO messages (message_id, kind, to_member, depth, body, state, "
        "result, reason, created_at, state_changed_at, expires_at, said_id, "
        "said_entry_uuid, to_session, to_machine, question, owner_id) "
        "VALUES (?, 'user', ?, 1, 'Friday.', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, "
        f"'Now or Friday?', {OWNER})",
        (
            message_id,
            MEMBER,
            state,
            "Will do." if state == "answered" else None,
            "no longer needed" if state == "cancelled" else None,
            STAMP,
            STAMP,
            EXPIRES,
            said,
            key,
            session,
            MACHINE_NAME,
        ),
    )
    for event in ("sent", end):
        if event is not None:
            connection.execute(
                "INSERT INTO deliveries (member_id, message_id, event, created_at, "
                f"session_id, owner_id) VALUES (?, ?, ?, ?, ?, {OWNER})",
                (MEMBER, message_id, event, STAMP, session),
            )
