"""Migration 029: ``cases`` rebuilt for three reasons more, with its orders and the
check's model (slice 323)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_cases
from amoeba.store.case_orders import orders_of, uses_in
from amoeba.store.case_values import MANDATE_REASONS, CaseReason, CaseState
from amoeba.store.cases import get_case
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.case_support import CONVERSATION, OPENED_AT, case_row, insert_case_row
from store.schema_28 import (
    DELETED_CASE,
    FULL_CASE,
    build_schema_28_store,
    migrate_to_twenty_eight,
)
from store.table_dump import dump_tables, without_migration_029


@pytest.fixture
def path(tmp_path: Path) -> Path:
    path = tmp_path / "old.sqlite3"
    build_schema_28_store(path)
    return path


@pytest.fixture
def old(path: Path) -> Generator[sqlite3.Connection, None, None]:
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def _named(connection: sqlite3.Connection, kind: str) -> dict[str, str]:
    """The indexes or triggers of ``cases``, with their SQL on one line."""
    rows = connection.execute(
        "SELECT name, sql FROM sqlite_master WHERE tbl_name = 'cases' "
        "AND type = ? AND sql IS NOT NULL",
        (kind,),
    )
    return {str(name): " ".join(str(sql).split()) for name, sql in rows}


def test_every_row_is_kept_and_no_case_has_orders(old: sqlite3.Connection) -> None:
    before = dump_tables(old)
    assert len(before["cases"]) == FULL_CASE

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    assert without_migration_029(dump_tables(old)) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


def test_the_columns_are_those_of_before_and_two_more_first(
    old: sqlite3.Connection,
) -> None:
    def columns() -> list[tuple[object, ...]]:
        # Name, type, not null, default and primary key, in order.
        return [row[1:] for row in old.execute("PRAGMA table_info(cases)")]

    before = columns()

    migrate(old)

    assert columns()[: len(before) + 2] == [
        *before,
        ("orders", "TEXT", 1, "'[]'", 0),
        ("check_model", "TEXT", 0, None, 0),
    ]
    assert [row[2:5] for row in old.execute("PRAGMA foreign_key_list(cases)")] == [
        ("owners", "owner_id", "owner_id")
    ]


def test_the_indexes_and_the_trigger_are_carried_word_for_word(
    old: sqlite3.Connection,
) -> None:
    indexes, triggers = _named(old, "index"), _named(old, "trigger")
    assert (len(indexes), list(triggers)) == (8, ["cases_owner_required"])

    migrate(old)

    after = _named(old, "index")
    ordering = after.pop("cases_ordering")
    after.pop("cases_of_conversation")  # from 030
    after.pop("cases_holding")  # from 031
    assert after == indexes
    assert ordering.endswith(f"(conversation_id) WHERE {sql_cases.ORDERED}")
    assert _named(old, "trigger") == triggers


def test_the_next_case_number_is_above_every_number_given(
    old: sqlite3.Connection,
) -> None:
    migrate(old)

    assert insert_case_row(old, case_row(CaseState.JUDGING)) == DELETED_CASE + 1


def test_the_next_number_is_new_when_every_case_was_deleted(
    old: sqlite3.Connection,
) -> None:
    old.execute("DELETE FROM cases")

    migrate(old)

    assert insert_case_row(old, case_row(CaseState.JUDGING)) == DELETED_CASE + 1


def test_a_store_that_never_held_a_case_migrates(tmp_path: Path) -> None:
    with closing(sqlite3.connect(tmp_path / "new", isolation_level=None)) as connection:
        migrate_to_twenty_eight(connection)
        before = dump_tables(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION

        assert without_migration_029(dump_tables(connection)) == before
        assert insert_case_row(connection, case_row(CaseState.JUDGING)) == 1


@pytest.mark.parametrize("reason", sorted(set(CaseReason) - MANDATE_REASONS))
def test_each_reason_is_accepted(old: sqlite3.Connection, reason: CaseReason) -> None:
    migrate(old)

    insert_case_row(old, case_row(CaseState.FOR_PM, reason=reason.value))


def test_another_reason_is_refused(old: sqlite3.Connection) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        insert_case_row(old, case_row(CaseState.FOR_PM, reason="tired"))


def test_a_case_with_no_owner_is_refused(old: sqlite3.Connection) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="owner_id is required"):
        old.execute(
            "INSERT INTO cases SELECT * FROM (SELECT * FROM cases LIMIT 0) "
            "UNION ALL SELECT 99, entry_point, member_id, machine, directory, "
            "conversation_id, asked, message, message_cut, requests, seen_entries, "
            "state, reason, detail, state_changed_at, opened_at, judge_by, judged_at, "
            "closes_at, expires_at, decision, based_on, decision_no, model, cost_usd, "
            "seconds, closed_reason, closed_said, closed_words, NULL, look_ups, "
            "orders, check_model, needs, question, recommendation, closed_via, "
            "took_recommendation, mandate_id FROM cases WHERE state = 'judging'"
        )


def test_an_old_case_is_read_with_no_orders_and_no_uses(path: Path) -> None:
    with open_local_store(path) as store, store.read() as transaction:
        case = get_case(transaction, FULL_CASE, OPENED_AT)
        assert case is not None
        assert case.check_model is None
        assert orders_of(transaction, FULL_CASE) == ()
        assert uses_in(transaction, CONVERSATION) == {}
