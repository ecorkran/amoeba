"""The schema-30 fixture is what it says: stamped 30, with sound references, a case in
each state and closed each way there was, one with look-ups and orders, a notice, an
answer to a case, and a highest case number that no row has."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from amoeba.store.case_values import CaseState
from store.schema_29 import ORDERING_CASE
from store.schema_30 import (
    ANSWER_ID,
    ANSWERED_CASE,
    DELETED_CASE,
    LEFT_CASE,
    NOTICE_ID,
    SCHEMA_THIRTY,
    build_schema_30_store,
)
from store.table_dump import dump_tables


def test_it_is_a_sound_schema_30_store(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_30_store(path)
    with closing(sqlite3.connect(path)) as connection:
        stamp = connection.execute("SELECT version FROM schema_meta").fetchone()[0]
        assert stamp == SCHEMA_THIRTY
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        tables = dump_tables(connection)
    cases = {case["case_id"]: case for case in tables["cases"]}
    assert {case["state"] for case in cases.values()} == set(CaseState)
    assert {case["closed_reason"] for case in cases.values()} == {
        None,
        "aged",
        "he_wrote",
        "answered",
        "dismissed",
    }
    assert all("mandate_id" not in case for case in cases.values())
    assert cases[ORDERING_CASE]["orders"] != "[]"
    assert cases[ORDERING_CASE]["look_ups"] != "[]"
    assert cases[LEFT_CASE]["question"] == "Now or Friday?"
    assert DELETED_CASE not in cases
    assert {"name": "cases", "seq": DELETED_CASE} in tables["sqlite_sequence"]


def test_its_notice_and_its_answer_name_their_cases(tmp_path: Path) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_30_store(path)
    with closing(sqlite3.connect(path)) as connection:
        messages = {
            message["message_id"]: message
            for message in dump_tables(connection)["messages"]
        }
    notice, answer = messages[NOTICE_ID], messages[ANSWER_ID]
    assert (notice["kind"], notice["case_id"]) == ("notice", LEFT_CASE)
    assert (answer["kind"], answer["case_id"]) == ("user", ANSWERED_CASE)
