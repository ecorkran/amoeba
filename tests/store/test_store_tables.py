"""``STORE_TABLES`` and what is built from it (slice 264, D2, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from hub.call_support import machine_with_token
from store_open import open_local_store

from amoeba.store.adoption import (
    EMPTIED_TABLES,
    RECORD_TABLES,
    STORE_TABLES,
    TableKind,
    empty_records,
    holds_other_machines,
    non_empty,
    read_adoption,
    record_counts,
)
from amoeba.store.machines import hash_token
from amoeba.store.store import Store
from store.seed_all import NOW, SHA256, seed_every_table

KEPT_TABLES = ("machines", "machine_runs", "owners", "schema_meta")


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _rows(store: Store, table: str) -> int:
    with store.read() as transaction:
        # The table name is a test constant, never user text.
        return int(transaction.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


def test_the_list_names_exactly_the_tables_of_a_new_store(store: Store) -> None:
    with store.read() as transaction:
        in_store = {
            row[0]
            for row in transaction.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%'"
            )
        }

    names = [name for name, _kind in STORE_TABLES]
    assert len(names) == len(set(names))
    assert set(names) == in_store
    assert len(names) == 30


def test_there_are_seventeen_record_tables_and_seven_more_emptied(store: Store) -> None:
    assert len(RECORD_TABLES) == 17
    assert set(EMPTIED_TABLES) - set(RECORD_TABLES) == {
        "sessions",
        "session_reports",
        "machine_rules",
        "call_results",
        "adoption",
        "view_codes",
        "view_sign_ins",
    }
    kinds = {kind for _name, kind in STORE_TABLES}
    assert kinds == set(TableKind)


def test_record_counts_on_a_seeded_store(store: Store) -> None:
    seed_every_table(store)

    with store.read() as transaction:
        counts = record_counts(transaction)

    assert list(counts) == list(RECORD_TABLES)
    assert all(counts[name] >= 1 for name in RECORD_TABLES), counts
    assert counts["members"] == 2
    assert non_empty(counts) == counts


def test_a_new_store_has_no_records(store: Store) -> None:
    with store.read() as transaction:
        counts = record_counts(transaction)

    assert non_empty(counts) == {}


def test_a_session_row_is_not_counted_so_it_never_makes_a_store_non_empty(
    store: Store,
) -> None:
    seed_every_table(store)

    with store.read() as transaction:
        counts = record_counts(transaction)

    assert _rows(store, "sessions") == 1
    assert "sessions" not in counts
    assert non_empty({name: 0 for name in RECORD_TABLES}) == {}


def test_emptying_a_fully_seeded_store_commits_and_keeps_the_hubs_own(
    store: Store,
) -> None:
    seed_every_table(store)
    with store.write() as transaction:
        machine_with_token(transaction, "beta", hash_token("t" * 64), NOW)
    kept_before = {table: _rows(store, table) for table in KEPT_TABLES}
    with store.read() as transaction:
        expected = record_counts(transaction)

    with store.write() as transaction:
        deleted = empty_records(transaction)

    assert deleted == expected
    for table in EMPTIED_TABLES:
        assert _rows(store, table) == 0, table
    assert {table: _rows(store, table) for table in KEPT_TABLES} == kept_before
    assert kept_before["machines"] == 2
    with store.read() as transaction:
        assert transaction.execute("PRAGMA foreign_key_check").fetchall() == []
        assert read_adoption(transaction) is None


def test_the_adoption_row_reads_back(store: Store) -> None:
    seed_every_table(store)

    with store.read() as transaction:
        row = read_adoption(transaction)

    assert row is not None
    assert row.loaded_sha256 == SHA256
    assert row.counts == {}


def test_a_store_with_only_the_local_machine_holds_no_other(store: Store) -> None:
    with store.read() as transaction:
        assert not holds_other_machines(transaction)
    with store.write() as transaction:
        machine_with_token(transaction, "beta", hash_token("t" * 64), NOW)
    with store.read() as transaction:
        assert holds_other_machines(transaction)
