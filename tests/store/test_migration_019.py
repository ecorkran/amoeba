"""Migration 019: view codes and sign-ins (slice 380, D1, D3, D8)."""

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
from store.schema_18 import SCHEMA_EIGHTEEN, build_schema_18_store

NEW_TABLES = ("view_codes", "view_sign_ins")


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_18_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def test_the_fixture_is_a_sound_schema_18_store(
    connection: sqlite3.Connection,
) -> None:
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
    assert read_schema_version(connection) == SCHEMA_EIGHTEEN


def _tables(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    return [row[0] for row in rows]


def _rows(connection: sqlite3.Connection, table: str) -> list[tuple[object, ...]]:
    # The table name comes from the fixture's own schema.
    return connection.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()  # noqa: S608


def test_it_only_adds(connection: sqlite3.Connection) -> None:
    kept = [name for name in _tables(connection) if name != "schema_meta"]
    before = {table: _rows(connection, table) for table in kept}

    assert migrate(connection) == EXPECTED_SCHEMA_VERSION

    for table in kept:
        after = _rows(connection, table)
        if table == "sessions":  # migration 020 adds a column
            assert all(row[-1] is None for row in after)
            after = [row[:-1] for row in after]
        if table == "machines":  # 022 adds three columns, 024 one
            assert all(row[-4:] == (None,) * 4 for row in after)
            after = [row[:-4] for row in after]
        if table == "said_records":  # 025 adds a column
            assert all(row[-1] == "session" for row in after)
            after = [row[:-1] for row in after]
        if table == "pm_marker":  # 027 adds one column
            assert all(row[-1] == 0 for row in after)
            after = [row[:-1] for row in after]
        if table == "sqlite_sequence":  # made by the rebuilds of 022 and 029
            after = [row for row in after if row not in {("answers", 0), ("cases", 0)}]
        assert after == before[table], table
    for table in NEW_TABLES:
        assert _rows(connection, table) == []
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize(
    ("table", "hash_column"),
    [("view_codes", "code_hash"), ("view_sign_ins", "sign_in_hash")],
)
def test_a_row_with_no_owner_is_refused(
    connection: sqlite3.Connection, table: str, hash_column: str
) -> None:
    migrate(connection)

    with pytest.raises(sqlite3.IntegrityError, match=f"{table}: owner_id"):
        connection.execute(
            f"INSERT INTO {table} ({hash_column}, created_at, expires_at) "  # noqa: S608
            "VALUES ('h', 'now', 'later')"
        )
