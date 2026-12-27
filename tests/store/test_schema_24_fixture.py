"""The schema-24 fixture is what it says: stamped 24, with sound references, a request
in every state, a deleted said number and a rules report."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store.schema_24 import (
    DELETED_SAID,
    REQUEST_STATES,
    RULES_DOCUMENT,
    SCHEMA_TWENTY_FOUR,
    build_schema_24_store,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_24_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_24_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_FOUR
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        dump = dump_tables(connection)
    assert {row["state"] for row in dump["messages"]} == {None, *REQUEST_STATES}
    assert max(int(str(row["id"])) for row in dump["said_records"]) < DELETED_SAID
    assert {"name": "said_records", "seq": DELETED_SAID} in dump["sqlite_sequence"]
    assert [row["document"] for row in dump["machine_rules"]] == [RULES_DOCUMENT]
