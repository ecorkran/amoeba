"""What reads the cases of a session leaves out the ones about its mandate (slice 325,
D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.case_ends import CaseName, close_answered, close_cases
from amoeba.store.case_values import CaseClosedReason, CaseState
from amoeba.store.said import NewSaid, SaidRecord, answer_before, get_said, record_said
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door
from store.case_support import CLOSE_AT, CONVERSATION, OPENED_AT, case_at, for_pm_case
from store.mandate_support import given, held
from store.message_support import seed_members

SOON = OPENED_AT + timedelta(minutes=5)
ANSWER = 41


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, "consumer")
        yield opened


def _he_types(transaction: Transaction) -> SaidRecord:
    new = NewSaid(
        session_id=CONVERSATION,
        entry_uuid="entry-new",
        project_id=None,
        directory="/work/consumer",
        text="What is the status?",
        text_cut=False,
        question=None,
        question_cut=False,
    )
    number = record_said(transaction, new, now=SOON, expires_at=CLOSE_AT)
    record = get_said(transaction, number, SOON)
    assert record is not None
    return record


def _answered(transaction: Transaction, case_id: int) -> None:
    assert close_answered(
        transaction, case_id, "Yes.", said=ANSWER, door=Door.PAGE, took=False, now=SOON
    )


@pytest.mark.parametrize("door", [None, Door.PAGE])
def test_his_next_words_close_the_ordinary_case_and_not_the_hold(
    store: Store, door: Door | None
) -> None:
    with store.write() as transaction:
        ordinary = for_pm_case(transaction)
        hold = CaseName(held(transaction, given(transaction)), CONVERSATION)
        record = _he_types(transaction)
        close_cases(transaction, record, CONVERSATION, SOON, door=door)

    closed = case_at(store, ordinary, SOON).status
    assert (closed.state, closed.closed_reason) == (
        CaseState.CLOSED,
        CaseClosedReason.HE_WROTE,
    )
    assert case_at(store, hold, SOON).status.state is CaseState.FOR_PM


def test_the_answer_before_a_hold_is_the_reply_to_the_next_case(store: Store) -> None:
    with store.write() as transaction:
        first = for_pm_case(transaction)
        _answered(transaction, first.case_id)
        held(transaction, given(transaction))
        after = for_pm_case(transaction)

        assert answer_before(transaction, CONVERSATION, after.case_id) == ANSWER


def test_an_answer_to_a_hold_is_no_reply_to_the_next_case(store: Store) -> None:
    with store.write() as transaction:
        for_pm_case(transaction)
        hold = held(transaction, given(transaction))
        _answered(transaction, hold)
        after = for_pm_case(transaction)

        assert answer_before(transaction, CONVERSATION, after.case_id) is None
