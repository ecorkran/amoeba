"""A schema-15 store holding an owner and a machine with a token (slice 270).

Modeled on ``schema_14``: migrated to 15 with the migration list cut there, then rows
inserted by plain SQL, because after migration 016 the store functions insert through
statements that name the invite columns.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_FIFTEEN: Final = 15
OWNER: Final = "(SELECT owner_id FROM owners)"
MACHINE_NAME: Final = "desktop"
TOKEN_HASH: Final = "a" * 64
STAMP: Final = "2026-11-01T00:00:00Z"


def migrate_to_fifteen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 15 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_FIFTEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_FIFTEEN)
        assert migrate(connection) == SCHEMA_FIFTEEN


def build_schema_15_store(path: Path) -> None:
    """Write a schema-15 store at ``path``: its owner and one machine with a token."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_fifteen(connection)
        connection.execute(
            "INSERT INTO machines (name, owner_id, token_hash, created_at) "
            f"VALUES (?, {OWNER}, ?, ?)",
            (MACHINE_NAME, TOKEN_HASH, STAMP),
        )
