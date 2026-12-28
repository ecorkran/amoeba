"""The schema-26 fixture is what it says: stamped 26, with sound references, a message
of the user's with its record, and a marker above 0."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from store.schema_26 import (
    MARKER,
    PAGE_KEY,
    SCHEMA_TWENTY_SIX,
    USER_MESSAGE_ID,
    build_schema_26_store,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_26_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_26_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_SIX
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        dump = dump_tables(connection)
    (message,) = [row for row in dump["messages"] if row["kind"] == "user"]
    (words,) = [row for row in dump["said_records"] if row["source"] == "page"]
    assert message["message_id"] == USER_MESSAGE_ID
    assert message["said_id"] == words["id"]
    assert words["entry_uuid"] == PAGE_KEY
    assert dump["pm_marker"] == [{"id": 1, "last_seen_seq": MARKER}]
