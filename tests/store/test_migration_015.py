"""Migration 015: the `adoption` table and the closed mark's reason (slice 264, D6)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.errors import LocalStoreClosedError, StoreError
from amoeba.store.migrations import (
    EXPECTED_SCHEMA_VERSION,
    migrate,
    read_schema_version,
)
from amoeba.store.set_aside import holds_closed_mark
from amoeba.store.vocabulary import ClosedMarkReason
from store.schema_14 import (
    HUB_ADDRESS,
    STAMP,
    build_schema_14_store,
)

ADOPTION_INSERT = (
    "INSERT INTO adoption (adoption_key, loaded_sha256, loaded_at, counts) "
    "VALUES (?, 'abc', ?, '{}')"
)


@pytest.fixture
def schema_14(tmp_path: Path) -> Path:
    path = tmp_path / "old.sqlite3"
    build_schema_14_store(path, with_mark=True)
    return path


@pytest.fixture
def connection(schema_14: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(schema_14, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


def _count(connection: sqlite3.Connection, table: str) -> int:
    return int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


def test_a_schema_14_store_migrates_with_its_rows_and_an_empty_adoption_table(
    connection: sqlite3.Connection,
) -> None:
    tables = ("programs", "machines", "owners", "closed_mark")
    before = {table: _count(connection, table) for table in tables}

    assert migrate(connection) == EXPECTED_SCHEMA_VERSION
    assert read_schema_version(connection) == EXPECTED_SCHEMA_VERSION

    assert {table: _count(connection, table) for table in tables} == before
    assert _count(connection, "adoption") == 0


def test_a_second_adoption_row_is_refused(connection: sqlite3.Connection) -> None:
    migrate(connection)
    connection.execute(ADOPTION_INSERT, (1, STAMP))

    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("INSERT INTO adoption VALUES (2, 'def', ?, '{}')", (STAMP,))
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(ADOPTION_INSERT, (1, STAMP))


def test_closed_mark_has_a_reason_that_only_takes_the_two_values(
    connection: sqlite3.Connection,
) -> None:
    migrate(connection)
    columns = [row[1] for row in connection.execute("PRAGMA table_info(closed_mark)")]
    assert "reason" in columns

    for reason in ClosedMarkReason:
        connection.execute("UPDATE closed_mark SET reason = ?", (reason.value,))
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("UPDATE closed_mark SET reason = 'other'")


def test_a_mark_written_before_the_migration_is_set_to_handed_over(
    schema_14: Path,
) -> None:
    with open_local_store(schema_14) as store, store.read() as transaction:
        row = transaction.execute(
            "SELECT hub_address, reason FROM closed_mark"
        ).fetchone()
    assert (row[0], row[1]) == (HUB_ADDRESS, ClosedMarkReason.HANDED_OVER.value)

    with open_local_store(schema_14) as store:
        with (
            pytest.raises(LocalStoreClosedError, match="handed over") as raised,
            store.write(),
        ):
            pass
    assert HUB_ADDRESS in str(raised.value)


def test_the_mark_of_a_schema_14_store_is_read_without_migrating_it(
    schema_14: Path,
) -> None:
    # `_mark_of` reads on a read-only connection with no migration (264 D6).
    assert holds_closed_mark(schema_14)
    with closing(sqlite3.connect(schema_14)) as connection:
        assert read_schema_version(connection) == 14


def test_a_mark_with_no_reason_is_refused_as_damage_not_read_as_handed_over(
    schema_14: Path,
) -> None:
    with open_local_store(schema_14):
        pass  # opening migrates, which sets the older mark's reason
    with closing(sqlite3.connect(schema_14)) as connection:
        connection.execute("UPDATE closed_mark SET reason = NULL")
        connection.commit()

    with open_local_store(schema_14) as store:
        with pytest.raises(StoreError, match="has no reason") as raised, store.write():
            pass
    assert not isinstance(raised.value, LocalStoreClosedError)
