"""The schema-20 fixture is a sound store at schema 20 (slice 382)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.migrations import read_schema_version
from store.schema_20 import SCHEMA_TWENTY, build_schema_20_store


def test_the_fixture_is_a_sound_schema_20_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_20_store(path)

    with closing(sqlite3.connect(path)) as connection:
        assert read_schema_version(connection) == SCHEMA_TWENTY
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
