"""Rows of ``cases`` by plain SQL, for the tests that need one as it is stored."""

from __future__ import annotations

import sqlite3
from typing import Final

from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.store import Transaction

OPENED: Final = "2026-11-20T12:00:00Z"
JUDGE_BY: Final = "2026-11-20T12:01:56Z"
CLOSES: Final = "2026-11-27T12:01:56Z"
CASE_EXPIRES: Final = "2027-05-19T12:00:00Z"
CONVERSATION: Final = "conversation-1"

#: What each state adds to a row that is being judged.
FIELDS_OF_STATE: Final[dict[CaseState, dict[str, object]]] = {
    CaseState.JUDGING: {},
    CaseState.SETTLED: {
        "decision": "Use the second.",
        "decision_no": 1,
        "judged_at": OPENED,
    },
    CaseState.FOR_PM: {"reason": CaseReason.LEFT_TO_PM.value},
    CaseState.CLOSED: {
        "reason": CaseReason.LEFT_TO_PM.value,
        "closed_reason": CaseClosedReason.AGED.value,
    },
}


def case_row(state: CaseState, **changed: object) -> dict[str, object]:
    """The columns of a case in ``state``, but for its number and owner."""
    return {
        "entry_point": "turn_end",
        "member_id": "consumer",
        "machine": "local",
        "directory": "/work/consumer",
        "conversation_id": CONVERSATION,
        "asked": "Which one should I take?",
        "message": "There are two. Which one should I take?",
        "message_cut": 0,
        "requests": "[]",
        "seen_entries": "[]",
        "state": state.value,
        "state_changed_at": OPENED,
        "opened_at": OPENED,
        "judge_by": JUDGE_BY,
        "closes_at": CLOSES,
        "expires_at": CASE_EXPIRES,
        "based_on": "[]",
        "model": "sonnet",
        **FIELDS_OF_STATE[state],
        **changed,
    }


def insert_case_row(
    connection: sqlite3.Connection | Transaction, row: dict[str, object]
) -> int:
    """Insert ``row`` with the store's owner; returns the case's number."""
    # The column names are this module's and the tests' own, never user text.
    names = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    cursor = connection.execute(
        f"INSERT INTO cases ({names}, owner_id) "  # noqa: S608
        f"VALUES ({marks}, (SELECT owner_id FROM owners))",
        tuple(row.values()),
    )
    assert cursor.lastrowid is not None
    return cursor.lastrowid
