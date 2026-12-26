"""The schema-21 fixture is what it says: stamped 21, with sound references."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store.schema_21 import DELETED_SEQ, SCHEMA_TWENTY_ONE, build_schema_21_store


def test_it_is_a_sound_schema_21_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_21_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        given = connection.execute(
            "SELECT seq FROM sqlite_sequence WHERE name = 'answers'"
        ).fetchall()
        assert stamp == SCHEMA_TWENTY_ONE
        assert given == [(DELETED_SEQ,)]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
