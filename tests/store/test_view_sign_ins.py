"""The store of view codes and sign-ins (slice 380, D1, D2, D3, D8)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.machines import hash_token
from amoeba.store.store import Store, Transaction
from amoeba.store.view_sign_ins import (
    CODE_LIFETIME,
    CodeFound,
    CodeMiss,
    delete_expired_view,
    find_code,
    find_sign_in,
    insert_code,
    insert_sign_in,
    new_secret,
    sign_out_all,
    spend_code,
)

NOW = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
HOURS = 72
CODE = "a-code-the-person-holds"
COOKIE = "a-cookie-value-the-browser-holds"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _make_code(store: Store, code: str = CODE, now: datetime = NOW) -> int:
    with store.write() as transaction:
        insert_code(transaction, hash_token(code), now)
        found = find_code(transaction, hash_token(code), now)
    assert isinstance(found, CodeFound)
    return found.owner_id


def test_a_code_is_spent_once(store: Store) -> None:
    owner = _make_code(store)

    with store.write() as transaction:
        first = spend_code(transaction, hash_token(CODE), NOW)
        second = spend_code(transaction, hash_token(CODE), NOW)

    assert first == owner
    assert second is None


def test_a_code_ends_after_its_lifetime(store: Store) -> None:
    _make_code(store)

    with store.read() as transaction:
        alive = find_code(transaction, hash_token(CODE), NOW + CODE_LIFETIME / 2)
        ended = find_code(transaction, hash_token(CODE), NOW + CODE_LIFETIME)

    assert isinstance(alive, CodeFound)
    assert ended is CodeMiss.EXPIRED


def test_an_expired_code_is_refused_and_deleted_by_the_spend(store: Store) -> None:
    _make_code(store)

    with store.write() as transaction:
        spent = spend_code(transaction, hash_token(CODE), NOW + CODE_LIFETIME)
        after = find_code(transaction, hash_token(CODE), NOW)

    assert spent is None
    assert after is CodeMiss.NO_SUCH_CODE


def test_a_wrong_code_is_no_such_code(store: Store) -> None:
    with store.read() as transaction:
        assert find_code(transaction, hash_token("nope"), NOW) is CodeMiss.NO_SUCH_CODE


def test_a_sign_in_past_its_end_is_refused_though_not_swept(store: Store) -> None:
    owner = _make_code(store)
    with store.write() as transaction:
        insert_sign_in(transaction, hash_token(COOKIE), owner, NOW, HOURS)
    end = NOW + timedelta(hours=HOURS)

    with store.read() as transaction:
        assert find_sign_in(transaction, hash_token(COOKIE), end - timedelta(seconds=1))
        assert find_sign_in(transaction, hash_token(COOKIE), end) is None
        assert find_sign_in(transaction, hash_token("other"), NOW) is None


def test_using_a_sign_in_writes_nothing(store: Store, tmp_path: Path) -> None:
    owner = _make_code(store)
    with store.write() as transaction:
        insert_sign_in(transaction, hash_token(COOKIE), owner, NOW, HOURS)
    before = (tmp_path / "amoeba.sqlite3").read_bytes()

    with store.read() as transaction:
        assert find_sign_in(transaction, hash_token(COOKIE), NOW) == owner

    assert (tmp_path / "amoeba.sqlite3").read_bytes() == before


def test_the_sweep_keeps_a_row_that_ends_a_second_later(store: Store) -> None:
    owner = _make_code(store)
    with store.write() as transaction:
        insert_sign_in(transaction, hash_token(COOKIE), owner, NOW, HOURS)
    code_end = NOW + CODE_LIFETIME
    sign_in_end = NOW + timedelta(hours=HOURS)

    with store.write() as transaction:
        delete_expired_view(transaction, code_end - timedelta(seconds=1))
        kept_code = find_code(transaction, hash_token(CODE), NOW)
        delete_expired_view(transaction, code_end)
        gone_code = find_code(transaction, hash_token(CODE), NOW)
        delete_expired_view(transaction, sign_in_end - timedelta(seconds=1))
        kept_sign_in = _count(transaction, "view_sign_ins")
        delete_expired_view(transaction, sign_in_end)
        gone_sign_in = _count(transaction, "view_sign_ins")

    assert isinstance(kept_code, CodeFound)
    assert gone_code is CodeMiss.NO_SUCH_CODE
    assert (kept_sign_in, gone_sign_in) == (1, 0)


def _count(transaction: Transaction, table: str) -> int:
    rows = transaction.execute(f"SELECT COUNT(*) FROM {table}")  # noqa: S608 - a table name from this test
    return int(rows.fetchone()[0])


def test_sign_out_all_counts_only_live_sign_ins_and_empties_both(store: Store) -> None:
    owner = _make_code(store)
    with store.write() as transaction:
        insert_sign_in(transaction, hash_token("live"), owner, NOW, HOURS)
        insert_sign_in(
            transaction, hash_token("old"), owner, NOW - timedelta(days=9), 1
        )

    with store.write() as transaction:
        ended = sign_out_all(transaction, NOW)
        codes = _count(transaction, "view_codes")
        sign_ins = _count(transaction, "view_sign_ins")

    assert ended == 1
    assert (codes, sign_ins) == (0, 0)


def test_the_store_holds_hashes_only(store: Store, tmp_path: Path) -> None:
    code, cookie = new_secret(), new_secret()
    owner = _make_code(store, code)
    with store.write() as transaction:
        insert_sign_in(transaction, hash_token(cookie), owner, NOW, HOURS)

    with closing(sqlite3.connect(tmp_path / "amoeba.sqlite3")) as connection:
        stored = [
            str(value)
            for table in ("view_codes", "view_sign_ins")
            for row in connection.execute(f"SELECT * FROM {table}")  # noqa: S608 - a table name from this test
            for value in row
        ]
    assert code not in stored
    assert cookie not in stored
    assert hash_token(code) in stored
    assert hash_token(cookie) in stored
    assert len(new_secret()) >= 43
