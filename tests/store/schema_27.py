"""A schema-27 store, the last one whose cases hold no look-ups (slice 322).

``schema_26``'s store migrated on to 27, with one case in each state by plain SQL, so
the fixture depends on no store function a later migration changes.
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
from store.schema_26 import build_schema_26_store

SCHEMA_TWENTY_SEVEN: Final = 27


def migrate_to_twenty_seven(connection: sqlite3.Connection) -> None:
    """Bring a connection to schema 27 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_SEVEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_SEVEN)
        assert migrate(connection) == SCHEMA_TWENTY_SEVEN


def build_schema_27_store(path: Path) -> None:
    """Write a schema-27 store at ``path`` holding a case in each state."""
    build_schema_26_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_seven(connection)
        connection.execute("BEGIN")
        for state in CaseState:
            insert_case_row(connection, case_row(state))
        connection.execute("COMMIT")
