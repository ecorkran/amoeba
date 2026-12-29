"""What the judge looked up, as its case keeps it (slice 322, D8).

It is read by a statement of its own, for one case's record: the lists of cases do not
pay for it. No error holds a text of it, because an answer may be private.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from pydantic import TypeAdapter, ValidationError

from amoeba.look_ups.models import LookUp
from amoeba.store import sql_cases
from amoeba.store.errors import StoreRowError
from amoeba.store.row_values import text

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

_COLUMN: Final = "cases.look_ups"
_LOOK_UPS: Final = TypeAdapter(tuple[LookUp, ...])


def encode_look_ups(look_ups: tuple[LookUp, ...]) -> str:
    """The JSON text stored for ``look_ups``."""
    return _LOOK_UPS.dump_json(look_ups).decode()


def look_ups_of(transaction: Transaction, case_id: int) -> tuple[LookUp, ...]:
    """What was looked up for this case, in the order it was asked; empty when there is
    no such case.

    Raises:
        StoreRowError: The stored list cannot be read.
    """
    row = transaction.execute(sql_cases.SELECT_LOOK_UPS, (case_id,)).fetchone()
    if row is None:
        return ()
    try:
        return _LOOK_UPS.validate_json(text(row[0], _COLUMN))
    except ValidationError:
        raise StoreRowError(f"{_COLUMN} is not a JSON list of look-ups") from None
