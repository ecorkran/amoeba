"""The schema-22 fixture is what it says: stamped 22, with sound references and a row
in every table migration 023 indexes."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store.schema_22 import SCHEMA_TWENTY_TWO, build_schema_22_store
from store.table_dump import dump_tables

INDEXED_TABLES = {
    "messages",
    "questions",
    "answers",
    "releases",
    "standing_answers",
    "wakes",
    "said_records",
    "session_reports",
}


def test_it_is_a_sound_schema_22_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_22_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_TWO
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        dump = dump_tables(connection)
    assert {table for table in INDEXED_TABLES if not dump[table]} == set()
