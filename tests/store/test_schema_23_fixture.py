"""The schema-23 fixture is what it says: stamped 23, with sound references, a report
claim and a stored runs report."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store.schema_23 import (
    REPORT_CLAIM,
    RUNS_DOCUMENT,
    SCHEMA_TWENTY_THREE,
    build_schema_23_store,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_23_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_23_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_THREE
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        dump = dump_tables(connection)
    assert REPORT_CLAIM in {row["report_claim_id"] for row in dump["machines"]}
    assert [row["document"] for row in dump["machine_runs"]] == [RUNS_DOCUMENT]
    assert len(dump["checkouts"]) == 1
