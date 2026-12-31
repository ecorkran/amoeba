"""Migration 018: the record of the user's words (slice 271, D5)."""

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
        if table == "messages":
            # 018 adds two columns, 025 three, 030 two
            assert all(row[-7:] == (None,) * 7 for row in after)
            after = [row[:-7] for row in after]
        if table == "deliveries":  # 025 adds one column
            assert all(row[-1] is None for row in after)
            after = [row[:-1] for row in after]
        if table == "machines":  # 022 adds three columns, 024 one
            assert all(row[-4:] == (None,) * 4 for row in after)
            after = [row[:-4] for row in after]
        if table == "pm_marker":  # 027 adds one column
            assert all(row[-1] == 0 for row in after)
            after = [row[:-1] for row in after]
        if table == "sqlite_sequence":
            continue
        assert after == before[table], table
    assert _rows(connection, "said_records") == []
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_a_record_with_no_owner_is_refused(connection: sqlite3.Connection) -> None:
    migrate(connection)

    with pytest.raises(sqlite3.IntegrityError, match="said_records: owner_id"):
        connection.execute(
            "INSERT INTO said_records (session_id, entry_uuid, machine, directory, "
            "text, text_cut, question_cut, written_at, expires_at, source) "
            "VALUES ('s', 'u', 'm', '/d', 'words', 0, 0, 'now', 'later', 'session')"
        )
