"""``list sessions``: every live session on the store, of every active member (380 D7).

The page's second read, and the CLI's and the tool's: the same document for every
caller. A row is ``status``'s session entry plus the session's id and its member,
and the programs the member is in. Directories are whole: nothing here knows which
machine is calling.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.status_models import SessionEntry
from amoeba.operations.status_sessions import session_entry
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_member
from amoeba.store.session_reports import newest_reports
from amoeba.store.sessions import live_sessions, session_machine_names
from amoeba.store.store import Store, Transaction


class SessionRow(SessionEntry):
    """One live session: ``status``'s entry, and who it serves."""

    #: The id 382 links a session by.
    session_id: str
    member_id: str
    member_name: str
    #: Every program the member is in, sorted.
    programs: tuple[str, ...]


class SessionsView(FrozenModel):
    """``list sessions``: oldest ``started_at`` first."""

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
    """The rows of ``list sessions``; ``session`` finds its one among them (382)."""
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
    return tuple(rows)
