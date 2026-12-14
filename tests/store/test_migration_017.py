"""Migration 017: membership as its own record (slice 267, D1, D2, D9)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from store.schema_16 import SCHEMA_SIXTEEN, build_schema_16_store


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_16_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def test_the_fixture_is_a_sound_schema_16_store(
    connection: sqlite3.Connection,
) -> None:
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
    stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
    assert stamp == SCHEMA_SIXTEEN
