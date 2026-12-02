"""Migration 016: the three invite columns on `machines` (slice 270, D3)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.migrations import (
    EXPECTED_SCHEMA_VERSION,
    migrate,
    read_schema_version,
)
from store.schema_15 import MACHINE_NAME, TOKEN_HASH, build_schema_15_store

INVITE_COLUMNS = "invite_key, invite_expires_at, invite_wrong_tries"


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_15_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def test_a_schema_15_store_migrates_and_the_machine_keeps_its_token(
    connection: sqlite3.Connection,
) -> None:
    assert migrate(connection) == EXPECTED_SCHEMA_VERSION
    assert read_schema_version(connection) == EXPECTED_SCHEMA_VERSION

    row = connection.execute(
        f"SELECT token_hash, {INVITE_COLUMNS} FROM machines WHERE name = ?",
        (MACHINE_NAME,),
    ).fetchone()
    assert tuple(row) == (TOKEN_HASH, None, None, 0)


def test_a_new_store_is_at_the_latest_version_with_the_columns(
    tmp_path: Path,
) -> None:
    with closing(sqlite3.connect(tmp_path / "new.sqlite3", isolation_level=None)) as c:
        assert migrate(c) == EXPECTED_SCHEMA_VERSION
        names = [row[1] for row in c.execute("PRAGMA table_info(machines)")]
    assert {"invite_key", "invite_expires_at", "invite_wrong_tries"} <= set(names)
