"""Migration 027: the table of cases and the marker of the decisions (slice 320)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest

from amoeba.store.case_values import CaseReason, CaseState
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.case_support import case_row, insert_case_row
from store.schema_26 import MARKER, build_schema_26_store
from store.table_dump import dump_tables, without_migration_027


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_26_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def test_no_row_changes_and_no_decision_is_read_yet(old: sqlite3.Connection) -> None:
    before = dump_tables(old)

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    after = dump_tables(old)
    assert after["cases"] == []
    assert after["pm_marker"] == [
        {"id": 1, "last_seen_seq": MARKER, "last_seen_decision": 0}
    ]
    assert without_migration_027(after) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize("state", CaseState)
def test_each_state_is_accepted_in_its_form(
    old: sqlite3.Connection, state: CaseState
) -> None:
    migrate(old)

    number = insert_case_row(old, case_row(state))

    assert old.execute("SELECT case_id, state FROM cases").fetchall() == [
        (number, state.value)
    ]


def test_words_are_accepted_on_a_case_closed_by_them(old: sqlite3.Connection) -> None:
    migrate(old)

    insert_case_row(
        old,
        case_row(
            CaseState.CLOSED,
            closed_reason="he_wrote",
            closed_said=7,
            closed_words="Take the second.",
        ),
    )


@pytest.mark.parametrize(
    ("state", "broken"),
    [
        (CaseState.JUDGING, {"reason": CaseReason.NO_REPLY.value}),
        (CaseState.SETTLED, {"reason": CaseReason.DECLINED.value}),
        (CaseState.FOR_PM, {"reason": None}),
        (CaseState.CLOSED, {"reason": None}),
        (CaseState.JUDGING, {"judge_by": None}),
        (CaseState.FOR_PM, {"closed_reason": "aged"}),
        (CaseState.CLOSED, {"closed_reason": None}),
        (CaseState.CLOSED, {"closed_said": 7}),
        (CaseState.CLOSED, {"closed_words": "Take the second."}),
        (CaseState.FOR_PM, {"closed_said": 7}),
        (CaseState.FOR_PM, {"closed_words": "Take the second."}),
        (CaseState.JUDGING, {"state": "open"}),
        (CaseState.FOR_PM, {"reason": "tired"}),
        (CaseState.CLOSED, {"closed_reason": "bored"}),
        (CaseState.JUDGING, {"entry_point": "elsewhere"}),
        (CaseState.JUDGING, {"message_cut": 2}),
    ],
)
def test_a_row_that_breaks_a_rule_is_refused(
    old: sqlite3.Connection, state: CaseState, broken: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        insert_case_row(old, case_row(state) | broken)


def test_a_decision_number_is_given_once(old: sqlite3.Connection) -> None:
    migrate(old)
    insert_case_row(old, case_row(CaseState.SETTLED))

    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        insert_case_row(old, case_row(CaseState.SETTLED))


def test_a_case_with_no_owner_is_refused(old: sqlite3.Connection) -> None:
    migrate(old)
    row = case_row(CaseState.JUDGING)
    names, marks = ", ".join(row), ", ".join("?" for _ in row)

    with pytest.raises(sqlite3.IntegrityError, match="owner_id is required"):
        old.execute(
            f"INSERT INTO cases ({names}) VALUES ({marks})",  # noqa: S608
            tuple(row.values()),
        )
