"""A schema-30 store, the last one with no mandates (slice 325).

``schema_29``'s store migrated on to 30. It already has a case in each state, one closed
by age, one by the user's words, one with look-ups and orders, and a message of the
user's in each state. This adds a case that was answered on the page and one that was
dismissed, a question left to the user with all that schema 30 stores of it, a notice, a
message of the user's that answers a case, and a last case that was deleted: the next
case's number is above every row there is. The rows are plain SQL, so the fixture
depends on no store function a later migration changes.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.case_values import CaseState
from amoeba.store.migrations import migrate, migration_files
from store.case_support import case_row, insert_case_row
from store.schema_19 import EXPIRES, MACHINE_NAME, MEMBER, OWNER, SESSIONS, STAMP
from store.schema_29 import DELETED_CASE as DELETED_BEFORE
from store.schema_29 import build_schema_29_store

SCHEMA_THIRTY: Final = 30
#: The numbers of the cases this adds, in the order they are inserted.
LEFT_CASE: Final = DELETED_BEFORE + 1
ANSWERED_CASE: Final = LEFT_CASE + 1
DISMISSED_CASE: Final = ANSWERED_CASE + 1
#: The number of the case that was deleted: the highest one given.
DELETED_CASE: Final = DISMISSED_CASE + 1
NOTICE_ID: Final = f"case:{LEFT_CASE}:aged"
ANSWER_ID: Final = "user-answers-a-case"
_ANSWER_KEY: Final = "page-key-answer"
_QUESTION: Final[dict[str, object]] = {
    "needs": "decision",
    "question": "Now or Friday?",
    "recommendation": "Friday.",
}


def migrate_to_thirty(connection: sqlite3.Connection) -> None:
    """Bring a connection to schema 30 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_THIRTY]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_THIRTY)
        assert migrate(connection) == SCHEMA_THIRTY


def build_schema_30_store(path: Path) -> None:
    """Write a schema-30 store at ``path`` holding the rows described above."""
    build_schema_29_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_thirty(connection)
        connection.execute("BEGIN")
        said = _insert_said(connection)
        _insert_cases(connection, said)
        _insert_messages(connection, said)
        connection.execute("COMMIT")


def _insert_said(connection: sqlite3.Connection) -> int:
    """The record of the user's own words, written on the page."""
    number = connection.execute(
        "INSERT INTO said_records (source, entry_uuid, text, text_cut, question, "
        "question_cut, written_at, expires_at, owner_id) "
        f"VALUES ('page', ?, 'Friday.', 0, 'Now or Friday?', 0, ?, ?, {OWNER})",
        (_ANSWER_KEY, STAMP, EXPIRES),
    ).lastrowid
    assert number is not None
    return number


def _insert_cases(connection: sqlite3.Connection, said: int) -> None:
    rows = {
        LEFT_CASE: case_row(CaseState.FOR_PM, **_QUESTION),
        ANSWERED_CASE: case_row(
            CaseState.CLOSED,
            **_QUESTION,
            closed_reason="answered",
            closed_said=said,
            closed_words="Friday.",
            closed_via="page",
            took_recommendation=1,
        ),
        DISMISSED_CASE: case_row(
            CaseState.CLOSED,
            closed_reason="dismissed",
            closed_words="Not needed.",
            closed_via="cli",
        ),
        DELETED_CASE: case_row(CaseState.FOR_PM),
    }
    for number, row in rows.items():
        assert insert_case_row(connection, row) == number
    connection.execute("DELETE FROM cases WHERE case_id = ?", (DELETED_CASE,))


def _insert_messages(connection: sqlite3.Connection, said: int) -> None:
    """The notice that a question closed by age, and the user's answer to a case."""
    session = SESSIONS[0][0]
    connection.execute(
        "INSERT INTO messages (message_id, kind, to_member, depth, body, created_at, "
        "state_changed_at, to_session, to_machine, question, case_id, notice_event, "
        "owner_id) VALUES (?, 'notice', ?, 1, '', ?, ?, ?, ?, 'Now or Friday?', ?, "
        f"'aged', {OWNER})",
        (NOTICE_ID, MEMBER, STAMP, STAMP, session, MACHINE_NAME, LEFT_CASE),
    )
    connection.execute(
        "INSERT INTO messages (message_id, kind, to_member, depth, body, state, "
        "created_at, state_changed_at, expires_at, said_id, said_entry_uuid, "
        "to_session, to_machine, question, case_id, owner_id) VALUES (?, 'user', ?, 1, "
        f"'Friday.', 'open', ?, ?, ?, ?, ?, ?, ?, 'Now or Friday?', ?, {OWNER})",
        (
            ANSWER_ID,
            MEMBER,
            STAMP,
            STAMP,
            EXPIRES,
            said,
            _ANSWER_KEY,
            session,
            MACHINE_NAME,
            ANSWERED_CASE,
        ),
    )
