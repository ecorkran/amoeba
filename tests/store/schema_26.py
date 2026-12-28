"""A schema-26 store, the last one with no cases (slice 320).

``schema_24``'s store migrated on to 26, because ``025`` made a said record's source
required and fills it in only for rows already there. Then, by plain SQL, so the fixture
depends on no store function a later migration changes: one message the user typed on
the page, with the record of its words, and the marker of what the user has read.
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
from store.schema_24 import build_schema_24_store

SCHEMA_TWENTY_SIX: Final = 26
USER_MESSAGE_ID: Final = "user-1"
PAGE_KEY: Final = "page-key-1"
#: How far the user has read the answers.
MARKER: Final = 1


def migrate_to_twenty_six(connection: sqlite3.Connection) -> None:
    """Bring a connection to schema 26 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_SIX]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_SIX)
        assert migrate(connection) == SCHEMA_TWENTY_SIX


def build_schema_26_store(path: Path) -> None:
    """Write a schema-26 store at ``path`` holding the rows described above."""
    build_schema_24_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_six(connection)
        connection.execute("BEGIN")
        insert_schema_26_rows(connection)
        connection.execute("COMMIT")


def insert_schema_26_rows(connection: sqlite3.Connection) -> None:
    """The rows this fixture adds to those of ``schema_24``."""
    said = connection.execute(
        "INSERT INTO said_records (source, entry_uuid, text, text_cut, question, "
        "question_cut, written_at, expires_at, owner_id) "
        f"VALUES ('page', ?, 'Take the second.', 0, 'Which one?', 0, ?, ?, {OWNER})",
        (PAGE_KEY, STAMP, EXPIRES),
    ).lastrowid
    connection.execute(
        "INSERT INTO messages (message_id, kind, to_member, depth, body, state, "
        "created_at, state_changed_at, expires_at, said_id, said_entry_uuid, "
        "to_session, to_machine, question, owner_id) VALUES (?, 'user', ?, 1, "
        "'Take the second.', 'answered', ?, ?, ?, ?, ?, ?, ?, 'Which one?', "
        f"{OWNER})",
        (
            USER_MESSAGE_ID,
            MEMBER,
            STAMP,
            STAMP,
            EXPIRES,
            said,
            PAGE_KEY,
            SESSIONS[0][0],
            MACHINE_NAME,
        ),
    )
    connection.execute("UPDATE pm_marker SET last_seen_seq = ?", (MARKER,))
