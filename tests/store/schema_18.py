"""A schema-18 store, the last one with no view codes or sign-ins (slice 380).

Modeled on ``schema_17``: migrated to 18 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 019
changes. It holds one program, a member with its membership, a session and one
``said_records`` row.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_EIGHTEEN: Final = 18
OWNER: Final = "(SELECT owner_id FROM owners)"
MACHINE_NAME: Final = "desktop"
STAMP: Final = "2026-12-01T00:00:00Z"
PROGRAM: Final = "trading"
MEMBER: Final = "trading-data"
SESSION_ID: Final = "session-1"
SAID_ENTRY: Final = "entry-1"


def migrate_to_eighteen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 18 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_EIGHTEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_EIGHTEEN)
        assert migrate(connection) == SCHEMA_EIGHTEEN


def build_schema_18_store(path: Path) -> None:
    """Write a schema-18 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_eighteen(connection)
        connection.execute("BEGIN")
        _rows(connection)
        connection.execute("COMMIT")


def _rows(connection: sqlite3.Connection) -> None:
    connection.execute(
        f"INSERT INTO machines (name, owner_id, created_at) VALUES (?, {OWNER}, ?)",
        (MACHINE_NAME, STAMP),
    )
    connection.execute(
        "INSERT INTO programs (program_id, registered_at, updated_at, owner_id) "
        f"VALUES (?, ?, ?, {OWNER})",
        (PROGRAM, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO members (project_id, rules_paths, authorize_allow, "
        "authorize_deny, registered_at, updated_at, name, origin, owner_id) "
        f"VALUES (?, '[\"CLAUDE.md\"]', '[]', '[]', ?, ?, ?, ?, {OWNER})",
        (MEMBER, STAMP, STAMP, MEMBER, f"github.com/acme/{MEMBER}"),
    )
    connection.execute(
        "INSERT INTO memberships (member_id, program_id, added_at, owner_id) "
        f"VALUES (?, ?, ?, {OWNER})",
        (MEMBER, PROGRAM, STAMP),
    )
    connection.execute(
        "INSERT INTO sessions (session_id, member_id, client, directory, started_at, "
        "heartbeat_at, client_version, door_version, owner_id, machine_id) "
        "VALUES (?, ?, 'claude-code', '/work/data', ?, ?, '0.5.0', 7, "
        f"{OWNER}, (SELECT machine_id FROM machines WHERE name = ?))",
        (SESSION_ID, MEMBER, STAMP, STAMP, MACHINE_NAME),
    )
    connection.execute(
        "INSERT INTO said_records (session_id, entry_uuid, machine, project_id, "
        "directory, text, text_cut, question_cut, written_at, expires_at, owner_id) "
        f"VALUES (?, ?, ?, ?, '/work/data', 'yes', 0, 0, ?, ?, {OWNER})",
        (SESSION_ID, SAID_ENTRY, MACHINE_NAME, MEMBER, STAMP, "2030-01-01T00:00:00Z"),
    )
