"""What the load's sessions have ordered, and what each next decision orders (slice 323,
10.1): the settled cases a settling reads the uses from, the user's words that allow the
orders, and the orders, as long as they can be. In one session each decision, of its
history and of the load, orders as many as it may.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, Final

from operations.case_steps_support import order_document, said_source
from store.activity_cases import add_case

from amoeba.operations.grants import (
    ORDER_ON_MAX_CHARS,
    ORDERS_MAX,
    SOURCE_WORDS_MAX_CHARS,
)
from amoeba.operations.guarded_actions import GrantKind, GuardedAction
from amoeba.operations.said_models import SAID_QUESTION_MAX_CHARS, SAID_TEXT_MAX_CHARS
from amoeba.store.case_orders import CaseOrder, OrderGrant, encode_orders
from amoeba.store.case_values import CaseState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.said import NewSaid, record_said
from amoeba.store.store import Store, Transaction
from load.door_load_support import OLD_START

#: The settled cases with orders in each session.
SETTLED_IN_SESSION: Final = 200
#: The number, among the load's sessions, of the one whose decisions order all they may.
FULL_SESSION: Final = 0
#: What a decision of the others orders. With all fifty at the most, the hub's one queue
#: was full for half of the load on a CI machine, which measured the machine.
USUAL_ORDERS: Final = 2
#: What the user's words carried in those, and what they carry next: a record carries
#: each action once, so a session's records last for as many cases as there are of
#: these.
CARRIED: Final = GuardedAction.START_WORK
NEXT_ACTIONS: Final = (
    GuardedAction.PUSH,
    GuardedAction.MERGE,
    GuardedAction.UPDATE_INSTALLED,
    GuardedAction.DELETE,
    GuardedAction.RELEASE,
    GuardedAction.SEND_OUTSIDE,
)
_ON: Final = "o" * ORDER_ON_MAX_CHARS
_WORDS: Final = "w" * SOURCE_WORDS_MAX_CHARS
#: The words are at its end, so all of it is read to find them.
_SAID: Final = "s" * (SAID_TEXT_MAX_CHARS - SOURCE_WORDS_MAX_CHARS) + _WORDS


def seed_ordering_session(
    store: Store,
    conversation: str,
    member: str,
    machine: str,
    first_decision: int,
    *,
    orders_each: int = ORDERS_MAX,
) -> tuple[int, ...]:
    """``SETTLED_IN_SESSION`` settled cases of ``conversation`` with ``orders_each``,
    numbered as decisions from ``first_decision`` on, and as many records of the user's
    words in it. The numbers of the records, each of which allows an order of the next
    case."""
    now = datetime.now(UTC)
    with store.write() as transaction:
        records = tuple(
            _record(transaction, conversation, member, number, now)
            for number in range(orders_each)
        )
        orders = encode_orders(tuple(map(_carried, records)))
        for number in range(SETTLED_IN_SESSION):
            opened = OLD_START + timedelta(minutes=number)
            add_case(
                transaction,
                CaseState.SETTLED,
                opened,
                member=member,
                machine=machine,
                conversation=conversation,
                expires_at=now + timedelta(days=30),
                # Before what the readers of ``decisions`` read, as all that is seeded
                # from ``OLD_START`` on.
                judged_at=encode_timestamp(opened),
                decision_no=first_decision + number,
                orders=orders,
            )
    return records


def _record(
    transaction: Transaction, conversation: str, member: str, number: int, now: datetime
) -> int:
    return record_said(
        transaction,
        NewSaid(
            session_id=conversation,
            entry_uuid=f"{conversation}-said-{number}",
            project_id=member,
            directory=f"/work/{member}",
            text=_SAID,
            text_cut=False,
            question="q" * SAID_QUESTION_MAX_CHARS,
            question_cut=False,
        ),
        now=OLD_START,
        expires_at=now + timedelta(days=30),
    )


def _carried(record: int) -> CaseOrder:
    return CaseOrder(
        action=CARRIED.value,
        on=_ON,
        amount_usd=None,
        limit_usd=None,
        grant=OrderGrant(GrantKind.SAID.value, record, None, None, _WORDS),
        missing=None,
    )


def next_orders(records: tuple[int, ...], settled: int) -> list[dict[str, Any]]:
    """The orders of a session's next decision after ``settled`` of them in the load:
    one for each of ``records``, which holds."""
    action = NEXT_ACTIONS[settled].value
    return [
        order_document(action, said_source(record, _WORDS), on=_ON)
        for record in records
    ]
