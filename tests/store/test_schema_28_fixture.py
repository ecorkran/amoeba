"""The schema-28 fixture is what it says: stamped 28, with sound references, a case in
each state, one that fills every column, and a highest number that no row has."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.case_values import CaseState
from store.schema_28 import (
    DELETED_CASE,
    FULL_CASE,
    SCHEMA_TWENTY_EIGHT,
    build_schema_28_store,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_28_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_28_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_EIGHT
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        tables = dump_tables(connection)
    cases = tables["cases"]
    assert [case["state"] for case in cases] == [*CaseState, CaseState.CLOSED]
    assert all("orders" not in case for case in cases)
    assert [case["case_id"] for case in cases if None not in case.values()] == [
        FULL_CASE
    ]
    assert [case["case_id"] for case in cases if case["look_ups"] != "[]"] == [
        FULL_CASE
    ]
    assert {"name": "cases", "seq": DELETED_CASE} in tables["sqlite_sequence"]
