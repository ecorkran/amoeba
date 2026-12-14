"""A schema-17 store, the last one with no record of the user's words (slice 271).

Modeled on ``schema_16``: migrated to 17 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 018
changes. It holds one program, two members with memberships, and one request and one
note with their deliveries.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_SEVENTEEN: Final = 17
OWNER: Final = "(SELECT owner_id FROM owners)"
MACHINE_NAME: Final = "desktop"
STAMP: Final = "2026-12-01T00:00:00Z"
EXPIRES: Final = "2030-01-01T00:00:00Z"

PROGRAM: Final = "trading"
DATA: Final = "trading-data"
UI: Final = "trading-ui"
MEMBERS: Final = (DATA, UI)
REQUEST_ID: Final = "request-1"
NOTE_ID: Final = "note-1"


def migrate_to_seventeen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 17 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_SEVENTEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_SEVENTEEN)
        assert migrate(connection) == SCHEMA_SEVENTEEN


def build_schema_17_store(path: Path) -> None:
    """Write a schema-17 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_seventeen(connection)
        connection.execute("BEGIN")
        _registry(connection)
        _messages(connection)
        connection.execute("COMMIT")


def _registry(connection: sqlite3.Connection) -> None:
    connection.execute(
        f"INSERT INTO machines (name, owner_id, created_at) VALUES (?, {OWNER}, ?)",
        (MACHINE_NAME, STAMP),
    )
    connection.execute(
        "INSERT INTO programs (program_id, registered_at, updated_at, owner_id) "
        f"VALUES (?, ?, ?, {OWNER})",
        (PROGRAM, STAMP, STAMP),
    )
    for member in MEMBERS:
        connection.execute(
            "INSERT INTO members (project_id, rules_paths, authorize_allow, "
            "authorize_deny, registered_at, updated_at, name, origin, owner_id) "
            f"VALUES (?, '[\"CLAUDE.md\"]', '[]', '[]', ?, ?, ?, ?, {OWNER})",
            (member, STAMP, STAMP, member, f"github.com/acme/{member}"),
        )
        connection.execute(
            "INSERT INTO memberships (member_id, program_id, added_at, owner_id) "
            f"VALUES (?, ?, ?, {OWNER})",
            (member, PROGRAM, STAMP),
        )


def _messages(connection: sqlite3.Connection) -> None:
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_member, depth, "
        "subject, body, state, created_at, state_changed_at, expires_at, owner_id) "
        "VALUES (?, 'request', ?, ?, 1, 'A column', 'Please.', 'open', ?, ?, ?, "
        f"{OWNER})",
        (REQUEST_ID, UI, DATA, STAMP, STAMP, EXPIRES),
    )
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_member, depth, "
        "subject, body, created_at, state_changed_at, owner_id) "
        f"VALUES (?, 'note', ?, ?, 1, 'Fyi', 'Done.', ?, ?, {OWNER})",
        (NOTE_ID, DATA, UI, STAMP, STAMP),
    )
    for member, message_id in ((DATA, REQUEST_ID), (UI, NOTE_ID)):
        connection.execute(
            "INSERT INTO deliveries (member_id, message_id, event, created_at, "
            f"owner_id) VALUES (?, ?, 'sent', ?, {OWNER})",
            (member, message_id, STAMP),
        )
