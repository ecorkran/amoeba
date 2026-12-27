"""A schema-23 store, the last one with no rules reports (slice 385).

Modeled on ``schema_22``: migrated to 23 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function a later migration
changes. It holds what ``schema_22`` inserts, a checkout, and on one machine a claim on
its next report beside its stored runs, which migration 024 must leave as they are.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files
from store.schema_19 import MACHINE_NAME, MEMBER, OWNER, STAMP
from store.schema_21 import insert_schema_21_rows
from store.schema_22 import insert_schema_22_rows

SCHEMA_TWENTY_THREE: Final = 23
REPORT_CLAIM: Final = "claim-1"
RUNS_DOCUMENT: Final = '{"open_runs": []}'


def migrate_to_twenty_three(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 23 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_THREE]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_THREE)
        assert migrate(connection) == SCHEMA_TWENTY_THREE


def build_schema_23_store(path: Path) -> None:
    """Write a schema-23 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_three(connection)
        connection.execute("BEGIN")
        insert_schema_21_rows(connection)
        insert_schema_22_rows(connection)
        insert_schema_23_rows(connection)
        connection.execute("COMMIT")


def insert_schema_23_rows(connection: sqlite3.Connection) -> None:
    """A checkout, a report claim and a stored runs report on ``MACHINE_NAME``."""
    machine = "(SELECT machine_id FROM machines WHERE name = ?)"
    connection.execute(
        "INSERT INTO checkouts (member_id, machine_id, cf_project_id, path, "
        f"added_at, updated_at, owner_id) VALUES (?, {machine}, 'cf-data', "
        f"'/work/data', ?, ?, {OWNER})",
        (MEMBER, MACHINE_NAME, STAMP, STAMP),
    )
    connection.execute(
        "UPDATE machines SET report_claim_id = ?, report_claimed_at = ? WHERE name = ?",
        (REPORT_CLAIM, STAMP, MACHINE_NAME),
    )
    connection.execute(
        "INSERT INTO machine_runs (machine_id, owner_id, reported_at, document) "
        f"VALUES ({machine}, {OWNER}, ?, ?)",
        (MACHINE_NAME, STAMP, RUNS_DOCUMENT),
    )
