"""A schema-14 store holding a program, a machine and a closed mark (slice 264).

Modeled on ``schema_13``: migrated to 14 with the migration list cut there, then rows
inserted by plain SQL, because after migration 015 the store functions insert through
statements that name ``closed_mark.reason``.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_FOURTEEN: Final = 14
OWNER: Final = "(SELECT owner_id FROM owners)"
PROGRAM_ID: Final = "demo"
MACHINE_NAME: Final = "local"
HUB_ADDRESS: Final = "hub.example:8443"
STAMP: Final = "2026-11-01T00:00:00Z"


def migrate_to_fourteen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 14 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_FOURTEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_FOURTEEN)
        assert migrate(connection) == SCHEMA_FOURTEEN


def build_schema_14_store(path: Path, *, with_mark: bool) -> None:
    """Write a schema-14 store at ``path``: a program, a machine, and a closed mark
    (which has no ``reason`` column yet) when ``with_mark``."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_fourteen(connection)
        connection.execute(
            "INSERT INTO programs (program_id, registered_at, updated_at, owner_id) "
            f"VALUES (?, ?, ?, {OWNER})",
            (PROGRAM_ID, STAMP, STAMP),
        )
        connection.execute(
            f"INSERT INTO machines (name, owner_id, created_at) VALUES (?, {OWNER}, ?)",
            (MACHINE_NAME, STAMP),
        )
        if with_mark:
            connection.execute(
                "INSERT INTO closed_mark (mark_key, hub_address, closed_at) "
                "VALUES (1, ?, ?)",
                (HUB_ADDRESS, STAMP),
            )
