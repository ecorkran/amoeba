"""The schema-19 fixture is a sound store at schema 19 (slice 381)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.migrations import read_schema_version
from store.schema_19 import SCHEMA_NINETEEN, build_schema_19_store


def test_the_fixture_is_a_sound_schema_19_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_19_store(path)

    with closing(sqlite3.connect(path)) as connection:
        assert read_schema_version(connection) == SCHEMA_NINETEEN
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
