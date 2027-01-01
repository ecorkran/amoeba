"""Which session a case belongs to (slice 324, D2).

One rule, in both directions: a session's conversation is the one its newest report
with a conversation names, and a case belongs to the session whose conversation is the
case's. The newest report that names a conversation finds the candidate only: after
``/clear`` a session's older reports still name the conversation before it, and what is
told there would reach an agent that knows nothing of the question.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_said, sql_session_reports
from amoeba.store.programs import get_member
from amoeba.store.row_values import optional_text, text
from amoeba.store.sessions import live_session

if TYPE_CHECKING:
    from amoeba.store.models import Session
    from amoeba.store.said import SaidRecord
    from amoeba.store.store import Transaction


def conversation_of(transaction: Transaction, session_id: str) -> str | None:
    """The conversation the session is in; ``None`` when no report of its names one."""
    row = transaction.execute(
        sql_session_reports.SELECT_CONVERSATION_OF_SESSION, (session_id,)
    ).fetchone()
    return None if row is None else text(row[0], "session_reports.conversation_id")


def session_in(transaction: Transaction, conversation_id: str) -> str | None:
    """The session that is in the conversation now, live or not; ``None`` when none
    is."""
    row = transaction.execute(
        sql_session_reports.SELECT_SESSION_NAMING, (conversation_id,)
    ).fetchone()
    session_id = optional_text(row[0], "session_reports.session_id")
    if (
        session_id is None
        or conversation_of(transaction, session_id) != conversation_id
    ):
        return None
    return session_id


def conversation_told(transaction: Transaction, record: SaidRecord) -> str | None:
    """The conversation the user said this in: they typed it there, or on the page as an
    answer to a case of it or as a message to the session that is in it. ``None`` for
    words on the page that were written to no session, or to one whose conversation is
    not known."""
    if record.session_id is not None:
        return record.session_id
    case = transaction.execute(
        sql_said.SELECT_CONVERSATION_ANSWERED, (record.id,)
    ).fetchone()
    if case is not None:
        return text(case[0], "cases.conversation_id")
    sent = transaction.execute(
        sql_said.SELECT_SESSION_WRITTEN_TO, (record.id,)
    ).fetchone()
    if sent is None:
        return None
    return conversation_of(transaction, text(sent[0], "messages.to_session"))


def live_session_of(
    transaction: Transaction,
    conversation_id: str,
    now: datetime,
    stale_seconds: float,
) -> Session | None:
    """The live session that is in the conversation now, on whichever machine. A
    removed member's session keeps beating and is none, as in every list."""
    session_id = session_in(transaction, conversation_id)
    if session_id is None:
        return None
    session = live_session(transaction, now, stale_seconds, session_id)
    if session is None or get_member(transaction, session.member_id) is None:
        return None
    return session
