"""The user's words to one session, from Amoeba's page: what ``write_to_session`` (slice
386) and ``give_mandate`` (slice 325, D3) share."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.status_machines import differs_from_hub
from amoeba.operations.sweep_times import sweep_times
from amoeba.operations.user_message_models import WriteToSessionRejection
from amoeba.operations.user_words import record_words, send_words
from amoeba.store.case_ends import close_cases
from amoeba.store.case_sessions import conversation_of, session_in
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.models import Session
from amoeba.store.programs import get_member
from amoeba.store.said import get_said
from amoeba.store.sessions import live_session, session_machine_names
from amoeba.store.store import Transaction
from amoeba.store.user_messages import NewUserMessage, UserMessage, user_message
from amoeba.store.vocabulary import Door


@dataclass(frozen=True)
class SessionRefused:
    """Why nothing is sent."""

    code: WriteToSessionRejection
    problem: str


def session_to_write_to(
    transaction: Transaction,
    session_id: str,
    now: datetime,
    stale_seconds: float,
    door_version: int,
) -> Session | SessionRefused:
    """The live session with this id, which would read what is sent to it."""
    session = live_session(transaction, now, stale_seconds, session_id)
    if session is None or get_member(transaction, session.member_id) is None:
        return SessionRefused(
            WriteToSessionRejection.NO_SUCH_SESSION,
            f"no running session has the id {session_id}: it has ended",
        )
    if differs_from_hub(session.door_version, door_version):
        return SessionRefused(
            WriteToSessionRejection.SESSION_BEHIND,
            "the session runs another version of Amoeba, so it would never read this: "
            "upgrade that machine and restart the session",
        )
    return session


def send_to_session(  # noqa: PLR0913 - the words, what they answer, and their key
    transaction: Transaction,
    config: UserConfig,
    session: Session,
    words: str,
    question: str | None,
    key: str,
    now: datetime,
) -> UserMessage:
    """Record the words and send them to the session; the stored message."""
    new = NewUserMessage(
        said_id=record_words(transaction, config, words, question, key, now),
        key=key,
        member_id=session.member_id,
        session_id=session.session_id,
        machine=session_machine_names(transaction)[session.session_id],
        text=words,
        question=question,
    )
    message_id = send_words(transaction, config, new, now)
    stored = user_message(transaction, message_id, now, config.session_stale_seconds)
    if stored is None:
        raise AssertionError(f"{message_id} was just stored")
    return stored


def close_answered(
    transaction: Transaction, config: UserConfig, sent: UserMessage, now: datetime
) -> None:
    """Close what waits on the user in the session with the record they just made, as
    words typed there do (324, D6)."""
    # First, so a case that waited too long is closed as aged, not by these words.
    sweep_cases(transaction, now, sweep_times(config))
    conversation = conversation_of(transaction, sent.session_id)
    # A conversation that is open in two windows has its cases in the newer one.
    if conversation is None or session_in(transaction, conversation) != sent.session_id:
        return
    record = get_said(transaction, sent.said_id, now)
    if record is None:
        raise AssertionError(f"record {sent.said_id} was just made")
    close_cases(transaction, record, conversation, now, door=Door.PAGE)
