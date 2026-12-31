"""Mandates for the tests: rows by plain SQL, as they are stored."""

from __future__ import annotations

import sqlite3
from typing import Final

from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepState,
)
from amoeba.store.store import Transaction
from store.case_support import CLOSES, OPENED

#: What each state adds to a row that is standing.
FIELDS_OF_STATE: Final[dict[MandateState, dict[str, object]]] = {
    MandateState.STANDING: {},
    MandateState.HELD: {"hold_reason": HoldReason.STOP.value},
    MandateState.ENDED: {"end_reason": MandateEnd.FINISHED.value},
}


def mandate_row(state: MandateState, **changed: object) -> dict[str, object]:
    """The columns of a mandate in ``state``, but for its number and owner. A test that
    inserts two gives each its own initiative, conversation and record."""
    return {
        "member_id": "consumer",
        "initiative": 100,
        "directory": "/work/consumer",
        "machine": "local",
        "conversation_id": "conversation-1",
        "work_order": "slices",
        "through_phase": "build",
        "stops": "[]",
        "conditions": "[]",
        "said_ids": "[1]",
        "first_said": 1,
        "words": "carry on with 100, each slice end to end",
        "given_via": "mcp",
        "given_at": OPENED,
        "state": state.value,
        "state_changed_at": OPENED,
        "closes_at": CLOSES,
        **FIELDS_OF_STATE[state],
        **changed,
    }


def step_row(mandate_id: int, state: StepState, **changed: object) -> dict[str, object]:
    """The columns of a step of the mandate, but for its number and owner."""
    return {
        "mandate_id": mandate_id,
        "slice": 100,
        "phase": "design",
        "attempt": 1,
        "run_id": "amoeba-m1-100-design-1-9f2c41",
        "state": state.value,
        "claimed_at": OPENED,
        "ended_at": None if state is StepState.CLAIMED else OPENED,
        **changed,
    }


def insert_row(
    connection: sqlite3.Connection | Transaction,
    table: str,
    row: dict[str, object],
    owner: str = "(SELECT owner_id FROM owners)",
) -> int:
    """Insert ``row`` with the store's owner; returns its number."""
    # The table and column names are the tests' own, never user text.
    names = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    cursor = connection.execute(
        f"INSERT INTO {table} ({names}, owner_id) VALUES ({marks}, {owner})",  # noqa: S608
        tuple(row.values()),
    )
    assert cursor.lastrowid is not None
    return cursor.lastrowid
