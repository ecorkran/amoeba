"""Recording what the user types on Amoeba's page, and sending it to a session: the
steps that a message to a session (386, D5) and an answer to a case (324, D4) share."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from amoeba.store.deliveries import write_delivery
from amoeba.store.said import record_page_words
from amoeba.store.user_messages import NewUserMessage, insert_user_message
from amoeba.store.vocabulary import DeliveryEvent

if TYPE_CHECKING:
    from amoeba.config.user_config import UserConfig
    from amoeba.store.store import Transaction


def record_words(  # noqa: PLR0913 - the words, what they answer, and their record's
    transaction: Transaction,
    config: UserConfig,
    words: str,
    question: str | None,
    key: str,
    now: datetime,
) -> int:
    """The number of the record of ``words``, kept as long as any other."""
    expires_at = now + timedelta(days=config.said_keep_days)
    return record_page_words(
        transaction, words, question, key, now=now, expires_at=expires_at
    )


def send_words(
    transaction: Transaction, config: UserConfig, new: NewUserMessage, now: datetime
) -> str:
    """Store the message and its delivery to the one session; returns its id."""
    ttl = timedelta(hours=config.request_open_ttl_hours)
    message_id = insert_user_message(transaction, new, ttl=ttl, now=now)
    write_delivery(
        transaction,
        new.member_id,
        message_id,
        DeliveryEvent.SENT,
        now,
        session_id=new.session_id,
    )
    return message_id
