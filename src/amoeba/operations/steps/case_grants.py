"""Whether what a decision orders is allowed, by the hub's own rows (slice 323, D4).

``case_settle`` calls this inside its one transaction. The hub reads for itself that a
standing answer, a record or the session's mandate holds, that the copied words are in
it, and whether the user wrote since the case was opened, in the session or on the page.
What the check was shown, whether he said stop, and that a rule's words are on the main
branch come from the hook.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from amoeba.operations.grants import Confirmed, Facts, Order, Source, confirm
from amoeba.operations.guarded_actions import GrantKind
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.shown_mandate import ShownMandate, shown_mandate
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS, CaseSettleRequest
from amoeba.operations.steps.page_words import (
    own_words,
    reply_to_last_case,
    wrote_on_page_since,
)
from amoeba.store.case_orders import CaseOrder, OrderGrant, uses_in
from amoeba.store.cases import Case
from amoeba.store.mandates import carried_by
from amoeba.store.said import SaidRecord, first_said_since
from amoeba.store.standing import standing_reaching


@dataclass(frozen=True)
class CheckedOrders:
    """The orders of a decision, each confirmed or not."""

    #: As the case keeps them.
    orders: tuple[CaseOrder, ...] = ()
    #: What allows those that are allowed.
    grants: tuple[Source, ...] = ()
    #: Which orders have no grant, and why; ``None`` when none is missing.
    refused: str | None = None
    #: When the last of the records that allow one expires.
    keep_until: datetime | None = None


#: A judgement with no list of orders.
NO_ORDERS: Final = CheckedOrders()


def check_orders(
    context: StepContext, case: Case, request: CaseSettleRequest
) -> CheckedOrders:
    """Whether each order of ``request`` has its grant at this moment."""
    if request.check is None or not request.check.orders:
        return NO_ORDERS
    records = _records(context, request.conversation, request.check.orders)
    confirmed = confirm(
        request.check.orders, _facts(context, case, request, records=records)
    )
    grants = tuple(
        each.order.source
        for each in confirmed
        if each.missing is None and each.order.source is not None
    )
    return CheckedOrders(
        orders=tuple(_stored(each) for each in confirmed),
        grants=grants,
        refused=_refused(confirmed),
        keep_until=max(
            (
                records[source.number].expires_at
                for source in grants
                if source.kind is GrantKind.SAID and source.number is not None
            ),
            default=None,
        ),
    )


def _records(
    context: StepContext, conversation: str, orders: Sequence[Order]
) -> dict[int, SaidRecord]:
    """The records the orders name that are of what the user said here, by number."""
    found: dict[int, SaidRecord] = {}
    for order in orders:
        source = order.source
        if source is None or source.kind is not GrantKind.SAID or not source.number:
            continue
        record = own_words(context, source.number, conversation)
        if record is not None:
            found[record.id] = record
    return found


def _facts(
    context: StepContext,
    case: Case,
    request: CaseSettleRequest,
    *,
    records: dict[int, SaidRecord],
) -> Facts:
    check, transaction = request.check, context.transaction
    if check is None:
        raise AssertionError("only a checked decision has orders to confirm")
    carried = uses_in(transaction, request.conversation) if records else {}
    typed = first_said_since(
        transaction,
        request.conversation,
        case.opened_at,
        case.opening.seen_entries,
        context.now,
    )
    return Facts(
        decision=request.text,
        standing={
            row.standing_id: row.text
            for row in standing_reaching(transaction, case.opening.member_id)
        },
        said={number: record.text for number, record in records.items()},
        said_cut=frozenset(n for n, record in records.items() if record.text_cut),
        uses={
            (number, order.action): carried[number, order.action.value]
            for number in records
            for order in check.orders
            if (number, order.action.value) in carried
        },
        stopped=check.stopped,
        reply=reply_to_last_case(context, case),
        wrote_since=typed is not None or wrote_on_page_since(context, case),
        words_left_out=check.words_left_out,
        mandate=_mandate_then(context, case, request.conversation),
    )


def _mandate_then(
    context: StepContext, case: Case, conversation: str
) -> ShownMandate | None:
    """The mandate of the conversation if it stands. A step that was claimed after the
    case was opened is not the one the check was shown, so it is on none then."""
    mandate = carried_by(context.transaction, conversation)
    if mandate is None:
        return None
    stale_seconds = context.require_config().session_stale_seconds
    view = mandate_view(context.transaction, mandate, context.now, stale_seconds)
    if view.step is not None and view.step.claimed_at > case.opened_at:
        view = view.model_copy(update={"step": None})
    return shown_mandate(view)


def _stored(confirmed: Confirmed) -> CaseOrder:
    order, source = confirmed.order, confirmed.order.source
    return CaseOrder(
        action=order.action.value,
        on=order.on,
        amount_usd=order.amount_usd,
        limit_usd=order.limit_usd,
        grant=None
        if source is None or confirmed.missing is not None
        else OrderGrant(
            source.kind.value, source.number, source.path, source.commit, source.words
        ),
        missing=confirmed.why,
    )


def _refused(confirmed: Sequence[Confirmed]) -> str | None:
    """Each order with no grant and why, cut to what a case keeps."""
    reasons = [
        f"{each.order.action.value} ({each.order.on}): {each.why}"
        for each in confirmed
        if each.missing is not None
    ]
    return "; ".join(reasons)[:CASE_TEXT_MAX_CHARS] or None
