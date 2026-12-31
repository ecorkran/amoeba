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
from amoeba.store.mandate_values import ABOUT_A_RUN, MandateState
from amoeba.store.mandates import carried_by, get_mandate, mandates_not_ended
from amoeba.store.row_values import encode_timestamp

if TYPE_CHECKING:
    from amoeba.store.case_list import WaitingCase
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
        return _held_by(transaction, case.mandate_id, case.status.reason)
    if case.needs is CaseNeeds.NOTHING:
        return None
    return _handed_over(transaction, case.opening.conversation_id, case.opened_at)


def mandate_stalled_by(
    transaction: Transaction, case: WaitingCase, now: datetime
) -> Mandate | None:
    """As ``mandate_waiting_for``, for a case as the list of what waits has it, which no
    sweep came before: a mandate whose time is over waits for nothing."""
    if case.mandate_id is not None:
        mandate = _held_by(transaction, case.mandate_id, case.reason)
    elif case.needs is CaseNeeds.NOTHING:
        return None
    else:
        mandate = _handed_over(transaction, case.conversation_id, case.opened_at)
    return mandate if mandate is not None and mandate.closes_at > now else None


def paused_runs_asked_about(
    transaction: Transaction, now: datetime
) -> frozenset[tuple[str, str]]:
    """The run that each held mandate asks the user about, with its machine's name."""
    return frozenset(
        (mandate.terms.machine, mandate.hold_run)
        for mandate in mandates_not_ended(transaction)
        if mandate.hold_reason in ABOUT_A_RUN
        and mandate.hold_run is not None
        and mandate.closes_at > now
    )


def _held_by(
    transaction: Transaction, mandate_id: int, reason: CaseReason | None
) -> Mandate | None:
    """The mandate that is held with a case about it, which has this reason."""
    if reason is not CaseReason.MANDATE_HELD:
        return None
    mandate = get_mandate(transaction, mandate_id)
    return mandate if mandate and mandate.state is MandateState.HELD else None


def _handed_over(
    transaction: Transaction, conversation_id: str, opened_at: datetime
) -> Mandate | None:
    """The mandate whose session handed a case over at this time, after its last step
    was claimed."""
    mandate = carried_by(transaction, conversation_id)
    if mandate is None:
        return None
    return mandate if opened_at >= _since(transaction, mandate) else None


def _since(transaction: Transaction, mandate: Mandate) -> datetime:
    """When the last step was claimed, or with none when the mandate was given."""
    step = last_step(transaction, mandate.mandate_id)
    return mandate.given_at if step is None else step.claimed_at
