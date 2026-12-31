"""The reads of the list of cases (slice 324, 4.3): each searches its index, and none
takes a private text."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_case_list
from amoeba.store.case_list import looked_at, with_order_not_allowed
from amoeba.store.store import Store
from store.case_support import OPENED

STATEMENTS = {
    "SELECT_WAITING_CASES": (
        (OPENED, OPENED),
        ("cases_closing (closes_at>?)", "cases_judging (judge_by<?)"),
    ),
    "SELECT_LOOKED_AT": (("[1]",), ("INTEGER PRIMARY KEY (rowid=?)",)),
    "SELECT_ORDERS_NOT_ALLOWED": (
        ("[1]", "release"),
        ("INTEGER PRIMARY KEY (rowid=?)",),
    ),
    "SELECT_LAST_WORKED": (("s",), ("session_reports_newest (session_id=?)",)),
    "SELECT_PERHAPS_CLOSED": (
        ("s", OPENED, "s", "c", OPENED),
        (
            "cases_of_conversation (conversation_id=?)",
            "messages_to_session (to_session=?)",
            "messages_notices (to_session=?)",
        ),
    ),
}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.mark.parametrize("name", STATEMENTS)
def test_each_statement_searches_its_index(store: Store, name: str) -> None:
    parameters, indexes = STATEMENTS[name]
    statement = getattr(sql_case_list, name)
    with store.read() as transaction:
        plan = " | ".join(
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", parameters
            )
        )

    assert all(index in plan for index in indexes), plan
    assert "SCAN cases" not in plan and "SCAN messages" not in plan, plan


def test_no_statement_names_a_private_column() -> None:
    private = ("message,", "requests", "seen_entries", "$.answer", "$.arguments")
    for name in STATEMENTS:
        statement = getattr(sql_case_list, name)
        assert not [each for each in private if each in statement], name


def test_no_case_is_no_look_up_and_no_order(store: Store) -> None:
    with store.read() as transaction:
        assert looked_at(transaction, ()) == {}
        assert with_order_not_allowed(transaction, (), "release") == frozenset()
