"""``view_code`` and ``view_sign_out_all`` run locally (slice 380, D2, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store.message_support import NOW
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.steps.dispatch import StepDocumentError, StepEdges, run_step
from amoeba.operations.steps.models import STEP_MODELS
from amoeba.operations.steps.models_view import ViewCodeReply, ViewSignOutAllReply
from amoeba.store.machines import hash_token
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import (
    CODE_LIFETIME,
    CodeFound,
    find_code,
    insert_code,
    insert_sign_in,
)

CONFIG = user_config()


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _code(store: Store, now: datetime = NOW) -> ViewCodeReply:
    reply = run_step("view_code", store, {}, StepEdges(lambda: now, lambda: CONFIG))
    assert isinstance(reply, ViewCodeReply)
    return reply


def _sign_out_all(store: Store, now: datetime = NOW) -> int:
    reply = run_step(
        "view_sign_out_all", store, {}, StepEdges(lambda: now, lambda: CONFIG)
    )
    assert isinstance(reply, ViewSignOutAllReply)
    return reply.signed_out


#: Each table's hash column, so the test's SQL is fixed text.
_HASH_QUERIES = {
    "view_codes": "SELECT code_hash FROM view_codes",
    "view_sign_ins": "SELECT sign_in_hash FROM view_sign_ins",
}


def _rows(store: Store, table: str) -> list[str]:
    with store.read() as transaction:
        return [str(row[0]) for row in transaction.execute(_HASH_QUERIES[table])]


def _owner(store: Store) -> int:
    with store.write() as transaction:
        return transaction.acting("view_codes").owner_id


def test_the_steps_keep_no_result_and_the_code_one_needs_the_config() -> None:
    code, sign_out = STEP_MODELS["view_code"], STEP_MODELS["view_sign_out_all"]

    assert (code.writes, code.keeps_result, code.needs_config) == (True, False, True)
    assert (sign_out.writes, sign_out.keeps_result, sign_out.needs_config) == (
        True,
        False,
        False,
    )


def test_the_codes_hash_is_stored_and_the_code_is_not(store: Store) -> None:
    reply = _code(store)

    assert reply.expires_at == NOW + CODE_LIFETIME
    assert _rows(store, "view_codes") == [hash_token(reply.code)]
    with store.read() as transaction:
        assert isinstance(
            find_code(transaction, hash_token(reply.code), NOW), CodeFound
        )
        stored = transaction.execute("SELECT * FROM view_codes").fetchall()
    assert reply.code not in str(stored)


def test_a_repeat_makes_a_second_code(store: Store) -> None:
    first, second = _code(store), _code(store)

    assert first.code != second.code
    assert len(_rows(store, "view_codes")) == 2


def test_an_expired_row_is_gone_after_the_next_view_code(store: Store) -> None:
    owner = _owner(store)
    with store.write() as transaction:
        insert_code(transaction, "old-code", NOW)
        insert_sign_in(transaction, "old-sign-in", owner, NOW, 1)
    later = NOW + timedelta(hours=2)

    reply = _code(store, later)

    assert _rows(store, "view_codes") == [hash_token(reply.code)]
    assert _rows(store, "view_sign_ins") == []


def test_sign_out_all_returns_the_live_count_and_leaves_both_tables_empty(
    store: Store,
) -> None:
    owner = _owner(store)
    _code(store)
    with store.write() as transaction:
        insert_sign_in(transaction, "live-one", owner, NOW, 1)
        insert_sign_in(transaction, "live-two", owner, NOW, 2)
        insert_sign_in(transaction, "ended", owner, NOW - timedelta(hours=3), 1)

    assert _sign_out_all(store) == 2
    assert _rows(store, "view_codes") == []
    assert _rows(store, "view_sign_ins") == []
    assert _sign_out_all(store) == 0


@pytest.mark.parametrize("name", ["view_code", "view_sign_out_all"])
def test_a_document_with_a_field_is_refused(store: Store, name: str) -> None:
    with pytest.raises(StepDocumentError):
        run_step(name, store, {"extra": 1}, StepEdges(lambda: NOW, lambda: CONFIG))
