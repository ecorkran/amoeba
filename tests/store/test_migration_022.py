"""Migration 022: the page's door, answer numbers that are never given twice, and a
machine's report claim (slice 383, D5, D6)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.adoption import DEFER_FOREIGN_KEYS, DELETE_STATEMENTS
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_19 import insert_rows
from store.schema_21 import (
    DELETED_SEQ,
    KEPT_ANSWERS,
    build_schema_21_store,
    insert_answer,
    migrate_to_twenty_one,
)
from store.table_dump import (
    REPORT_CLAIM_COLUMNS,
    dump_tables,
    without_migration_024,
)


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_21_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def _given_numbers(connection: sqlite3.Connection) -> list[tuple[object]]:
    return connection.execute(
        "SELECT seq FROM sqlite_sequence WHERE name = 'answers'"
    ).fetchall()


def test_every_answer_is_kept_and_the_next_number_is_new(
    old: sqlite3.Connection,
) -> None:
    before = dump_tables(old)
    assert len(before["answers"]) == len(KEPT_ANSWERS)

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    after = without_migration_024(dump_tables(old))
    for machine in after["machines"]:
        assert [machine.pop(column) for column in REPORT_CLAIM_COLUMNS] == [None] * 3
    # The tables' own rows in sqlite_sequence may change order, never value.
    for dump in (before, after):
        dump["sqlite_sequence"].sort(key=lambda row: str(row["name"]))
    assert after == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []
    assert _given_numbers(old) == [(DELETED_SEQ,)]
    assert insert_answer(old, via="page") == DELETED_SEQ + 1
    assert _given_numbers(old) == [(DELETED_SEQ + 1,)]


def test_via_takes_the_page_and_no_other_door(old: sqlite3.Connection) -> None:
    migrate(old)

    insert_answer(old, via="page")
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        insert_answer(old, via="other")


def test_an_answer_with_no_owner_is_still_refused(old: sqlite3.Connection) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="owner_id is required"):
        old.execute(
            "INSERT INTO answers (run_id, paused_at, answered_by, answer, "
            "recorded_at) SELECT run_id, paused_at, 'pm', 'x', claimed_at "
            "FROM questions"
        )


def test_an_emptied_store_still_never_gives_a_number_twice(
    old: sqlite3.Connection,
) -> None:
    question = old.execute("SELECT * FROM questions").fetchone()
    # As `hub empty` did at schema 21, which had none of the later tables.
    tables = dump_tables(old)
    old.execute("BEGIN")
    old.execute(DEFER_FOREIGN_KEYS)
    for table, statement in DELETE_STATEMENTS.items():
        if table in tables:
            old.execute(statement)
    old.execute("COMMIT")

    migrate(old)

    assert _given_numbers(old) == [(DELETED_SEQ,)]
    old.execute("DELETE FROM machines")
    insert_rows(old)
    marks = ", ".join("?" for _ in question)
    old.execute("PRAGMA foreign_keys=OFF")
    old.execute(f"INSERT INTO questions VALUES ({marks})", question)  # noqa: S608
    assert insert_answer(old, via="page") == DELETED_SEQ + 1


def test_a_store_that_never_held_an_answer_migrates(tmp_path: Path) -> None:
    with closing(sqlite3.connect(tmp_path / "new", isolation_level=None)) as connection:
        migrate_to_twenty_one(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION
        assert _given_numbers(connection) in ([], [(0,)])
