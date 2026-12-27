"""A schema-21 store, the last one whose answers know two doors (slice 383).

Modeled on ``schema_20``: migrated to 21 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 022
changes. It holds what ``schema_20`` inserts, one question, and its answers: one from
each door, one from before the door was recorded, one automatic, and one deleted
afterwards, so ``sqlite_sequence`` is above the highest ``seq`` kept.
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
from store.schema_20 import insert_schema_20_rows

SCHEMA_TWENTY_ONE: Final = 21
RUN_ID: Final = "run-1"
#: Each kept answer: who gave it, and its door.
KEPT_ANSWERS: Final = (
    ("pm", "cli"),
    ("pm", "mcp"),
    ("pm", None),
    ("answerer", None),
)
#: The number of the answer that was deleted: the highest one given.
DELETED_SEQ: Final = len(KEPT_ANSWERS) + 1


def migrate_to_twenty_one(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 21 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_ONE]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_ONE)
        assert migrate(connection) == SCHEMA_TWENTY_ONE


def build_schema_21_store(path: Path) -> None:
    """Write a schema-21 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_one(connection)
        connection.execute("BEGIN")
        insert_schema_21_rows(connection)
        connection.execute("COMMIT")


def insert_schema_21_rows(connection: sqlite3.Connection) -> None:
    """The rows described above, for a store at schema 21 or later."""
    insert_schema_20_rows(connection)
    connection.execute(
        "INSERT INTO questions (run_id, paused_at, member_id, question, checkout, "
        "state, claimed_at, updated_at, owner_id, machine_id) VALUES "
        f"(?, ?, ?, 'Which color?', '/work/data', 'answered', ?, ?, {OWNER}, "
        "(SELECT machine_id FROM machines WHERE name = ?))",
        (RUN_ID, STAMP, MEMBER, STAMP, STAMP, MACHINE_NAME),
    )
    for answered_by, via in (*KEPT_ANSWERS, ("pm", "cli")):
        insert_answer(connection, answered_by=answered_by, via=via)
    connection.execute("DELETE FROM answers WHERE seq = ?", (DELETED_SEQ,))


def insert_answer(
    connection: sqlite3.Connection, *, answered_by: str = "pm", via: str | None
) -> int | None:
    """One answer to the fixture's question by plain SQL; its ``seq``."""
    return connection.execute(
        "INSERT INTO answers (run_id, paused_at, answered_by, answer, recorded_at, "
        "resume_outcome, resume_detail, resume_start_count, via, owner_id) VALUES "
        f"(?, ?, ?, 'teal', ?, 'refused', 'busy', 2, ?, {OWNER})",
        (RUN_ID, STAMP, answered_by, STAMP, via),
    ).lastrowid
