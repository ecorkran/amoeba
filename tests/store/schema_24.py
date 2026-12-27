"""A schema-24 store, the last one with no messages from the user (slice 386).

Modeled on ``schema_23``: migrated to 24 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function a later migration
changes. It holds what ``schema_23`` inserts, a request in every state, a note, their
deliveries, two more said records of which the one with the highest number is then
deleted, and a stored rules report.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files
from store.schema_19 import EXPIRES, MACHINE_NAME, MEMBER, OWNER, SESSIONS, STAMP
from store.schema_21 import insert_schema_21_rows
from store.schema_22 import insert_schema_22_rows
from store.schema_23 import insert_schema_23_rows

SCHEMA_TWENTY_FOUR: Final = 24
#: A request in each state a request had at schema 24.
REQUEST_STATES: Final = (
    "open",
    "accepted",
    "done",
    "declined",
    "cancelled",
    "expired",
)
NOTE_ID: Final = "note-1"
KEPT_SAID_ENTRY: Final = "entry-2"
DELETED_SAID_ENTRY: Final = "entry-3"
#: The number of the said record that was deleted: the highest one given.
DELETED_SAID: Final = 3
RULES_DOCUMENT: Final = '{"checkouts": []}'


def migrate_to_twenty_four(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 24 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_FOUR]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_FOUR)
        assert migrate(connection) == SCHEMA_TWENTY_FOUR


def build_schema_24_store(path: Path) -> None:
    """Write a schema-24 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_four(connection)
        connection.execute("BEGIN")
        insert_schema_21_rows(connection)
        insert_schema_22_rows(connection)
        insert_schema_23_rows(connection)
        insert_schema_24_rows(connection)
        connection.execute("COMMIT")


def insert_schema_24_rows(connection: sqlite3.Connection) -> None:
    """The rows this fixture adds to those of ``schema_23``."""
    for state in REQUEST_STATES:
        _insert_request(connection, state)
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_program, depth, "
        "subject, body, created_at, state_changed_at, owner_id) "
        f"VALUES (?, 'note', ?, 'trading', 1, 'A note', 'Read it.', ?, ?, {OWNER})",
        (NOTE_ID, MEMBER, STAMP, STAMP),
    )
    _insert_delivery(connection, NOTE_ID, "sent")
    for entry in (KEPT_SAID_ENTRY, DELETED_SAID_ENTRY):
        connection.execute(
            "INSERT INTO said_records (session_id, entry_uuid, machine, project_id, "
            "directory, text, text_cut, question, question_cut, written_at, "
            "expires_at, owner_id) VALUES (?, ?, ?, ?, '/work/data', 'Go on', 0, "
            f"'Shall I?', 1, ?, ?, {OWNER})",
            (SESSIONS[0][0], entry, MACHINE_NAME, MEMBER, STAMP, EXPIRES),
        )
    connection.execute("DELETE FROM said_records WHERE id = ?", (DELETED_SAID,))
    connection.execute(
        "INSERT INTO machine_rules (machine_id, owner_id, reported_at, document) "
        f"SELECT machine_id, {OWNER}, ?, ? FROM machines WHERE name = ?",
        (STAMP, RULES_DOCUMENT, MACHINE_NAME),
    )


def _insert_request(connection: sqlite3.Connection, state: str) -> None:
    """A request in ``state`` with every column a request can fill, and a delivery."""
    message_id = f"ask-{state}"
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_member, parent_id, "
        "depth, subject, body, state, result, result_commit, result_version, reason, "
        "accepted_at, created_at, state_changed_at, expires_at, wake_wanted_at, "
        "said_id, said_entry_uuid, owner_id) VALUES (?, 'request', ?, ?, 'ask-1', 2, "
        "'Add a flag', 'Please.', ?, 'Added', 'abc1234', 'v2', 'why', ?, ?, ?, ?, ?, "
        f"1, 'entry-1', {OWNER})",
        (message_id, MEMBER, MEMBER, state, STAMP, STAMP, STAMP, EXPIRES, STAMP),
    )
    _insert_delivery(connection, message_id, "sent")
    if state != "open":
        _insert_delivery(connection, message_id, state)


def _insert_delivery(
    connection: sqlite3.Connection, message_id: str, event: str
) -> None:
    connection.execute(
        "INSERT INTO deliveries (member_id, message_id, event, created_at, owner_id) "
        f"VALUES (?, ?, ?, ?, {OWNER})",
        (MEMBER, message_id, event, STAMP),
    )
