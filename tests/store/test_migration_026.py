"""Migration 026: the index of answers with no outcome, and no row changed."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files
from amoeba.store.sql_local_work import SELECT_RESUME_WORK
from store.schema_24 import build_schema_24_store
from store.table_dump import dump_tables, without_migration_027

SCHEMA_TWENTY_FIVE: Final = 25


def _migrate_to_twenty_five(connection: sqlite3.Connection) -> None:
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_FIVE]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_FIVE)
        assert migrate(connection) == SCHEMA_TWENTY_FIVE


def _indexes(connection: sqlite3.Connection) -> set[str]:
    rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'index'")
    return {str(row[0]) for row in rows}


def test_it_adds_one_index_and_changes_no_row(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_24_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        _migrate_to_twenty_five(connection)
        rows, indexes = dump_tables(connection), _indexes(connection)

        migrate(connection)

        assert without_migration_027(dump_tables(connection)) == rows
        added = _indexes(connection) - indexes
        # Those of cases, and of the tables of 031 with SQLite's own for them.
        later = ("cases_", "mandate", "sqlite_autoindex_mandate")
        assert {name for name in added if not name.startswith(later)} == {
            "answers_without_outcome",
            "messages_notices",  # from 030
        }
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_the_answers_to_deliver_are_found_without_reading_the_others() -> None:
    """The first step is the index of answers with no outcome, and each other step
    looks up its rows: started from the machine's questions, it read every one there
    ever was, on every call of a machine."""
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as connection:
        migrate(connection)
        plan = [
            str(row[3])
            for row in connection.execute(
                f"EXPLAIN QUERY PLAN {SELECT_RESUME_WORK}", (1, "answered", "")
            )
        ]
    assert plan[0].startswith("SCAN answers USING INDEX answers_without_outcome"), plan
    scans = [step for step in plan[1:] if step.startswith("SCAN")]
    assert scans == [], plan
    assert not any("TEMP B-TREE" in step for step in plan), plan
