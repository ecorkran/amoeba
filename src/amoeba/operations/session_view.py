"""``session``: one session's own page (slice 382, D2, D4).

The row ``list sessions`` gives, the reports the session made, the user's recorded
words from its conversations, the messages the user wrote to it on the page (386), and
its checkout's questions and runs. It only reads, in
one transaction, and gives every caller the same document: any joined machine may read
any session, as with ``said``.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.list_sessions import SessionRow, session_rows
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.said_models import SAID_NOTICE, SaidRecordView
from amoeba.operations.session_models import (
    SESSION_LIST_LIMIT,
    EndedSession,
    SessionOutcome,
    SessionRejection,
    SessionReportLine,
    SessionRequest,
    SessionResult,
    Writing,
)
from amoeba.operations.session_work import CheckoutWork, checkout_work
from amoeba.operations.status_machines import differs_from_hub
from amoeba.operations.user_message_models import UserMessageView, user_message_view
from amoeba.store.programs import get_member_any
from amoeba.store.said import said_of_reported_conversations
from amoeba.store.session_reports import reports_of_session
from amoeba.store.store import Store, Transaction
from amoeba.store.user_messages import user_messages_of_session

#: One more than is shown: the extra row says that there are more.
_READ_LIMIT = SESSION_LIST_LIMIT + 1


def session(
    store: Store,
    document: object,
    config: UserConfig,
    clock: Callable[[], datetime],
    hub_door_version: int,
) -> SessionResult:
    """The session ``document`` names, running or ended.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = SessionRequest.model_validate(document)
    except ValidationError as error:
        return _rejected(
            hub_door_version, SessionRejection.MALFORMED, *validation_problems(error)
        )
    asked = request.session
    now = clock()
    stale_seconds = config.session_stale_seconds
    with store.read() as transaction:
        rows = session_rows(transaction, config, now, hub_door_version)
        # A whole id starts only with itself, so one test serves both forms.
        found = [row for row in rows if row.session_id.startswith(asked)]
        if len(found) > 1:
            return _rejected(
                hub_door_version,
                SessionRejection.AMBIGUOUS_SESSION,
                f"{len(found)} running sessions have an id that starts with {asked}; "
                "give more of it",
            )
        if found:
            (row,) = found
            messages = _messages(transaction, row.session_id, now, stale_seconds)
            return _page(transaction, messages, now, hub_door_version, row=row)
        # No report or message is of a short id, so one never finds an ended session.
        messages = _messages(transaction, asked, now, stale_seconds)
        ended = _ended_session(transaction, asked, messages)
        if ended is not None:
            return _page(transaction, messages, now, hub_door_version, ended=ended)
    return _rejected(
        hub_door_version,
        SessionRejection.NO_SUCH_SESSION,
        f"no session {asked} is running, and nothing of it is kept; "
        "a session that has ended is found by its whole id",
    )


def _rejected(
    hub_door_version: int, rejection: SessionRejection, *problems: str
) -> SessionResult:
    return SessionResult(
        outcome=SessionOutcome.REJECTED,
        rejection=rejection,
        problems=problems,
        hub_door_version=hub_door_version,
    )


def _messages(
    transaction: Transaction, session_id: str, now: datetime, stale_seconds: float
) -> tuple[UserMessageView, ...]:
    """The messages to the session, one more than is shown."""
    found = user_messages_of_session(
        transaction, session_id, _READ_LIMIT, now, stale_seconds
    )
    return tuple(user_message_view(transaction, each, now) for each in found)


def _page(
    transaction: Transaction,
    messages: tuple[UserMessageView, ...],
    now: datetime,
    hub_door_version: int,
    *,
    row: SessionRow | None = None,
    ended: EndedSession | None = None,
) -> SessionResult:
    """The page of a session with a ``row``, or of one that ``ended``."""
    shown = ended if row is None else row
    assert shown is not None
    session_id = shown.session_id
    reports = reports_of_session(transaction, session_id, _READ_LIMIT)
    lines = tuple(map(SessionReportLine.from_report, reports[:SESSION_LIST_LIMIT]))
    said = said_of_reported_conversations(transaction, session_id, now, _READ_LIMIT)
    words = tuple(map(SaidRecordView.from_record, said[:SESSION_LIST_LIMIT]))
    work = CheckoutWork() if row is None else checkout_work(transaction, row)
    kept = messages[:SESSION_LIST_LIMIT]
    agents_text = (
        any(report.line is not None for report in lines)
        or any(each.question or each.reply for each in kept)
        or work.questions
        or work.runs
    )
    return SessionResult(
        outcome=SessionOutcome.ENDED if row is None else SessionOutcome.SHOWN,
        hub_door_version=hub_door_version,
        session=row,
        ended=ended,
        reports=lines,
        reports_more=len(reports) > SESSION_LIST_LIMIT,
        words=words,
        words_more=len(said) > SESSION_LIST_LIMIT,
        messages=kept,
        messages_more=len(messages) > SESSION_LIST_LIMIT,
        writing=None if row is None else _writing(row, hub_door_version),
        questions=work.questions,
        questions_more=work.questions_more,
        runs=work.runs,
        runs_reported_at=work.runs_reported_at,
        runs_problem=work.runs_problem,
        notice=QUOTED_DATA_NOTICE if agents_text else None,
        said_notice=SAID_NOTICE if words or kept else None,
    )


def _writing(row: SessionRow, hub_door_version: int) -> Writing:
    if differs_from_hub(row.door_version, hub_door_version):
        return Writing.BEHIND
    if row.push_confirmed_at is None:
        return Writing.WHEN_IT_CHECKS
    return Writing.TOLD_AT_ONCE


def _ended_session(
    transaction: Transaction, session_id: str, messages: tuple[UserMessageView, ...]
) -> EndedSession | None:
    """What the newest kept report says of it, or for one that never reported the newest
    of its ``messages``; ``None`` when neither is kept."""
    newest = next(iter(reports_of_session(transaction, session_id, 1)), None)
    if newest is None:
        if not messages:
            return None
        return EndedSession(
            session_id=session_id,
            member_id=messages[0].member.id,
            member_name=messages[0].member.name,
            machine=messages[0].machine,
            last_reported_at=None,
        )
    member = get_member_any(transaction, newest.member_id)
    return EndedSession(
        session_id=newest.session_id,
        member_id=newest.member_id,
        member_name=None if member is None else member.name,
        machine=newest.machine,
        last_reported_at=newest.reported_at,
    )
