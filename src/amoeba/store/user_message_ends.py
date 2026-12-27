"""How the user's messages end, but for an answer (386, D4).

A message still open when its session ends becomes ``undelivered`` and comes back to
the user. Where a session's row is removed, ``close_undelivered`` runs after it in the
same transaction, so nothing needs a list of the rows that went. The sweep finds the
rest by the one rule for a live session. A closed message has no delivery: the session
it would name is gone.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_user_messages
from amoeba.store.deliveries import write_delivery
from amoeba.store.row_values import encode_timestamp, integer
from amoeba.store.sessions import oldest_live_heartbeat
from amoeba.store.user_messages import (
    UserMessage,
    change_user_message,
    message_from_row,
)
from amoeba.store.vocabulary import (
    MEMBER_REMOVED_REASON,
    DeliveryEvent,
    UserMessageState,
)

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


def close_undelivered(transaction: Transaction, now: datetime) -> None:
    """Close every open message whose session has no row for its member."""
    transaction.execute(sql_user_messages.CLOSE_WITHOUT_ROW, (encode_timestamp(now),))


def close_undelivered_of(
    transaction: Transaction, session_id: str, now: datetime
) -> None:
    """Close every open message to a session that will never read one, though it has a
    row: it is on another door version."""
    transaction.execute(
        sql_user_messages.CLOSE_OF_SESSION, (encode_timestamp(now), session_id)
    )


def cancel_for_user(
    transaction: Transaction,
    message: UserMessage,
    now: datetime,
    reason: str | None = None,
) -> UserMessage:
    """Cancel ``message`` as the user asked; returns it changed. Its session is told,
    an ended one too: it may come back, and must not act on it then."""
    cancelled = change_user_message(
        transaction, message, UserMessageState.CANCELLED, now, reason=reason
    )
    write_delivery(
        transaction,
        message.member_id,
        message.message_id,
        DeliveryEvent.CANCELLED,
        now,
        session_id=message.session_id,
    )
    return cancelled


def cancel_messages_to_member(
    transaction: Transaction, member_id: str, now: datetime
) -> None:
    """Cancel the open and the undelivered messages to a member that was removed, so
    they do not stay under "Needs you". Nobody is told: the member is gone."""
    transaction.execute(
        sql_user_messages.CANCEL_TO_MEMBER,
        (MEMBER_REMOVED_REASON, encode_timestamp(now), member_id),
    )


def sweep_user_messages(
    transaction: Transaction, now: datetime, stale_seconds: float, cutoff: str
) -> None:
    """The sweep's three steps, in D4's order: an ended session's message is closed
    before anything expires, so it never expires unseen; then what is due expires, and
    its session is told; then the messages that ended before ``cutoff`` go."""
    oldest = oldest_live_heartbeat(now, stale_seconds)
    stamp = encode_timestamp(now)
    transaction.execute(sql_user_messages.CLOSE_NOT_LIVE, (stamp, oldest))
    due = transaction.execute(
        sql_user_messages.SELECT_DUE_USER_MESSAGES, (oldest, stamp)
    ).fetchall()
    for row in due:
        message = message_from_row(row)
        change_user_message(transaction, message, UserMessageState.EXPIRED, now)
        write_delivery(
            transaction,
            message.member_id,
            message.message_id,
            DeliveryEvent.EXPIRED,
            now,
            session_id=message.session_id,
        )
    transaction.execute(sql_user_messages.DELETE_PRUNABLE_DELIVERIES, (cutoff,))
    transaction.execute(sql_user_messages.DELETE_PRUNABLE_MESSAGES, (cutoff,))


def user_messages_due(
    transaction: Transaction, now: datetime, stale_seconds: float, cutoff: str
) -> bool:
    """Whether ``sweep_user_messages`` has anything to do; reads only."""
    row = transaction.execute(
        sql_user_messages.SELECT_SWEEP_DUE,
        (oldest_live_heartbeat(now, stale_seconds), encode_timestamp(now), cutoff),
    ).fetchone()
    if row is None:
        raise AssertionError("the due check of the user's messages returned no row")
    return integer(row[0], "sweep due") == 1
