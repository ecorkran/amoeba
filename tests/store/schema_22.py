"""A schema-22 store, the last one with no activity indexes (slice 384).

Modeled on ``schema_21``: migrated to 22 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function a later migration
changes. It holds what ``schema_21`` inserts, and one row in each table migration 023
indexes that ``schema_21`` leaves empty: a message, a release, a standing answer and a
wake.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files
from store.schema_19 import EXPIRES, MACHINE_NAME, MEMBER, OWNER, STAMP
from store.schema_21 import insert_schema_21_rows

SCHEMA_TWENTY_TWO: Final = 22


def migrate_to_twenty_two(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 22 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_TWO]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_TWO)
        assert migrate(connection) == SCHEMA_TWENTY_TWO


def build_schema_22_store(path: Path) -> None:
    """Write a schema-22 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_two(connection)
        connection.execute("BEGIN")
        insert_schema_21_rows(connection)
        insert_schema_22_rows(connection)
        connection.execute("COMMIT")


def insert_schema_22_rows(connection: sqlite3.Connection) -> None:
    """One row in each table ``schema_21`` leaves empty and 023 indexes."""
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_member, depth, "
        "subject, body, state, result, created_at, state_changed_at, expires_at, "
        "owner_id) VALUES ('ask-1', 'request', ?, ?, 1, 'Add a flag', 'Please.', "
        f"'done', 'Added', ?, ?, ?, {OWNER})",
        (MEMBER, MEMBER, STAMP, STAMP, EXPIRES),
    )
    connection.execute(
        "INSERT INTO releases (member_id, commit_sha, version, changed, touched, "
        "reported_at, versioned_at, owner_id) "
        f"VALUES (?, ?, 'v1', 'A flag', '[\"cli\"]', ?, ?, {OWNER})",
        (MEMBER, "a" * 40, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO standing_answers (text, reach, given_at, owner_id) "
        f"VALUES ('Prefer the smaller change', 'all', ?, {OWNER})",
        (STAMP,),
    )
    connection.execute(
        "INSERT INTO wakes (wake_id, member_id, command, started_at, deadline_at, "
        "owner_id, machine_id) VALUES ('wake-1', ?, 'wake-agent', ?, ?, "
        f"{OWNER}, (SELECT machine_id FROM machines WHERE name = ?))",
        (MEMBER, STAMP, EXPIRES, MACHINE_NAME),
    )
