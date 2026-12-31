"""What the user wrote on Amoeba's page, as the steps of a case use it (slice 324, D6).

An answer on the page to a case of the conversation is the user's own words there, as
their typed ones are, and can allow what a decision orders. A message to the session can
only stop. Both count for "they wrote since the case was opened".
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from amoeba.operations.said_models import SAID_LIST_LIMIT, SaidRecordView
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.case_sessions import session_in
from amoeba.store.said import (
    answer_before,
    answers_a_case,
    get_said,
    page_words_of,
    page_words_since,
)

if TYPE_CHECKING:
    from amoeba.operations.steps.context import StepContext
    from amoeba.store.cases import Case
    from amoeba.store.said import SaidRecord


def shown_page_words(
    context: StepContext, conversation: str
) -> tuple[tuple[PageWordsView, ...], bool]:
    """The newest of what the user wrote on the page to the conversation, newest first,
    and whether some are left out."""
    transaction = context.transaction
    words, more = page_words_of(
        transaction,
        conversation,
        session_in(transaction, conversation),
        context.now,
        SAID_LIST_LIMIT,
    )
    return (
        tuple(
            PageWordsView(
                record=SaidRecordView.from_record(each.record), case=each.case_id
            )
            for each in words
        ),
        more,
    )


def wrote_on_page_since(context: StepContext, case: Case) -> bool:
    """Whether the user wrote on the page to the case's conversation since the case was
    opened."""
    transaction = context.transaction
    conversation = case.opening.conversation_id
    return page_words_since(
        transaction,
        conversation,
        session_in(transaction, conversation),
        case.opened_at,
        context.now,
    )


def own_words(
    context: StepContext, number: int, conversation: str
) -> SaidRecord | None:
    """The record ``number``, when it is of what the user said in the conversation:
    typed there, or an answer on the page to one of its cases. A decision can rest on
    no other record."""
    record = get_said(context.transaction, number, context.now)
    if record is None:
        return None
    if record.session_id == conversation:
        return record
    answers = answers_a_case(context.transaction, number, conversation)
    return record if answers else None


def reply_to_last_case(context: StepContext, case: Case) -> int | None:
    """The number of the user's answer on the page to the case before this one in the
    conversation: what the agent, which asks again, has just been told."""
    return answer_before(
        context.transaction, case.opening.conversation_id, case.case_id
    )
