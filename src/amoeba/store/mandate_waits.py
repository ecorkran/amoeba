"""Which cases a mandate waits for (slice 325, D5, D7).

It waits for the case of its own hold, and for what its session handed to the user
since the last step was claimed: a question that was open before that does not hold the
plan up.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Final

from amoeba.store import sql_cases
from amoeba.store.case_values import CaseNeeds, CaseReason, CaseState
from amoeba.store.cases import Case, case_from_row
from amoeba.store.mandate_steps import last_step
from amoeba.store.mandate_values import MandateState
from amoeba.store.mandates import carried_by, get_mandate
from amoeba.store.row_values import encode_timestamp

if TYPE_CHECKING:
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.store import Transaction

#: A case that is not over: it is being judged, or is the user's.
_OPEN: Final = frozenset({CaseState.JUDGING, CaseState.FOR_PM})


def cases_waited_for(
    transaction: Transaction, mandate: Mandate, now: datetime
) -> tuple[Case, ...]:
    """The open cases of the mandate's session that it waits for, its own hold's not
    among them, oldest first."""
    rows = transaction.execute(
        sql_cases.SELECT_WAITING_SINCE,
        (
            mandate.terms.conversation_id,
            encode_timestamp(_since(transaction, mandate)),
        ),
    ).fetchall()
    cases = (case_from_row(row, now) for row in rows)
    return tuple(case for case in cases if case.status.state in _OPEN)


def mandate_waiting_for(transaction: Transaction, case: Case) -> Mandate | None:
    """The mandate that waits for this case, as it was read; ``None`` when none does."""
    if case.status.state not in _OPEN:
        return None
    if case.mandate_id is not None:
        if case.status.reason is not CaseReason.MANDATE_HELD:
            return None
        held = get_mandate(transaction, case.mandate_id)
        return held if held and held.state is MandateState.HELD else None
    mandate = carried_by(transaction, case.opening.conversation_id)
    if mandate is None or case.needs is CaseNeeds.NOTHING:
        return None
    return mandate if case.opened_at >= _since(transaction, mandate) else None


def _since(transaction: Transaction, mandate: Mandate) -> datetime:
    """When the last step was claimed, or with none when the mandate was given."""
    step = last_step(transaction, mandate.mandate_id)
    return mandate.given_at if step is None else step.claimed_at
