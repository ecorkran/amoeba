"""The steps of a mandate: each attempt at a phase of a slice that was claimed for it
(slice 325, D5).

A mandate has one claimed step at most. The caller is in a write transaction, so of two
that would claim the same step the second finds it claimed.
"""

from __future__ import annotations

import secrets
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

from amoeba.store import sql_mandates
from amoeba.store.mandate_values import StepPhase, StepState
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_timestamp,
    text,
    vocabulary,
)

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

#: A run id ends in this many random bytes, so that no two stores give the same one.
_RANDOM_BYTES: Final = 3


@dataclass(frozen=True)
class MandateStep:
    """A stored step: every column but the owner."""

    step_id: int
    mandate_id: int
    slice: int
    phase: StepPhase
    #: Which try at this phase it is, from 1.
    attempt: int
    run_id: str
    state: StepState
    #: How often its command was given.
    given: int
    claimed_at: datetime
    #: ``None`` exactly while it is claimed.
    ended_at: datetime | None
    #: Which step of the mandate it is, from 1, every attempt counted.
    number: int


def claim_step(  # noqa: PLR0913 - the step, the run it goes on with, and the time
    transaction: Transaction,
    mandate_id: int,
    slice_number: int,
    phase: StepPhase,
    now: datetime,
    *,
    run_id: str | None = None,
) -> MandateStep | None:
    """The next attempt at this phase, claimed for the mandate. It works in the run
    ``run_id`` when one is given, and else in a new one. ``None``, with nothing
    written, when the mandate has a claimed step already."""
    if claimed_step(transaction, mandate_id) is not None:
        return None
    before = last_attempt(transaction, mandate_id, slice_number, phase)
    attempt = 1 if before is None else before.attempt + 1
    if run_id is None:
        run_id = _new_run_id(mandate_id, slice_number, phase, attempt)
    cursor = transaction.execute(
        sql_mandates.INSERT_STEP,
        (
            mandate_id,
            slice_number,
            phase.value,
            attempt,
            run_id,
            encode_timestamp(now),
            transaction.owner_for("mandate_steps"),
        ),
    )
    row = transaction.execute(sql_mandates.SELECT_STEP, (cursor.lastrowid,)).fetchone()
    if row is None:
        raise AssertionError("the step that was just claimed is not there")
    return _step(row)


def claimed_step(transaction: Transaction, mandate_id: int) -> MandateStep | None:
    """The step the mandate is on; ``None`` between two."""
    return _one(transaction, sql_mandates.SELECT_CLAIMED_STEP, (mandate_id,))


def last_step(transaction: Transaction, mandate_id: int) -> MandateStep | None:
    """The step claimed last, whatever became of it."""
    return _one(transaction, sql_mandates.SELECT_LAST_STEP, (mandate_id,))


def steps_of(transaction: Transaction, mandate_id: int) -> tuple[MandateStep, ...]:
    """Every step claimed for the mandate, oldest first."""
    rows = transaction.execute(sql_mandates.SELECT_STEPS, (mandate_id,)).fetchall()
    return tuple(_step(row) for row in rows)


def last_attempt(
    transaction: Transaction, mandate_id: int, slice_number: int, phase: StepPhase
) -> MandateStep | None:
    """The mandate's last attempt at this phase of the slice."""
    parameters = (mandate_id, slice_number, phase.value)
    return _one(transaction, sql_mandates.SELECT_LAST_ATTEMPT, parameters)


def give_again(transaction: Transaction, step_id: int) -> None:
    """Count that the claimed step's command was given once more."""
    transaction.execute(sql_mandates.GIVE_STEP_AGAIN, (step_id,))


def end_claimed_step(
    transaction: Transaction, mandate_id: int, state: StepState, now: datetime
) -> None:
    """End the mandate's claimed step, when it has one, as ``state``."""
    parameters = (state.value, encode_timestamp(now), mandate_id)
    transaction.execute(sql_mandates.END_CLAIMED_STEP, parameters)


def _new_run_id(
    mandate_id: int, slice_number: int, phase: StepPhase, attempt: int
) -> str:
    end = secrets.token_hex(_RANDOM_BYTES)
    return f"amoeba-m{mandate_id}-{slice_number}-{phase.value}-{attempt}-{end}"


def _one(
    transaction: Transaction, statement: str, parameters: tuple[object, ...]
) -> MandateStep | None:
    row = transaction.execute(statement, parameters).fetchone()
    return None if row is None else _step(row)


def _step(row: Sequence[object]) -> MandateStep:
    return MandateStep(
        step_id=integer(row[0], "mandate_steps.step_id"),
        mandate_id=integer(row[1], "mandate_steps.mandate_id"),
        slice=integer(row[2], "mandate_steps.slice"),
        phase=vocabulary(row[3], StepPhase, "mandate_steps.phase"),
        attempt=integer(row[4], "mandate_steps.attempt"),
        run_id=text(row[5], "mandate_steps.run_id"),
        state=vocabulary(row[6], StepState, "mandate_steps.state"),
        given=integer(row[7], "mandate_steps.given"),
        claimed_at=decode_timestamp(row[8], "mandate_steps.claimed_at"),
        ended_at=optional_timestamp(row[9], "mandate_steps.ended_at"),
        number=integer(row[10], "mandate_steps.number"),
    )
