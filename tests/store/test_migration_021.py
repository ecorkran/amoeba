"""Migration 021: the conversation a hook's report came from (slice 382, D1)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_20 import REPORTED_SESSIONS, build_schema_20_store
from store.table_dump import dump_tables, without_migration_022


def test_it_only_adds(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_20_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        before = dump_tables(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION

        after = without_migration_022(dump_tables(connection))
        reports = after["session_reports"]
        assert len(reports) == len(REPORTED_SESSIONS)
        assert [row.pop("conversation_id") for row in reports] == [None, None]
        assert after == before
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
