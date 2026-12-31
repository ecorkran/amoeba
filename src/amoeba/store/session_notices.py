"""Notices: what Amoeba itself tells one session about a question it asked (324, D7).

A notice is a ``messages`` row of the kind ``notice`` with one ``sent`` delivery that
names the session. It has no sender and takes no reply, and it ends by its age alone:
``prune_notices`` deletes it with its delivery. Request code never reads one.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

from amoeba.store import sql_notices
from amoeba.store.deliveries import write_delivery
from amoeba.store.messages import ROOT_DEPTH
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    text,
    vocabulary,
)
from amoeba.store.vocabulary import DeliveryEvent, NoticeEvent

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

#: The start of a notice's id. No id an agent chooses holds a colon.
_ID_PREFIX: Final = "case:"
#: ``notices_of_session`` without ``since``: every delivery has ``seq`` of 1 or more.
_FROM_THE_START: Final = 0


@dataclass(frozen=True)
class NewNotice:
    """What a notice says, and to whom."""

    case_id: int
    event: NoticeEvent
    member_id: str
    session_id: str
    #: The machine's name when written; not a reference.
    machine: str
    question: str
    #: The answer that was given; empty for an event with none.
    words: str


@dataclass(frozen=True)
class SessionNotice:
    """A stored notice."""

    message_id: str
    notice: NewNotice
    created_at: datetime


def notice_id(case_id: int, event: NoticeEvent) -> str:
    """The id of a case's notice: a case has one of each event at most."""
    return f"{_ID_PREFIX}{case_id}:{event.value}"


def write_notice(transaction: Transaction, new: NewNotice, now: datetime) -> str:
    """Store ``new`` and its delivery to the session; returns its id."""
    message_id = notice_id(new.case_id, new.event)
    stamp = encode_timestamp(now)
    transaction.execute(
        sql_notices.INSERT_NOTICE,
        (
            message_id,
            new.member_id,
            new.session_id,
            new.machine,
            ROOT_DEPTH,
            new.words,
            new.question,
            new.case_id,
            new.event.value,
            stamp,
            stamp,
            transaction.owner_for("messages"),
        ),
    )
    write_delivery(
        transaction,
        new.member_id,
        message_id,
        DeliveryEvent.SENT,
        now,
        session_id=new.session_id,
    )
    return message_id


def notices_of_session(
    transaction: Transaction, session_id: str, since: int | None
) -> tuple[SessionNotice, ...]:
    """The session's notices, newest first; with ``since``, those whose delivery has
    ``seq > since``."""
    after = _FROM_THE_START if since is None else since
    rows = transaction.execute(
        sql_notices.SELECT_NOTICES_OF_SESSION, (session_id, after)
    ).fetchall()
    return tuple(_notice(row) for row in rows)


def prune_notices(transaction: Transaction, cutoff: str) -> None:
    """Delete the notices from before ``cutoff``, an encoded timestamp, and their
    deliveries."""
    transaction.execute(sql_notices.DELETE_PRUNABLE_NOTICE_DELIVERIES, (cutoff,))
    transaction.execute(sql_notices.DELETE_PRUNABLE_NOTICES, (cutoff,))


def notices_due(transaction: Transaction, cutoff: str) -> bool:
    """Whether ``prune_notices`` has anything to delete; reads only."""
    row = transaction.execute(sql_notices.SELECT_NOTICES_DUE, (cutoff,)).fetchone()
    return integer(row[0], "notices due") == 1


def _notice(row: tuple[object, ...]) -> SessionNotice:
    return SessionNotice(
        message_id=text(row[0], "messages.message_id"),
        notice=NewNotice(
            case_id=integer(row[1], "messages.case_id"),
            event=vocabulary(row[2], NoticeEvent, "messages.notice_event"),
            member_id=text(row[3], "messages.to_member"),
            session_id=text(row[4], "messages.to_session"),
            machine=text(row[5], "messages.to_machine"),
            question=text(row[6], "messages.question"),
            words=text(row[7], "messages.body"),
        ),
        created_at=decode_timestamp(row[8], "messages.created_at"),
    )
