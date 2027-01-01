"""``write_to_session``: the user writes to one session, from Amoeba's page (slice 386).

Only the page can call it: it has no command, no tool and no place on the machine door
(D1). One write transaction looks for the page's ``key`` first, so a second press of
Send gives the message the first one stored. Otherwise it checks the session and stores
the recorded words, the message and one delivery that names the session. With
``replaces`` it also ends the undelivered message that this one is sent instead of. With
none it closes the session's questions that wait on the user, as their next words in the
session would (324, D6).
"""

from __future__ import annotations

from datetime import datetime

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.session_words import (
    SessionRefused,
    close_answered,
    send_to_session,
    session_to_write_to,
)
from amoeba.operations.user_message_models import (
    WriteToSessionOutcome,
    WriteToSessionRejection,
    WriteToSessionRequest,
    WriteToSessionResult,
    user_message_view,
)
from amoeba.store.models import Session
from amoeba.store.store import Store, Transaction
from amoeba.store.user_message_ends import cancel_for_user
from amoeba.store.user_messages import (
    UserMessage,
    user_message,
    user_message_by_key,
    user_state,
)
from amoeba.store.vocabulary import UserMessageState


def write_to_session(
    store: Store, document: object, edges: ServedEdges
) -> WriteToSessionResult:
    """Send the text in ``document`` to its session. A rejection writes nothing.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = WriteToSessionRequest.model_validate(document)
    except ValidationError as error:
        return WriteToSessionResult.rejected(
            WriteToSessionRejection.MALFORMED, *validation_problems(error)
        )
    config = edges.load_config()
    now = edges.clock()
    stale_seconds = config.session_stale_seconds
    with store.write() as transaction:
        stored = user_message_by_key(transaction, request.key, now, stale_seconds)
        if stored is None:
            session = session_to_write_to(
                transaction, request.session, now, stale_seconds, edges.door_version
            )
            if isinstance(session, SessionRefused):
                return WriteToSessionResult.rejected(session.code, session.problem)
            replaced = _replaced(transaction, request, session, now, stale_seconds)
            if isinstance(replaced, SessionRefused):
                return WriteToSessionResult.rejected(replaced.code, replaced.problem)
            stored = _store(transaction, request, session, replaced, now, config)
        return WriteToSessionResult(
            outcome=WriteToSessionOutcome.SENT,
            message=user_message_view(transaction, stored, now),
        )


def _replaced(
    transaction: Transaction,
    request: WriteToSessionRequest,
    session: Session,
    now: datetime,
    stale_seconds: float,
) -> UserMessage | SessionRefused | None:
    """The message this one is sent instead of; ``None`` for a first sending."""
    if request.replaces is None:
        return None
    message = user_message(transaction, request.replaces, now, stale_seconds)
    if message is None:
        return SessionRefused(
            WriteToSessionRejection.NOT_UNDELIVERED,
            f"no message has the id {request.replaces}",
        )
    state = user_state(message, now)
    if state is not UserMessageState.UNDELIVERED:
        return SessionRefused(
            WriteToSessionRejection.NOT_UNDELIVERED,
            f"{request.replaces} is {state.value}, not undelivered",
        )
    if message.member_id != session.member_id:
        return SessionRefused(
            WriteToSessionRejection.OTHER_MEMBER,
            f"{request.replaces} was sent to another repo's session",
        )
    return message


def _store(
    transaction: Transaction,
    request: WriteToSessionRequest,
    session: Session,
    replaced: UserMessage | None,
    now: datetime,
    config: UserConfig,
) -> UserMessage:
    question = request.question if replaced is None else replaced.question
    stored = send_to_session(
        transaction, config, session, request.text, question, request.key, now
    )
    if replaced is None:
        close_answered(transaction, config, stored, now)
    else:
        why = f"sent again as {stored.message_id}"
        cancel_for_user(transaction, replaced, now, why)
    return stored
