"""``cancel_message``: the user cancels or drops a message of theirs, on Amoeba's page
(slice 386). Only the page can call it, as ``write_to_session``."""

from __future__ import annotations

from pydantic import ValidationError

from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.user_message_models import (
    CancelMessageOutcome,
    CancelMessageRejection,
    CancelMessageRequest,
    CancelMessageResult,
    user_message_view,
)
from amoeba.store.store import Store
from amoeba.store.user_message_ends import cancel_for_user
from amoeba.store.user_messages import user_message, user_state
from amoeba.store.vocabulary import UserMessageState


def cancel_message(
    store: Store, document: object, edges: ServedEdges
) -> CancelMessageResult:
    """End the message ``document`` names, open or undelivered. A rejection writes
    nothing.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = CancelMessageRequest.model_validate(document)
    except ValidationError as error:
        return CancelMessageResult.rejected(
            CancelMessageRejection.MALFORMED, *validation_problems(error)
        )
    now = edges.clock()
    stale_seconds = edges.load_config().session_stale_seconds
    with store.write() as transaction:
        message = user_message(transaction, request.id, now, stale_seconds)
        if message is None:
            return CancelMessageResult.rejected(
                CancelMessageRejection.NO_SUCH_MESSAGE,
                f"no message has the id {request.id}",
            )
        state = user_state(message, now)
        if state not in (UserMessageState.OPEN, UserMessageState.UNDELIVERED):
            return CancelMessageResult.rejected(
                CancelMessageRejection.NOT_APPLICABLE,
                f"{request.id} is already {state.value}",
            )
        cancelled = cancel_for_user(transaction, message, now)
        return CancelMessageResult(
            outcome=CancelMessageOutcome.CANCELLED,
            message=user_message_view(transaction, cancelled, now),
        )
