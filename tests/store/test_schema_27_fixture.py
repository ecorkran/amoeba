"""The schema-27 fixture is what it says: stamped 27, with sound references and a case
in each state, none of which can hold a look-up."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.case_values import CaseState
from store.schema_27 import SCHEMA_TWENTY_SEVEN, build_schema_27_store
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_27_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_27_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_SEVEN
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        cases = dump_tables(connection)["cases"]
    assert [case["state"] for case in cases] == list(CaseState)
    assert all("look_ups" not in case for case in cases)
