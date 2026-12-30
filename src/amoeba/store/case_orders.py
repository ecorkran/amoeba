"""What a decision orders, as its case keeps it (slice 323, D4, D7).

It is read by statements of its own: for one case's record, and for which of a session's
records have carried an action. The lists of cases do not pay for it. No error holds a
text of it, because the words are the user's.

An action and the kind of a grant are text here: their vocabularies belong to
``operations``, which this layer does not import.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Final, TypedDict

from pydantic import TypeAdapter, ValidationError

from amoeba.store import sql_cases
from amoeba.store.case_values import BasisKind
from amoeba.store.errors import StoreRowError
from amoeba.store.row_values import integer, text

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


@dataclass(frozen=True)
class OrderGrant:
    """What allows an order."""

    #: Spelled as the ``BasisKind`` of the same source.
    kind: str
    #: The standing answer's or the record's; ``None`` for a rule.
    number: int | None
    #: The rules file and the commit it was read at; only for a rule.
    path: str | None
    commit: str | None
    #: The words there that allow it.
    words: str


@dataclass(frozen=True)
class CaseOrder:
    """One guarded action a decision orders."""

    action: str
    #: What it acts on.
    on: str
    #: Only for a spend.
    amount_usd: float | None
    limit_usd: float | None
    #: ``None`` exactly when ``missing`` says why.
    grant: OrderGrant | None
    missing: str | None


class _GrantUse(TypedDict):
    kind: str
    number: int | None


class _OrderUse(TypedDict):
    """What of a stored order says which record it used."""

    action: str
    grant: _GrantUse | None


_COLUMN: Final = "cases.orders"
_ORDERS: Final = TypeAdapter(tuple[CaseOrder, ...])
#: A settling reads every order of its session while the hub's other calls wait, so
#: the long texts of an order are passed over.
_USES: Final = TypeAdapter(tuple[_OrderUse, ...])


def encode_orders(orders: tuple[CaseOrder, ...]) -> str:
    """The JSON text stored for ``orders``."""
    return _ORDERS.dump_json(orders).decode()


def orders_of(transaction: Transaction, case_id: int) -> tuple[CaseOrder, ...]:
    """What the decision of this case orders; empty when there is no such case.

    Raises:
        StoreRowError: The stored list cannot be read.
    """
    row = transaction.execute(sql_cases.SELECT_ORDERS, (case_id,)).fetchone()
    return () if row is None else _decode(row[0], _ORDERS)


def uses_in(
    transaction: Transaction, conversation_id: str
) -> dict[tuple[int, str], int]:
    """The settled case of this session in which each record of the user's words carried
    each action, by the record's number and the action. A declined case is not settled,
    so it gives its uses back.

    Raises:
        StoreRowError: A stored list cannot be read.
    """
    rows = transaction.execute(
        sql_cases.SELECT_ORDERS_OF_SESSION, (conversation_id,)
    ).fetchall()
    said = BasisKind.SAID.value
    uses: dict[tuple[int, str], int] = {}
    for stored_id, orders in rows:
        case_id = integer(stored_id, "cases.case_id")
        for order in _decode(orders, _USES):
            grant = order["grant"]
            if grant is None or grant["kind"] != said or grant["number"] is None:
                continue
            uses.setdefault((grant["number"], order["action"]), case_id)
    return uses


def _decode[Read](
    value: object, orders: TypeAdapter[tuple[Read, ...]]
) -> tuple[Read, ...]:
    try:
        return orders.validate_json(text(value, _COLUMN))
    except ValidationError:
        raise StoreRowError(f"{_COLUMN} is not a JSON list of orders") from None
