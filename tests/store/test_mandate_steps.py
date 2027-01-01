"""The steps of a mandate: each is claimed once (slice 325, D5)."""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import (
    MandateStep,
    claim_step,
    claimed_step,
    end_claimed_step,
    give_again,
    last_attempt,
    last_step,
)
from amoeba.store.mandate_values import StepPhase, StepState
from amoeba.store.store import Store, Transaction
from store.case_support import OPENED_AT
from store.mandate_support import another, given
from store.message_support import seed_members

SOON = OPENED_AT + timedelta(minutes=5)
DESIGN, TASKS = StepPhase.DESIGN, StepPhase.TASKS


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, "consumer")
        yield opened


def _claim(
    transaction: Transaction, mandate: Mandate, phase: StepPhase = DESIGN
) -> MandateStep:
    step = claim_step(transaction, mandate.mandate_id, 100, phase, OPENED_AT)
    assert step is not None
    return step


def test_a_claimed_step_reads_back_whole(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        assert claimed_step(transaction, mandate.mandate_id) is None
        assert last_step(transaction, mandate.mandate_id) is None

        step = _claim(transaction, mandate)

        assert claimed_step(transaction, mandate.mandate_id) == step
        assert last_step(transaction, mandate.mandate_id) == step

    assert (step.slice, step.phase, step.attempt) == (100, DESIGN, 1)
    assert (step.state, step.given, step.number) == (StepState.CLAIMED, 1, 1)
    assert (step.claimed_at, step.ended_at) == (OPENED_AT, None)
    assert re.fullmatch(
        rf"amoeba-m{mandate.mandate_id}-100-design-1-[0-9a-f]{{6}}", step.run_id
    )


def test_two_claims_give_one_step(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        step = _claim(transaction, mandate)

    with store.write() as transaction:
        again = claim_step(transaction, mandate.mandate_id, 100, DESIGN, SOON)

        assert again is None
        assert last_step(transaction, mandate.mandate_id) == step


def test_two_mandates_each_have_their_own_step(store: Store) -> None:
    second = another(initiative=200, conversation_id="conversation-2", said_ids=(20,))
    with store.write() as transaction:
        one = _claim(transaction, given(transaction))
        two = _claim(transaction, given(transaction, second))

        end_claimed_step(transaction, one.mandate_id, StepState.DONE, SOON)

        assert claimed_step(transaction, one.mandate_id) is None
        assert claimed_step(transaction, two.mandate_id) == two
    assert (one.number, two.number) == (1, 1)


def test_a_new_attempt_takes_a_new_run_or_goes_on_with_one(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        number = mandate.mandate_id
        first = _claim(transaction, mandate)
        end_claimed_step(transaction, number, StepState.FAILED, SOON)
        second = _claim(transaction, mandate)
        end_claimed_step(transaction, number, StepState.FAILED, SOON)
        third = claim_step(transaction, number, 100, DESIGN, SOON, run_id=second.run_id)
        end_claimed_step(transaction, number, StepState.DONE, SOON)
        tasks = _claim(transaction, mandate, TASKS)

        assert third is not None
        assert (second.attempt, third.attempt, tasks.attempt) == (2, 3, 1)
        assert first.run_id != second.run_id == third.run_id
        assert tasks.number == 4
        found = last_attempt(transaction, number, 100, DESIGN)
        assert found is not None
        assert (found.attempt, found.state, found.ended_at) == (3, StepState.DONE, SOON)
        assert last_attempt(transaction, number, 101, DESIGN) is None


def test_a_step_is_given_again(store: Store) -> None:
    with store.write() as transaction:
        step = _claim(transaction, given(transaction))
        give_again(transaction, step.step_id)
        found = claimed_step(transaction, step.mandate_id)

        assert found is not None
        assert (found.given, found.run_id) == (2, step.run_id)

        end_claimed_step(transaction, step.mandate_id, StepState.FAILED, SOON)
        give_again(transaction, step.step_id)
        ended = last_step(transaction, step.mandate_id)

    assert ended is not None
    assert ended.given == 2
