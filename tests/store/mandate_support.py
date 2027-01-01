"""Mandates for the tests: rows by plain SQL, as they are stored, and mandates given
and held through the store."""

from __future__ import annotations

import sqlite3
from dataclasses import replace
from datetime import datetime
from typing import Final

from amoeba.store.mandate_ends import Hold, give_mandate, hold
from amoeba.store.mandate_rows import Mandate, MandateStop, MandateTerms, WordsRead
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
    WorkOrder,
)
from amoeba.store.mandates import get_mandate
from amoeba.store.store import Transaction
from amoeba.store.vocabulary import Door
from store.case_support import (
    CLOSE_AT,
    CLOSES,
    CONVERSATION,
    KEEP_UNTIL,
    OPENED,
    OPENED_AT,
)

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


#: A mandate as an agent gave it, for the member that ``case_support`` names.
TERMS: Final = MandateTerms(
    member_id="consumer",
    initiative=100,
    directory="/work/consumer",
    machine="laptop",
    conversation_id=CONVERSATION,
    order=WorkOrder.SLICES,
    through=StepPhase.BUILD,
    last_slice=None,
    stops=(MandateStop(102, StepPhase.DESIGN),),
    conditions=("not if a design gets over 600 lines",),
    said_ids=(12, 9),
    words="carry on with 100, each slice end to end, stop before 102",
    given_via=Door.MCP,
)
READ: Final = WordsRead(entry="entry-1", page_said=None)
STOPPED: Final = Hold(
    HoldReason.STOP,
    "Stopped before 102, as you asked. Go on with its design?",
    "Go on with the design of 102",
    detail="102:design",
)


def another(terms: MandateTerms = TERMS, **changed: object) -> MandateTerms:
    """``terms`` with some changed, for a second mandate."""
    return replace(terms, **changed)  # type: ignore[arg-type]


def given(
    transaction: Transaction,
    terms: MandateTerms = TERMS,
    *,
    now: datetime = OPENED_AT,
    closes_at: datetime = CLOSE_AT,
) -> Mandate:
    """A new mandate that stands."""
    number = give_mandate(
        transaction,
        terms,
        READ,
        first_said=min(terms.said_ids),
        steps_left=9,
        now=now,
        closes_at=closes_at,
    )
    return read_back(transaction, number)


def held(
    transaction: Transaction,
    mandate: Mandate,
    why: Hold = STOPPED,
    *,
    now: datetime = OPENED_AT,
    closes_at: datetime = CLOSE_AT,
) -> int:
    """Hold the mandate; the number of its case."""
    return hold(
        transaction,
        mandate,
        why,
        now=now,
        closes_at=closes_at,
        expires_at=KEEP_UNTIL,
    )


def read_back(transaction: Transaction, number: int) -> Mandate:
    found = get_mandate(transaction, number)
    assert found is not None
    return found
