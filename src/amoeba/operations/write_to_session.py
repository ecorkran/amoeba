"""``write_to_session``: the user writes to one session, from Amoeba's page (slice 386).

Only the page can call it: it has no command, no tool and no place on the machine door
(D1). One write transaction looks for the page's ``key`` first, so a second press of
Send gives the message the first one stored. Otherwise it checks the session and stores
the recorded words, the message and one delivery that names the session. With
``replaces`` it also ends the undelivered message that this one is sent instead of.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.status_machines import differs_from_hub
from amoeba.operations.user_message_models import (
    WriteToSessionOutcome,
    WriteToSessionRejection,
    WriteToSessionRequest,
    WriteToSessionResult,
    user_message_view,
)
from amoeba.store.deliveries import write_delivery
from amoeba.store.models import Session
from amoeba.store.programs import get_member
from amoeba.store.said import record_page_words
from amoeba.store.sessions import live_session, session_machine_names
from amoeba.store.store import Store, Transaction
from amoeba.store.user_message_ends import cancel_for_user
from amoeba.store.user_messages import (
    NewUserMessage,
    UserMessage,
    insert_user_message,
    user_message,
    user_message_by_key,
    user_state,
)
from amoeba.store.vocabulary import DeliveryEvent, UserMessageState


@dataclass(frozen=True)
class _Refused:
    code: WriteToSessionRejection
    problem: str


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
            session = _session(
                transaction, request, now, stale_seconds, edges.door_version
            )
            if isinstance(session, _Refused):
                return WriteToSessionResult.rejected(session.code, session.problem)
            replaced = _replaced(transaction, request, session, now, stale_seconds)
            if isinstance(replaced, _Refused):
                return WriteToSessionResult.rejected(replaced.code, replaced.problem)
            stored = _store(transaction, request, session, replaced, now, config)
        return WriteToSessionResult(
            outcome=WriteToSessionOutcome.SENT,
            message=user_message_view(transaction, stored, now),
        )


def _session(
    transaction: Transaction,
    request: WriteToSessionRequest,
    now: datetime,
    stale_seconds: float,
    door_version: int,
) -> Session | _Refused:
    session = live_session(transaction, now, stale_seconds, request.session)
    if session is None or get_member(transaction, session.member_id) is None:
        return _Refused(
            WriteToSessionRejection.NO_SUCH_SESSION,
            f"no running session has the id {request.session}: it has ended",
        )
    if differs_from_hub(session.door_version, door_version):
        return _Refused(
            WriteToSessionRejection.SESSION_BEHIND,
            "the session runs another version of Amoeba, so it would never read this: "
            "upgrade that machine and restart the session",
        )
    return session


def _replaced(
    transaction: Transaction,
    request: WriteToSessionRequest,
    session: Session,
    now: datetime,
    stale_seconds: float,
) -> UserMessage | _Refused | None:
    """The message this one is sent instead of; ``None`` for a first sending."""
    if request.replaces is None:
        return None
    message = user_message(transaction, request.replaces, now, stale_seconds)
    if message is None:
        return _Refused(
            WriteToSessionRejection.NOT_UNDELIVERED,
            f"no message has the id {request.replaces}",
        )
    state = user_state(message, now)
    if state is not UserMessageState.UNDELIVERED:
        return _Refused(
            WriteToSessionRejection.NOT_UNDELIVERED,
            f"{request.replaces} is {state.value}, not undelivered",
        )
    if message.member_id != session.member_id:
        return _Refused(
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
    number = record_page_words(
        transaction,
        request.text,
        question,
        request.key,
        now=now,
        expires_at=now + timedelta(days=config.said_keep_days),
    )
    new = NewUserMessage(
        said_id=number,
        key=request.key,
        member_id=session.member_id,
        session_id=session.session_id,
        machine=session_machine_names(transaction)[session.session_id],
        text=request.text,
        question=question,
    )
    ttl = timedelta(hours=config.request_open_ttl_hours)
    message_id = insert_user_message(transaction, new, ttl=ttl, now=now)
    write_delivery(
        transaction,
        session.member_id,
        message_id,
        DeliveryEvent.SENT,
        now,
        session_id=session.session_id,
    )
    if replaced is not None:
        cancel_for_user(transaction, replaced, now, f"sent again as {message_id}")
    stored = user_message(transaction, message_id, now, config.session_stale_seconds)
    if stored is None:
        raise AssertionError(f"{message_id} was just stored")
    return stored
