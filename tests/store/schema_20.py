"""A schema-20 store, the last one whose reports name no conversation (slice 382).

Modeled on ``schema_19``: migrated to 20 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 021
changes. It holds what ``schema_19`` inserts and two ``session_reports`` rows: one of a
live session, one of a session with no ``sessions`` row.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files
from store.schema_19 import MACHINE_NAME, MEMBER, OWNER, SESSIONS, STAMP, insert_rows

SCHEMA_TWENTY: Final = 20
ENDED_SESSION: Final = "session-ended"
#: The session of each report.
REPORTED_SESSIONS: Final = (SESSIONS[0][0], ENDED_SESSION)


def migrate_to_twenty(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 20 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY)
        assert migrate(connection) == SCHEMA_TWENTY


def build_schema_20_store(path: Path) -> None:
    """Write a schema-20 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty(connection)
        connection.execute("BEGIN")
        insert_schema_20_rows(connection)
        connection.execute("COMMIT")


def insert_schema_20_rows(connection: sqlite3.Connection) -> None:
    """The rows described above, for a store at schema 20 or later."""
    insert_rows(connection)
    for session_id in REPORTED_SESSIONS:
        connection.execute(
            "INSERT INTO session_reports (session_id, member_id, machine, state, "
            "line, source, reported_at, hook_order, owner_id) VALUES "
            f"(?, ?, ?, 'working', 'Reading the plan', 'hook', ?, 7, {OWNER})",
            (session_id, MEMBER, MACHINE_NAME, STAMP),
        )
