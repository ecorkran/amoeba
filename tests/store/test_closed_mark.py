"""The closed mark: a set-aside store takes no more writes (slice 260, D4)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.errors import LocalStoreClosedError
from amoeba.store.machines import write_closed_mark
from amoeba.store.set_aside import clear_loading_mark, holds_closed_mark, set_aside
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ClosedMarkReason

HUB = "hub.example:8443"
NOW = datetime(2026, 11, 21, 9, 0, tzinfo=UTC)


def _add_program(transaction: Transaction, name: str) -> None:
    transaction.execute(
        "INSERT INTO programs (program_id, registered_at, updated_at, owner_id) "
        "VALUES (?, 't', 't', ?)",
        (name, transaction.acting("programs").owner_id),
    )


def _program_count(store: Store) -> int:
    with store.read() as transaction:
        return int(transaction.execute("SELECT COUNT(*) FROM programs").fetchone()[0])


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "amoeba.sqlite3"


def test_a_write_after_the_mark_names_the_hub_and_writes_nothing(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        with pytest.raises(LocalStoreClosedError, match=HUB), store.write() as tx:
            _add_program(tx, "a")

        assert _program_count(store) == 0


def test_the_message_names_both_ways_out(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        with pytest.raises(LocalStoreClosedError) as raised, store.write():
            pass

    assert "amoeba leave" in str(raised.value)
    assert "amoeba join" in str(raised.value)


def test_a_call_scope_is_refused_too(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        with pytest.raises(LocalStoreClosedError), store.call_scope():
            pass


def test_reads_still_work(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            _add_program(transaction, "a")
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        assert _program_count(store) == 1


def test_a_second_connection_opened_earlier_fails_its_next_write(path: Path) -> None:
    with open_local_store(path) as early, open_local_store(path) as late:
        with early.write() as transaction:
            _add_program(transaction, "before")

        with late.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        with pytest.raises(LocalStoreClosedError, match=HUB), early.write() as tx:
            _add_program(tx, "after")

        assert _program_count(early) == 1


def test_with_no_mark_writes_are_unchanged(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            _add_program(transaction, "a")

        assert _program_count(store) == 1


def test_writing_the_mark_again_replaces_it(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)
        with pytest.raises(LocalStoreClosedError), store.write():
            pass
        with store.read() as transaction:
            marks = transaction.execute(
                "SELECT hub_address FROM closed_mark"
            ).fetchall()

    assert [row[0] for row in marks] == [HUB]


def _refusal_text(store: Store) -> str:
    with pytest.raises(LocalStoreClosedError) as raised, store.write():
        pass
    return str(raised.value)


def test_the_handed_over_text_names_the_hub_and_both_commands(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

        text = _refusal_text(store)

    assert HUB in text
    assert "handed over" in text
    assert "`amoeba leave`" in text
    assert "`amoeba join <line> --set-aside-local`" in text


def test_the_loading_text_says_an_adoption_is_loading_and_to_run_again(
    path: Path,
) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.LOADING)

        text = _refusal_text(store)

    assert "adoption is loading" in text
    assert "Run the command again" in text
    assert "amoeba leave" not in text


def test_a_mark_with_no_reason_reads_as_handed_over(path: Path) -> None:
    # A row written before migration 015 has a null reason (264 D6).
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.LOADING)
            transaction.execute("UPDATE closed_mark SET reason = NULL")

        text = _refusal_text(store)

    assert "handed over" in text
    assert "`amoeba leave`" in text


def test_a_store_set_aside_reads_as_handed_over(path: Path) -> None:
    with open_local_store(path):
        pass

    aside = set_aside(path, HUB, NOW)

    with closing(sqlite3.connect(aside)) as connection:
        row = connection.execute(
            "SELECT hub_address, reason FROM closed_mark"
        ).fetchone()
    assert tuple(row) == (HUB, ClosedMarkReason.HANDED_OVER.value)


def test_clear_loading_mark_leaves_a_handed_over_mark(path: Path) -> None:
    with open_local_store(path) as store:
        with store.write() as transaction:
            write_closed_mark(transaction, HUB, NOW, ClosedMarkReason.HANDED_OVER)

    clear_loading_mark(path)
    assert holds_closed_mark(path)

    with closing(sqlite3.connect(path)) as connection:
        connection.execute("UPDATE closed_mark SET reason = 'loading'")
        connection.commit()
    clear_loading_mark(path)
    assert not holds_closed_mark(path)
