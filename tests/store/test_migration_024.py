"""Migration 024: each machine's rules report and its claim (slice 385, D3, D5)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_23 import build_schema_23_store
from store.table_dump import dump_tables, without_migration_024


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_23_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def test_no_row_changes_and_nothing_is_reported_yet(old: sqlite3.Connection) -> None:
    before = dump_tables(old)

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    after = dump_tables(old)
    assert after["machine_rules"] == []
    assert {row["rules_claim_id"] for row in after["machines"]} == {None}
    assert without_migration_024(after) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


def test_a_report_with_no_owner_is_refused(old: sqlite3.Connection) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="owner_id is required"):
        old.execute(
            "INSERT INTO machine_rules (machine_id, reported_at, document) "
            "SELECT machine_id, created_at, '{}' FROM machines LIMIT 1"
        )
