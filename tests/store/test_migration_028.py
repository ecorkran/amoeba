"""Migration 028: what the judge looked up, on its case (slice 322)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store_open import open_local_store

from amoeba.store.case_look_ups import look_ups_of
from amoeba.store.case_values import CaseState
from amoeba.store.cases import get_case
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.case_support import OPENED_AT
from store.schema_27 import build_schema_27_store
from store.table_dump import dump_tables, without_migration_028


def test_every_row_is_kept_and_no_case_has_look_ups(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_27_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        before = dump_tables(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION

        after = dump_tables(connection)
        assert len(after["cases"]) == len(CaseState)
        assert without_migration_028(after) == before
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_an_old_case_is_read_with_no_look_ups(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_27_store(path)
    with open_local_store(path) as store, store.read() as transaction:
        for number, state in enumerate(CaseState, start=1):
            case = get_case(transaction, number, OPENED_AT)
            assert case is not None
            assert case.status.state is state
            assert look_ups_of(transaction, number) == ()
