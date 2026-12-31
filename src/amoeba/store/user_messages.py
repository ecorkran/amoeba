"""The user's messages: what the user typed on Amoeba's page to one session (386).

A message is a ``messages`` row of the kind ``user``. Request code never reads one
(``get_message`` leaves them out), and ``Message`` keeps meaning a request or a note.
Each read says whether the message's session is live, which its state depends on (D4):
read ``user_state``, not ``UserMessage.state``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Final, Protocol

from amoeba.store import sql_user_messages
from amoeba.store.messages import ROOT_DEPTH
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_integer,
    optional_text,
    optional_timestamp,
    text,
    vocabulary,
)
from amoeba.store.sessions import oldest_live_heartbeat
from amoeba.store.vocabulary import UserMessageState

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

#: The start of a user message's id, and of no other: an id an agent chooses cannot
#: hold a colon (D5).
USER_ID_PREFIX: Final = "user:"
#: A whole user message id, as a pattern with no anchors.
USER_ID_FORM: Final = rf"{re.escape(USER_ID_PREFIX)}[1-9][0-9]*"
#: SQLite's "no limit".
_NO_LIMIT: Final = -1


def user_message_id(number: int) -> str:
    """The id of the message whose words are the ``said`` record ``number``."""
    return f"{USER_ID_PREFIX}{number}"


def is_user_message_id(message_id: str) -> bool:
    """Whether ``message_id`` is a user message's, by its form."""
    return message_id.startswith(USER_ID_PREFIX)


@dataclass(frozen=True)
class NewUserMessage:
    """A message the user sends, whose words are already recorded."""

    #: The number of the ``said`` record of its words.
    said_id: int
    #: The page's key for one press of Send, which that record holds too.
    key: str
    member_id: str
    session_id: str
    #: The machine's name when written; not a reference.
    machine: str
    text: str
    #: The agent's line the words answer; ``None`` when they answer none.
    question: str | None
    #: The case they answer (324, D4); ``None`` for a message written to the session.
    case_id: int | None = None


@dataclass(frozen=True)
class UserMessage:
    """One ``messages`` row of the kind ``user``, and what its session's row says."""

    message_id: str
    said_id: int
    key: str
    member_id: str
    session_id: str
    machine: str
    text: str
    question: str | None
    #: The stored state. Read ``user_state``, not this.
    state: UserMessageState
    #: The agent's answer.
    answer: str | None
    reason: str | None
    created_at: datetime
    state_changed_at: datetime
    expires_at: datetime
    #: Whether its session is live for its member now.
    session_live: bool
    #: The last heartbeat in its session's row; ``None`` when there is no row.
    session_heartbeat_at: datetime | None
    #: The case it answers (324, D4).
    case_id: int | None = None


def user_state(message: UserMessage, now: datetime) -> UserMessageState:
    """The state every read shows (D4): an open message whose session has ended is
    ``undelivered``, which is checked first, and one at or past ``expires_at`` is
    ``expired``, before anything records either."""
    return state_of(
        message.state,
        session_live=message.session_live,
        expires_at=message.expires_at,
        now=now,
    )


def state_of(
    stored: UserMessageState,
    *,
    session_live: bool,
    expires_at: datetime,
    now: datetime,
) -> UserMessageState:
    """``user_state`` for a reader that has only these columns."""
    if stored is not UserMessageState.OPEN:
        return stored
    if not session_live:
        return UserMessageState.UNDELIVERED
    if expires_at <= now:
        return UserMessageState.EXPIRED
    return stored


def undelivered_since(message: UserMessage) -> datetime:
    """Since when an undelivered message is so (D6): when that was recorded, or until
    then its session's last heartbeat. With no row to have one, it is when the message
    was sent, the last time its session is known to have been live."""
    recorded = message.state is UserMessageState.UNDELIVERED
    if recorded or message.session_heartbeat_at is None:
        return message.state_changed_at
    return message.session_heartbeat_at


def state_since(message: UserMessage, now: datetime) -> datetime:
    """Since when ``user_state`` holds: when it was recorded, or for a state that only
    a read has worked out, when that came about."""
    state = user_state(message, now)
    if state is UserMessageState.UNDELIVERED:
        return undelivered_since(message)
    if state is not message.state:
        return message.expires_at
    return message.state_changed_at


class ToOneSession(Protocol):
    """A message that names the one session it is for: the user's, or a notice."""

    @property
    def session_id(self) -> str: ...
    @property
    def member_id(self) -> str: ...
    @property
    def machine(self) -> str: ...


def is_addressed_to(
    message: ToOneSession, *, session_id: str | None, member_id: str, machine: str
) -> bool:
    """Whether the caller is the one session the message is for: its id, for the member
    and on the machine the message names (D3). A caller with no session is not."""
    return (message.session_id, message.member_id, message.machine) == (
        session_id,
        member_id,
        machine,
    )


def insert_user_message(
    transaction: Transaction, new: NewUserMessage, *, ttl: timedelta, now: datetime
) -> str:
    """Store ``new`` as ``open`` until ``now + ttl``; returns its id."""
    message_id = user_message_id(new.said_id)
    stamp = encode_timestamp(now)
    transaction.execute(
        sql_user_messages.INSERT_USER_MESSAGE,
        (
            message_id,
            new.member_id,
            new.session_id,
            new.machine,
            ROOT_DEPTH,
            new.text,
            new.question,
            UserMessageState.OPEN.value,
            stamp,
            stamp,
            encode_timestamp(now + ttl),
            new.said_id,
            new.key,
            new.case_id,
            transaction.owner_for("messages"),
        ),
    )
    return message_id


def user_message(
    transaction: Transaction, message_id: str, now: datetime, stale_seconds: float
) -> UserMessage | None:
    """The user's message with this id; a request or a note is none."""
    return _one(
        transaction,
        sql_user_messages.SELECT_USER_MESSAGE,
        message_id,
        oldest_live_heartbeat(now, stale_seconds),
    )


def user_message_by_key(
    transaction: Transaction, key: str, now: datetime, stale_seconds: float
) -> UserMessage | None:
    """The message the page sent with this key. A request or a note that names the
    same record of the user's words is not one."""
    return _one(
        transaction,
        sql_user_messages.SELECT_USER_MESSAGE_BY_KEY,
        key,
        oldest_live_heartbeat(now, stale_seconds),
    )


def user_messages_of_session(
    transaction: Transaction,
    session_id: str,
    limit: int | None,
    now: datetime,
    stale_seconds: float,
) -> tuple[UserMessage, ...]:
    """The messages sent to the session, newest first; ``None`` is all of them."""
    rows = transaction.execute(
        sql_user_messages.SELECT_USER_MESSAGES_OF_SESSION,
        (
            oldest_live_heartbeat(now, stale_seconds),
            session_id,
            _NO_LIMIT if limit is None else limit,
        ),
    ).fetchall()
    return tuple(message_from_row(row) for row in rows)


def undelivered_messages(
    transaction: Transaction, now: datetime, stale_seconds: float
) -> tuple[UserMessage, ...]:
    """Every message that is undelivered at ``now``, whether or not that is recorded,
    in the order they were sent."""
    rows = transaction.execute(
        sql_user_messages.SELECT_PERHAPS_UNDELIVERED,
        (oldest_live_heartbeat(now, stale_seconds),),
    ).fetchall()
    found = (message_from_row(row) for row in rows)
    return tuple(
        each for each in found if user_state(each, now) is UserMessageState.UNDELIVERED
    )


def change_user_message(
    transaction: Transaction,
    message: UserMessage,
    state: UserMessageState,
    now: datetime,
    *,
    answer: str | None = None,
    reason: str | None = None,
) -> UserMessage:
    """Move ``message`` from the stored state it was read in to ``state``; returns it
    changed. It writes no delivery: its callers do, where one is due.

    Raises:
        ValueError: The stored state is no longer the one ``message`` has; nothing
            was changed.
    """
    cursor = transaction.execute(
        sql_user_messages.CHANGE_USER_MESSAGE,
        (
            state.value,
            answer,
            reason,
            encode_timestamp(now),
            message.message_id,
            message.state.value,
        ),
    )
    if cursor.rowcount != 1:
        raise ValueError(f"{message.message_id} is no longer {message.state.value}")
    return replace(
        message,
        state=state,
        answer=message.answer if answer is None else answer,
        reason=message.reason if reason is None else reason,
        state_changed_at=now,
    )


def _one(
    transaction: Transaction, statement: str, key: str, oldest: str
) -> UserMessage | None:
    row = transaction.execute(statement, (oldest, key)).fetchone()
    return None if row is None else message_from_row(row)


def message_from_row(row: tuple[object, ...]) -> UserMessage:
    """One row of a select of ``sql_user_messages``."""
    return UserMessage(
        message_id=text(row[0], "messages.message_id"),
        said_id=integer(row[1], "messages.said_id"),
        key=text(row[2], "messages.said_entry_uuid"),
        member_id=text(row[3], "messages.to_member"),
        session_id=text(row[4], "messages.to_session"),
        machine=text(row[5], "messages.to_machine"),
        text=text(row[6], "messages.body"),
        question=optional_text(row[7], "messages.question"),
        state=vocabulary(row[8], UserMessageState, "messages.state"),
        answer=optional_text(row[9], "messages.result"),
        reason=optional_text(row[10], "messages.reason"),
        created_at=decode_timestamp(row[11], "messages.created_at"),
        state_changed_at=decode_timestamp(row[12], "messages.state_changed_at"),
        expires_at=decode_timestamp(row[13], "messages.expires_at"),
        session_live=bool(integer(row[14], "session_live")),
        session_heartbeat_at=optional_timestamp(row[15], "sessions.heartbeat_at"),
        case_id=optional_integer(row[16], "messages.case_id"),
    )
