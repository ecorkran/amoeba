"""A schema-19 store, the last one with no session reports (slice 381).

Modeled on ``schema_18``: migrated to 19 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 020
changes. It holds one program, a member with its membership, two live sessions on two
machines, one ``said_records`` row and one ``view_codes`` row.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_NINETEEN: Final = 19
OWNER: Final = "(SELECT owner_id FROM owners)"
MACHINE_NAME: Final = "desktop"
SECOND_MACHINE: Final = "laptop"
STAMP: Final = "2026-12-01T00:00:00Z"
PROGRAM: Final = "trading"
MEMBER: Final = "trading-data"
#: Each session with its machine.
SESSIONS: Final = (("session-1", MACHINE_NAME), ("session-2", SECOND_MACHINE))
CODE_HASH: Final = "c" * 64
EXPIRES: Final = "2030-01-01T00:00:00Z"
SAID_ENTRY: Final = "entry-1"


def migrate_to_nineteen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 19 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_NINETEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_NINETEEN)
        assert migrate(connection) == SCHEMA_NINETEEN


def build_schema_19_store(path: Path) -> None:
    """Write a schema-19 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_nineteen(connection)
        connection.execute("BEGIN")
        insert_rows(connection)
        connection.execute("COMMIT")


def insert_rows(connection: sqlite3.Connection) -> None:
    """The rows described above, for a store at schema 19 or later, up to the last one
    before said records had a source."""
    insert_registry(connection)
    for session_id, machine in SESSIONS:
        connection.execute(
            "INSERT INTO sessions (session_id, member_id, client, directory, "
            "started_at, heartbeat_at, client_version, door_version, owner_id, "
            "machine_id) VALUES (?, ?, 'claude-code', '/work/data', ?, ?, '0.5.4', 7, "
            f"{OWNER}, (SELECT machine_id FROM machines WHERE name = ?))",
            (session_id, MEMBER, STAMP, STAMP, machine),
        )
    connection.execute(
        "INSERT INTO said_records (session_id, entry_uuid, machine, project_id, "
        "directory, text, text_cut, question_cut, written_at, expires_at, owner_id) "
        f"VALUES (?, ?, ?, ?, '/work/data', 'yes', 0, 0, ?, ?, {OWNER})",
        (SESSIONS[0][0], SAID_ENTRY, MACHINE_NAME, MEMBER, STAMP, EXPIRES),
    )
    connection.execute(
        "INSERT INTO view_codes (code_hash, created_at, expires_at, owner_id) "
        f"VALUES (?, ?, ?, {OWNER})",
        (CODE_HASH, STAMP, EXPIRES),
    )


def insert_registry(connection: sqlite3.Connection) -> None:
    """The machines, the program, its member and the membership."""
    for machine in (MACHINE_NAME, SECOND_MACHINE):
        connection.execute(
            f"INSERT INTO machines (name, owner_id, created_at) VALUES (?, {OWNER}, ?)",
            (machine, STAMP),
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
