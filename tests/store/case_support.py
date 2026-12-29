"""Cases for the tests: rows by plain SQL, as they are stored, and cases opened through
the store."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime, timedelta
from typing import Final

from amoeba.look_ups.models import LookUp, LookUpName
from amoeba.store.case_ends import CaseName
from amoeba.store.case_orders import CaseOrder, OrderGrant
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseEntryPoint,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import (
    Case,
    CaseRequest,
    NewCase,
    get_case,
    open_for_pm,
    open_judging,
)
from amoeba.store.store import Store, Transaction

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


#: The clock of the tests that open cases through ``store.cases``.
OPENED_AT: Final = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
JUDGE_UNTIL: Final = OPENED_AT + timedelta(seconds=116)
CLOSE_AT: Final = JUDGE_UNTIL + timedelta(days=7)
KEEP_UNTIL: Final = OPENED_AT + timedelta(days=180)
SEEN_ENTRY: Final = "entry-seen"


def new_case(
    conversation_id: str = CONVERSATION,
    *,
    member_id: str | None = "consumer",
    seen_entries: tuple[str, ...] = (SEEN_ENTRY,),
) -> NewCase:
    return NewCase(
        entry_point=CaseEntryPoint.TURN_END,
        member_id=member_id,
        directory="/work/consumer",
        conversation_id=conversation_id,
        asked="Which one should I take?",
        message="There are two. Which one should I take?",
        message_cut=True,
        requests=(
            CaseRequest(entry_uuid=None, text="Look at both.", cut=False),
            CaseRequest(entry_uuid=SEEN_ENTRY, text="Then go on.", cut=True),
        ),
        seen_entries=seen_entries,
    )


def look_up(number: int = 1, *, known: bool = True) -> LookUp:
    """A look-up of a judgement: a tag and when it was made."""
    return LookUp(
        number=number,
        name=LookUpName.GIT_TAGS,
        arguments={"name": "0.9.0"},
        known=known,
        fact="v0.9.0, tagged 2026-11-19" if known else "",
        answer="v0.9.0 2026-11-19" if known else "git gave no answer in 10 seconds",
        cut=False,
        seconds=0.2,
    )


def case_order(action: str, *, said: int, on: str = "version 0.9.0") -> CaseOrder:
    """An order that a record of the user's words allows."""
    grant = OrderGrant("said", said, None, None, "then release it")
    return CaseOrder(action, on, None, None, grant, None)


def judging_case(
    transaction: Transaction, conversation_id: str = CONVERSATION
) -> CaseName:
    """A new case a model is judging."""
    number = open_judging(
        transaction,
        new_case(conversation_id),
        "sonnet",
        check_model="opus",
        now=OPENED_AT,
        judge_by=JUDGE_UNTIL,
        closes_at=CLOSE_AT,
        expires_at=KEEP_UNTIL,
    )
    return CaseName(number, conversation_id)


def for_pm_case(
    transaction: Transaction,
    conversation_id: str = CONVERSATION,
    *,
    reason: CaseReason = CaseReason.TURN_LIMIT,
    seen_entries: tuple[str, ...] = (SEEN_ENTRY,),
) -> CaseName:
    """A new case that is the user's from the start."""
    number = open_for_pm(
        transaction,
        new_case(conversation_id, seen_entries=seen_entries),
        reason,
        now=OPENED_AT,
        closes_at=CLOSE_AT,
        expires_at=KEEP_UNTIL,
    )
    return CaseName(number, conversation_id)


def case_at(store: Store, name: CaseName, now: datetime) -> Case:
    """The case as a read at ``now`` gives it."""
    with store.read() as transaction:
        found = get_case(transaction, name.case_id, now)
    assert found is not None
    return found


def stored_cases(store: Store) -> list[tuple[object, ...]]:
    """Every column of every case, as stored."""
    with store.read() as transaction:
        return transaction.execute("SELECT * FROM cases ORDER BY case_id").fetchall()
