"""Migration 018: the record of the user's words (slice 271, D5)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.migrations import read_schema_version
from store.schema_17 import SCHEMA_SEVENTEEN, build_schema_17_store


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_17_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def test_the_fixture_is_a_sound_schema_17_store(
    connection: sqlite3.Connection,
) -> None:
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
    assert read_schema_version(connection) == SCHEMA_SEVENTEEN
