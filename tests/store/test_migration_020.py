"""Migration 020: session reports and the client process (slice 381, D1, D2, D9)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_19 import OWNER, build_schema_19_store
from store.table_dump import dump_tables, without_migration_022


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_19_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def test_it_only_adds(connection: sqlite3.Connection) -> None:
    before = dump_tables(connection)

    assert migrate(connection) == EXPECTED_SCHEMA_VERSION

    after = without_migration_022(dump_tables(connection))
    assert after.pop("session_reports") == []
    assert len(after["sessions"]) == 2
    assert [row.pop("client_process") for row in after["sessions"]] == [None, None]
    assert after == before
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize(
    ("state", "source", "owner", "refusal"),
    [
        ("working", "hook", "NULL", "session_reports: owner_id"),
        ("silent", "hook", OWNER, "CHECK constraint failed: state"),
        ("working", "person", OWNER, "CHECK constraint failed: source"),
    ],
)
def test_a_row_the_schema_does_not_allow_is_refused(
    connection: sqlite3.Connection, state: str, source: str, owner: str, refusal: str
) -> None:
    migrate(connection)

    with pytest.raises(sqlite3.IntegrityError, match=refusal):
        connection.execute(
            "INSERT INTO session_reports (session_id, member_id, machine, state, "
            f"source, reported_at, owner_id) VALUES ('s', 'm', 'd', ?, ?, 'now', {owner})",  # noqa: S608,E501
            (state, source),
        )
