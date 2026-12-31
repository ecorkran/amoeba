"""What ``answer`` and ``dismiss`` do for a case of a mandate (slice 325, D7).

Only the user lets a held mandate go on, and only on the page or in its session: an
agent could otherwise answer its own stop. Each function runs in the transaction of the
call, which has swept.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from amoeba.operations.shown_commands import (
    VIEW_SHOWN,
    carry_stop_command,
    dismiss_case_command,
)
from amoeba.store.case_ends import CaseEnding
from amoeba.store.case_sessions import session_in
from amoeba.store.case_values import CaseReason
from amoeba.store.mandate_ends import lift
from amoeba.store.mandate_rows import WordsRead
from amoeba.store.mandate_waits import mandate_waiting_for
from amoeba.store.mandates import set_read
from amoeba.store.said import page_words_of

if TYPE_CHECKING:
    from amoeba.store.cases import Case
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.store import Transaction


def held_by_case(transaction: Transaction, case: Case) -> Mandate | None:
    """The mandate that is held for the reason this open case gives; ``None`` for any
    other case, one that says how a mandate ended among them."""
    if case.status.reason is not CaseReason.MANDATE_HELD:
        return None
    return mandate_waiting_for(transaction, case)


def page_only_problems(case: Case, mandate_id: int) -> tuple[str, ...]:
    """Why a terminal or an agent cannot answer the case, and what can be done."""
    held = case.status.reason is CaseReason.MANDATE_HELD
    return (
        f"only you can answer it: on the page (`{VIEW_SHOWN}`), or in its session",
        f"`{carry_stop_command(mandate_id)}` ends the mandate"
        if held
        else f"`{dismiss_case_command(case.case_id)}` closes it",
    )


def waits_problems(case: Case, mandate: Mandate) -> tuple[str, ...]:
    """Why the case cannot be dismissed, and the two ways on."""
    number = mandate.mandate_id
    return (
        f"mandate {number} waits for case {case.case_id}, so it needs an answer",
        f"or `{carry_stop_command(number)}`, which ends carrying on with "
        f"{mandate.terms.initiative}",
    )


def lift_with(
    transaction: Transaction,
    mandate: Mandate,
    how: CaseEnding,
    now: datetime,
    open_days: int,
) -> None:
    """Close the hold's case with the user's "Do this" and let the mandate go on. Their
    press counts as read, unless they wrote something before it that was not: that
    would then be passed over."""
    all_read = not _wrote_unread(transaction, mandate, now)
    lift(transaction, mandate, how, now=now, closes_at=now + timedelta(days=open_days))
    if all_read:
        read = WordsRead(mandate.read.entry, how.said)
        set_read(transaction, mandate.mandate_id, read)


def _wrote_unread(transaction: Transaction, mandate: Mandate, now: datetime) -> bool:
    """Whether the user wrote on the page to the session what no turn's end has read."""
    conversation = mandate.terms.conversation_id
    session = session_in(transaction, conversation)
    newest, _ = page_words_of(transaction, conversation, session, now, 1)
    seen = mandate.read.page_said or 0
    return any(each.record.id > seen for each in newest)
