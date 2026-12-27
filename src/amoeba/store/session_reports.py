"""What each session says it is doing (slice 381, D1, D4, D9).

A report is written once and never changed; a session's state is its newest one. The
rows outlive the session as history and end by age: ``prune_reports`` deletes those
older than the retention, all but the newest of a session that still has its row.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_session_reports
from amoeba.store.machines import acting_machine_name
from amoeba.store.models import SessionReport
from amoeba.store.programs import get_member
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_integer,
    optional_text,
    text,
)
from amoeba.store.sessions import live_sessions
from amoeba.store.vocabulary import ReportSource, SessionState

if TYPE_CHECKING:
    from amoeba.store.models import Session
    from amoeba.store.store import Transaction


def add_report(
    transaction: Transaction,
    session: Session,
    *,
    state: SessionState,
    line: str | None,
    source: ReportSource,
    hook_order: int | None,
    conversation_id: str | None,
    now: datetime,
) -> None:
    """Add a report of ``session``, a row of the acting machine's."""
    # Asked for first, so a store with no acting machine names this table.
    owner_id = transaction.acting("session_reports").owner_id
    transaction.execute(
        sql_session_reports.INSERT_REPORT,
        (
            session.session_id,
            session.member_id,
            acting_machine_name(transaction),
            state.value,
            line,
            source.value,
            encode_timestamp(now),
            hook_order,
            conversation_id,
            owner_id,
        ),
    )


def newest_reports(
    transaction: Transaction, session_ids: Iterable[str]
) -> dict[str, SessionReport]:
    """The newest report of each given session; one that never reported is left out."""
    found: dict[str, SessionReport] = {}
    for session_id in session_ids:
        row = transaction.execute(
            sql_session_reports.SELECT_NEWEST_REPORT, (session_id,)
        ).fetchone()
        if row is not None:
            found[session_id] = _report(row)
    return found


def waiting_live_sessions(
    transaction: Transaction, now: datetime, stale_seconds: float
) -> tuple[tuple[Session, SessionReport], ...]:
    """The live sessions whose newest report is ``waiting``, each with that report
    (383 D1). A removed member's session keeps beating and is left out, as
    ``list sessions`` leaves it out."""
    sessions = live_sessions(transaction, now, stale_seconds)
    newest = newest_reports(transaction, (each.session_id for each in sessions))
    return tuple(
        (session, newest[session.session_id])
        for session in sessions
        if session.session_id in newest
        and newest[session.session_id].state is SessionState.WAITING
        and get_member(transaction, session.member_id) is not None
    )


def reports_of_session(
    transaction: Transaction, session_id: str, limit: int
) -> tuple[SessionReport, ...]:
    """The session's kept reports, newest first, at most ``limit``: a caller that must
    know whether there are more asks for one more than it shows."""
    rows = transaction.execute(
        sql_session_reports.SELECT_REPORTS_OF_SESSION, (session_id, limit)
    ).fetchall()
    return tuple(_report(row) for row in rows)


def get_report(transaction: Transaction, report_id: int) -> SessionReport | None:
    row = transaction.execute(
        sql_session_reports.SELECT_REPORT, (report_id,)
    ).fetchone()
    return None if row is None else _report(row)


def highest_hook_order(transaction: Transaction, session_id: str) -> int | None:
    """The highest ``hook_order`` the session has; ``None`` when no hook reported."""
    row = transaction.execute(
        sql_session_reports.SELECT_HIGHEST_HOOK_ORDER, (session_id,)
    ).fetchone()
    return optional_integer(row[0], "session_reports.hook_order")


def prune_reports(transaction: Transaction, cutoff: str) -> None:
    """Delete the reports from before ``cutoff`` that are no session's state."""
    transaction.execute(sql_session_reports.DELETE_OLD_REPORTS, (cutoff,))


def reports_due(transaction: Transaction, cutoff: str) -> bool:
    """Whether ``prune_reports`` has anything to delete; reads only."""
    row = transaction.execute(
        sql_session_reports.SELECT_REPORTS_DUE, (cutoff,)
    ).fetchone()
    return integer(row[0], "reports due") == 1


def _report(row: tuple[object, ...]) -> SessionReport:
    return SessionReport(
        report_id=integer(row[0], "session_reports.report_id"),
        session_id=text(row[1], "session_reports.session_id"),
        member_id=text(row[2], "session_reports.member_id"),
        machine=text(row[3], "session_reports.machine"),
        state=SessionState(text(row[4], "session_reports.state")),
        line=optional_text(row[5], "session_reports.line"),
        source=ReportSource(text(row[6], "session_reports.source")),
        reported_at=decode_timestamp(row[7], "session_reports.reported_at"),
        hook_order=optional_integer(row[8], "session_reports.hook_order"),
        conversation_id=optional_text(row[9], "session_reports.conversation_id"),
    )
