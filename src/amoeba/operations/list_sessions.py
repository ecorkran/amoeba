"""``list sessions``: every live session on the store, of every active member (380 D7).

The page's second read, and the CLI's and the tool's: the same document for every
caller. A row is ``status``'s session entry plus the session's id and its member,
and the programs the member is in. Directories are whole: nothing here knows which
machine is calling.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from enum import StrEnum
from typing import Final

from amoeba.config.user_config import UserConfig
from amoeba.operations.session_report_view import ReportView
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.status_models import SessionEntry
from amoeba.operations.status_sessions import session_entry
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_member
from amoeba.store.session_reports import newest_reports
from amoeba.store.sessions import live_sessions, session_machine_names
from amoeba.store.store import Store, Transaction


class BoardState(StrEnum):
    """Where a session stands on the board: its newest report's state, with a
    ``working`` one past the silent limit and no report as states of their own."""

    WAITING = "waiting"
    WORKING = "working"
    SILENT = "silent"
    IDLE = "idle"
    NO_REPORT = "no_report"


#: The order of the board and of ``list sessions`` (382 D6). The page has the same list
#: in ``page/src/board/layout.ts``.
BOARD_STATE_ORDER: Final = (
    BoardState.WAITING,
    BoardState.WORKING,
    BoardState.SILENT,
    BoardState.IDLE,
    BoardState.NO_REPORT,
)
#: Stands for the report's time where it does not order the rows.
_NO_TIME: Final = datetime.min.replace(tzinfo=UTC)


class SessionRow(SessionEntry):
    """One live session: ``status``'s entry, and who it serves."""

    #: The id 382 links a session by.
    session_id: str
    member_id: str
    member_name: str
    #: Every program the member is in, sorted.
    programs: tuple[str, ...]


class SessionsView(FrozenModel):
    """``list sessions``, in the board's order (:func:`board_key`)."""

    #: For the table's behind and ahead marks, as in ``list machines``.
    hub_door_version: int
    sessions: tuple[SessionRow, ...]


def list_sessions(
    store: Store,
    config: UserConfig,
    clock: Callable[[], datetime],
    hub_door_version: int,
) -> SessionsView:
    """The live sessions of active members, in one read.

    ``live_sessions`` keeps a removed member's session (its server keeps beating); a
    session whose member ``get_member`` no longer finds is left out here.

    Raises:
        StoreError: The store cannot be used.
    """
    now = clock()
    with store.read() as transaction:
        rows = session_rows(transaction, config, now, hub_door_version)
    return SessionsView(hub_door_version=hub_door_version, sessions=rows)


def session_rows(
    transaction: Transaction, config: UserConfig, now: datetime, hub_door_version: int
) -> tuple[SessionRow, ...]:
    """The rows of ``list sessions``, in the board's order; ``session`` finds its one
    among them (382)."""
    sessions = live_sessions(transaction, now, config.session_stale_seconds)
    machines = session_machine_names(transaction)
    reports = newest_reports(transaction, (each.session_id for each in sessions))
    rows: list[SessionRow] = []
    for session in sessions:
        member = get_member(transaction, session.member_id)
        if member is None:
            continue
        entry = session_entry(
            session,
            machines[session.session_id],
            hub_door_version,
            reports.get(session.session_id),
            now=now,
            silent_seconds=config.session_silent_seconds,
        )
        rows.append(
            SessionRow(
                **entry.model_dump(),
                session_id=session.session_id,
                member_id=member.project_id,
                member_name=member.name,
                programs=programs_of(transaction, member.project_id),
            )
        )
    return tuple(sorted(rows, key=board_key))


def board_state(report: ReportView | None) -> BoardState:
    if report is None:
        return BoardState.NO_REPORT
    return BoardState.SILENT if report.silent else BoardState(report.state.value)


def board_key(row: SessionRow) -> tuple[int, datetime, str, datetime, str]:
    """By state. Among the waiting, the one whose newest report is oldest first: it has
    waited longest. In every other state by member and then start, so that a card does
    not move at each report."""
    state = board_state(row.report)
    waiting_since = _NO_TIME
    if row.report is not None and state is BoardState.WAITING:
        waiting_since = row.report.reported_at
    place = BOARD_STATE_ORDER.index(state)
    return (place, waiting_since, row.member_name, row.started_at, row.session_id)
