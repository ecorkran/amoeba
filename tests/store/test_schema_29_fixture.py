"""The schema-29 fixture is what it says: stamped 29, with sound references, a case in
each state and closed each way there was, one with look-ups and orders, a message of
each kind, the user's in each state, and a highest case number that no row has."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.case_values import CaseState
from store.schema_29 import (
    DELETED_CASE,
    ORDERING_CASE,
    SCHEMA_TWENTY_NINE,
    USER_MESSAGE_ENDS,
    build_schema_29_store,
    user_message_id,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_29_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_29_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_TWENTY_NINE
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        tables = dump_tables(connection)
    cases = tables["cases"]
    assert {case["state"] for case in cases} == set(CaseState)
    assert {case["closed_reason"] for case in cases} == {None, "aged", "he_wrote"}
    assert all("needs" not in case for case in cases)
    ordering = [case for case in cases if case["orders"] != "[]"]
    assert [case["case_id"] for case in ordering] == [ORDERING_CASE]
    assert ordering[0]["look_ups"] != "[]"
    assert {"name": "cases", "seq": DELETED_CASE} in tables["sqlite_sequence"]


def test_it_has_a_message_of_each_kind_and_the_users_in_each_state(
    tmp_path: Path,
) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_29_store(path)
    with closing(sqlite3.connect(path)) as connection:
        tables = dump_tables(connection)
    messages = {message["message_id"]: message for message in tables["messages"]}
    assert {message["kind"] for message in messages.values()} == {
        "request",
        "note",
        "user",
    }
    for state, end in USER_MESSAGE_ENDS.items():
        assert messages[user_message_id(state)]["state"] == state
        told = [
            delivery["event"]
            for delivery in tables["deliveries"]
            if delivery["message_id"] == user_message_id(state)
        ]
        assert told == (["sent"] if end is None else ["sent", end])
