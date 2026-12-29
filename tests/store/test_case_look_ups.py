"""The look-ups of a case, stored and read back (slice 322, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.look_ups.models import LookUp, LookUpName
from amoeba.store.case_ends import Judgement, leave_case, settle_case
from amoeba.store.case_look_ups import look_ups_of
from amoeba.store.case_values import CaseReason
from amoeba.store.errors import StoreRowError
from amoeba.store.store import Store
from store.case_support import CLOSE_AT, OPENED_AT, judging_case, look_up

SOON = OPENED_AT + timedelta(seconds=20)
PRIVATE = "the user's private words"
LOOK_UPS = (
    look_up(1),
    LookUp(
        number=2,
        name=LookUpName.READ_FILE,
        arguments={"path": "a\x1b[31m<b>.md", "from_line": 3, "repo": None},
        known=False,
        fact="",
        answer="not looked up: \x00 “odd”",
        cut=True,
        seconds=None,
    ),
)
JUDGEMENT = Judgement("Take the second.", look_ups=LOOK_UPS, cost_usd=0.1, seconds=9.5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def test_a_settled_case_keeps_them(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
        assert look_ups_of(transaction, name.case_id) == ()
        assert settle_case(transaction, name, JUDGEMENT, SOON)

    with store.read() as transaction:
        assert look_ups_of(transaction, name.case_id) == LOOK_UPS


@pytest.mark.parametrize(
    "reason",
    [CaseReason.LEFT_TO_PM, CaseReason.MODEL_FAILED, CaseReason.DECISIONS_STOPPED],
)
def test_a_case_that_is_the_users_keeps_them(store: Store, reason: CaseReason) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
        assert leave_case(
            transaction,
            name,
            JUDGEMENT,
            reason,
            detail=None,
            now=SOON,
            closes_at=CLOSE_AT,
        )

    with store.read() as transaction:
        assert look_ups_of(transaction, name.case_id) == LOOK_UPS


def test_a_case_that_is_not_there_has_none(store: Store) -> None:
    with store.read() as transaction:
        assert look_ups_of(transaction, 99) == ()


@pytest.mark.parametrize(
    "stored",
    [
        f"{PRIVATE}",
        f'"{PRIVATE}"',
        f'[{{"number": 1, "answer": "{PRIVATE}"}}]',
        f'[{{"{PRIVATE}": 1}}]',
    ],
)
def test_a_damaged_list_is_an_error_without_its_text(store: Store, stored: str) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
        transaction.execute("UPDATE cases SET look_ups = ?", (stored,))

    with store.read() as transaction, pytest.raises(StoreRowError) as raised:
        look_ups_of(transaction, name.case_id)

    assert "cases.look_ups" in str(raised.value)
    assert PRIVATE not in str(raised.value)
    # Nor in what a traceback shows of the cause.
    assert raised.value.__suppress_context__
