"""The user's messages and the sessions they are sent to, for tests (slice 386)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Final

from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.models import Session
from amoeba.store.said import record_page_words
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Transaction
from amoeba.store.user_messages import (
    NewUserMessage,
    UserMessage,
    change_user_message,
    insert_user_message,
    user_message,
)
from amoeba.store.vocabulary import UserMessageState
from amoeba.wire.times import DOOR_VERSION
from store.message_support import ADDRESSEE, NOW, TTL

SESSION: Final = "session-1"
OTHER_SESSION: Final = "session-2"
STALE: Final = timedelta(seconds=30)
STALE_SECONDS: Final = STALE.total_seconds()
#: How long the record of the words lasts.
KEPT: Final = timedelta(days=30)
QUESTION: Final = "now or Friday?"


def beat(
    transaction: Transaction,
    session_id: str = SESSION,
    *,
    member_id: str = ADDRESSEE,
    now: datetime = NOW,
    door_version: int = DOOR_VERSION,
    push_confirmed_at: datetime | None = None,
) -> None:
    """The session's row on the acting machine, its last heartbeat at ``now``."""
    upsert_session(
        transaction,
        Session(
            session_id=session_id,
            member_id=member_id,
            client="claude-code",
            directory="/work",
            started_at=now,
            heartbeat_at=now,
            push_confirmed_at=push_confirmed_at,
            client_version="1.0.0",
            door_version=door_version,
        ),
    )


def write_message(
    transaction: Transaction,
    text: str = "Friday",
    *,
    key: str | None = None,
    session_id: str = SESSION,
    member_id: str = ADDRESSEE,
    machine: str = LOCAL_MACHINE_NAME,
    question: str | None = QUESTION,
    now: datetime = NOW,
    ttl: timedelta = TTL,
) -> str:
    """The user's message as the page's call stores it, less its delivery; its id. The
    key is made from the text when none is given."""
    key = f"key of {text}" if key is None else key
    number = record_page_words(
        transaction, text, question, key, now=now, expires_at=now + KEPT
    )
    new = NewUserMessage(
        said_id=number,
        key=key,
        member_id=member_id,
        session_id=session_id,
        machine=machine,
        text=text,
        question=question,
    )
    return insert_user_message(transaction, new, ttl=ttl, now=now)


def read_message(
    transaction: Transaction, message_id: str, now: datetime = NOW
) -> UserMessage:
    message = user_message(transaction, message_id, now, STALE_SECONDS)
    assert message is not None
    return message


def end_message(
    transaction: Transaction,
    message_id: str,
    state: UserMessageState,
    now: datetime = NOW,
) -> UserMessage:
    """The message moved to ``state``, with the answer or the reason that state has."""
    return change_user_message(
        transaction,
        read_message(transaction, message_id, now),
        state,
        now,
        answer="Will do." if state is UserMessageState.ANSWERED else None,
        reason="no longer needed" if state is UserMessageState.CANCELLED else None,
    )
