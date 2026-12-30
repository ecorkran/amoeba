"""The orders of a case, stored and read back, and the uses of a record (slice 323)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Final

import pytest
from store_open import open_local_store

from amoeba.operations.guarded_actions import GrantKind
from amoeba.store import sql_cases
from amoeba.store.case_ends import (
    CaseName,
    Judgement,
    decline_case,
    leave_case,
    settle_case,
)
from amoeba.store.case_orders import CaseOrder, OrderGrant, orders_of, uses_in
from amoeba.store.case_values import BasisKind, CaseReason
from amoeba.store.errors import StoreRowError
from amoeba.store.store import Store
from store.case_support import (
    CLOSE_AT,
    CONVERSATION,
    KEEP_UNTIL,
    OPENED_AT,
    case_at,
    case_order,
    judging_case,
)

SOON = OPENED_AT + timedelta(seconds=20)
PRIVATE = "the user's private words"
ORDERS: Final = (
    case_order("release", said=3),
    CaseOrder(
        action="spend",
        on="a\x1b[31m<b> “odd”",
        amount_usd=4.5,
        limit_usd=5.0,
        grant=OrderGrant("standing", 7, None, None, "up to $5"),
        missing=None,
    ),
    CaseOrder(
        action="push",
        on="main",
        amount_usd=None,
        limit_usd=None,
        grant=OrderGrant("rule", None, "CLAUDE.md", "f00", "Push after each merge."),
        missing=None,
    ),
    CaseOrder(
        action="destroy",
        on="the backups",
        amount_usd=None,
        limit_usd=None,
        grant=None,
        missing="only your answer to this very question allows it",
    ),
)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _settled(
    store: Store, *orders: CaseOrder, conversation: str = CONVERSATION
) -> CaseName:
    with store.write() as transaction:
        name = judging_case(transaction, conversation)
        judgement = Judgement("Do it.", orders=orders)
        assert settle_case(transaction, name, judgement, SOON)
    return name


def _uses(store: Store, conversation: str = CONVERSATION) -> dict[tuple[int, str], int]:
    with store.read() as transaction:
        return uses_in(transaction, conversation)


def test_a_settled_case_keeps_them(store: Store) -> None:
    name = _settled(store, *ORDERS)

    with store.read() as transaction:
        assert orders_of(transaction, name.case_id) == ORDERS


def test_a_case_that_is_the_users_keeps_them(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
        assert orders_of(transaction, name.case_id) == ()
        assert leave_case(
            transaction,
            name,
            Judgement("Do it.", orders=ORDERS),
            CaseReason.NO_GRANT,
            detail="destroy: only you",
            now=SOON,
            closes_at=CLOSE_AT,
        )

    with store.read() as transaction:
        assert orders_of(transaction, name.case_id) == ORDERS
    assert _uses(store) == {}


def test_a_case_that_is_not_there_has_none(store: Store) -> None:
    with store.read() as transaction:
        assert orders_of(transaction, 99) == ()


def test_the_model_of_the_check_is_on_the_case(store: Store) -> None:
    name = _settled(store)

    assert case_at(store, name, SOON).check_model == "opus"


def test_a_record_is_used_for_each_action_it_carried(store: Store) -> None:
    first = _settled(store, case_order("merge", said=3), case_order("push", said=3))
    second = _settled(store, case_order("release", said=3), *ORDERS[1:3])

    assert _uses(store) == {
        (3, "merge"): first.case_id,
        (3, "push"): first.case_id,
        (3, "release"): second.case_id,
    }


def test_the_earliest_case_that_carried_it_is_named(store: Store) -> None:
    first = _settled(store, case_order("release", said=3))
    _settled(store, case_order("release", said=3))

    assert _uses(store) == {(3, "release"): first.case_id}


def test_another_session_has_its_own_uses(store: Store) -> None:
    _settled(store, case_order("release", said=3), conversation="conversation-2")

    assert _uses(store) == {}


def test_a_declined_case_gives_its_uses_back(store: Store) -> None:
    name = _settled(store, case_order("release", said=3))

    with store.write() as transaction:
        assert decline_case(transaction, name, "No.", now=SOON, closes_at=CLOSE_AT)

    assert _uses(store) == {}


@pytest.mark.parametrize(
    ("keep_until", "expires"),
    [
        (None, KEEP_UNTIL),
        (KEEP_UNTIL - timedelta(days=1), KEEP_UNTIL),
        (KEEP_UNTIL + timedelta(days=1), KEEP_UNTIL + timedelta(days=1)),
        (
            KEEP_UNTIL + timedelta(microseconds=1),
            KEEP_UNTIL + timedelta(microseconds=1),
        ),
    ],
)
def test_the_later_expiry_is_kept(
    store: Store, keep_until: datetime | None, expires: datetime
) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
        judgement = Judgement("Do it.")
        assert settle_case(transaction, name, judgement, SOON, keep_until=keep_until)

    assert case_at(store, name, SOON).expires_at == expires


def test_no_list_of_cases_reads_them() -> None:
    assert "orders" not in sql_cases.CASE_COLUMNS


def test_a_grants_kinds_are_spelled_as_a_basis() -> None:
    assert {kind.value for kind in GrantKind} <= {kind.value for kind in BasisKind}


@pytest.mark.parametrize(
    "stored",
    [
        f"{PRIVATE}",
        f'"{PRIVATE}"',
        f'[{{"action": "push", "on": "{PRIVATE}"}}]',
        f'[{{"{PRIVATE}": 1}}]',
    ],
)
def test_a_damaged_list_is_an_error_without_its_text(store: Store, stored: str) -> None:
    name = _settled(store)
    with store.write() as transaction:
        transaction.execute("UPDATE cases SET orders = ?", (stored,))

    with store.read() as transaction:
        for read in (
            lambda: orders_of(transaction, name.case_id),
            lambda: uses_in(transaction, CONVERSATION),
        ):
            with pytest.raises(StoreRowError) as raised:
                read()
            assert "cases.orders" in str(raised.value)
            assert PRIVATE not in str(raised.value)
            # Nor in what a traceback shows of the cause.
            assert raised.value.__suppress_context__
