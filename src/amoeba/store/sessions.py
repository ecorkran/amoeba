"""Serving sessions: register, beat, prune, exit, and who is live (slice 241, D6).

Each serving ``amoeba-mcp`` keeps one row. A refresh (``operations.steps.session``)
prunes every member's stale rows and upserts its own in one write transaction, so the
table holds the live rows plus the rows of servers killed since the last refresh of
any server.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from amoeba.store import sql_sessions
from amoeba.store.errors import SessionOfAnotherMachineError
from amoeba.store.models import Session
from amoeba.store.programs import get_member
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_integer,
    optional_timestamp,
    text,
)
from amoeba.store.store import Transaction


def oldest_live_heartbeat(now: datetime, stale_seconds: float) -> str:
    """The ``LIVE_SESSION`` parameter: a heartbeat must be newer than this."""
    return encode_timestamp(now - timedelta(seconds=stale_seconds))


def upsert_session(transaction: Transaction, session: Session) -> None:
    """Insert ``session``, or set its ``heartbeat_at``, ``push_confirmed_at``,
    versions and client process.

    A row re-created after a prune carries ``session.started_at``, the caller's
    original start time.

    Raises:
        SessionOfAnotherMachineError: The id belongs to another machine; no column
            was changed.
    """
    confirmed = session.push_confirmed_at
    acting = transaction.acting("sessions")
    cursor = transaction.execute(
        sql_sessions.UPSERT_SESSION,
        (
            session.session_id,
            session.member_id,
            session.client,
            session.directory,
            encode_timestamp(session.started_at),
            encode_timestamp(session.heartbeat_at),
            None if confirmed is None else encode_timestamp(confirmed),
            session.client_version,
            session.door_version,
            session.client_process,
            acting.owner_id,
            acting.machine_id,
        ),
    )
    if cursor.rowcount != 1:
        raise SessionOfAnotherMachineError(
            f"session {session.session_id} belongs to another machine; "
            "its row was not changed"
        )


def delete_session(transaction: Transaction, session_id: str) -> None:
    """Remove the calling machine's row; an unknown id, or one that belongs to
    another machine, is a no-op."""
    transaction.execute(
        sql_sessions.DELETE_SESSION,
        (session_id, transaction.acting("sessions").machine_id),
    )


def get_session(transaction: Transaction, session_id: str) -> Session | None:
    """The row with this id, of any machine, or ``None``."""
    row = transaction.execute(sql_sessions.SELECT_SESSION, (session_id,)).fetchone()
    return None if row is None else _session(row)


def prune_stale_sessions(
    transaction: Transaction, now: datetime, stale_seconds: float
) -> None:
    """Delete every row, of any member, that is not ``LIVE_SESSION``."""
    transaction.execute(
        sql_sessions.PRUNE_STALE_SESSIONS,
        (oldest_live_heartbeat(now, stale_seconds),),
    )


def live_sessions(
    transaction: Transaction, now: datetime, stale_seconds: float
) -> tuple[Session, ...]:
    """Every fresh row, oldest ``started_at`` first, then by ``session_id``."""
    rows = transaction.execute(
        sql_sessions.SELECT_LIVE_SESSIONS,
        (oldest_live_heartbeat(now, stale_seconds),),
    ).fetchall()
    return tuple(_session(row) for row in rows)


def live_session(
    transaction: Transaction, now: datetime, stale_seconds: float, session_id: str
) -> Session | None:
    """The fresh session with this id, on whichever machine it is (386 D6)."""
    row = transaction.execute(
        sql_sessions.SELECT_LIVE_SESSION,
        (oldest_live_heartbeat(now, stale_seconds), session_id),
    ).fetchone()
    return None if row is None else _session(row)


def live_own_session(
    transaction: Transaction, now: datetime, stale_seconds: float, session_id: str
) -> Session | None:
    """The acting machine's fresh session with this id (slice 381, D1)."""
    return _live_one(
        transaction,
        sql_sessions.SELECT_LIVE_OWN_SESSION,
        oldest_live_heartbeat(now, stale_seconds),
        session_id,
    )


def live_session_of_client(
    transaction: Transaction, now: datetime, stale_seconds: float, client_process: int
) -> Session | None:
    """The acting machine's fresh session started by this client process, the newest
    when there are two (slice 381, D2)."""
    return _live_one(
        transaction,
        sql_sessions.SELECT_LIVE_SESSION_OF_CLIENT,
        oldest_live_heartbeat(now, stale_seconds),
        client_process,
    )


def _live_one(
    transaction: Transaction, statement: str, oldest: str, key: str | int
) -> Session | None:
    machine_id = transaction.acting("sessions").machine_id
    row = transaction.execute(statement, (oldest, machine_id, key)).fetchone()
    return None if row is None else _session(row)


def session_machine_names(transaction: Transaction) -> dict[str, str]:
    """The name of the machine each session row belongs to, by session id."""
    return {
        text(row[0], "sessions.session_id"): text(row[1], "machines.name")
        for row in transaction.execute(sql_sessions.SELECT_SESSION_MACHINES)
    }


def session_machine_id(transaction: Transaction, session_id: str) -> int | None:
    """The machine the session's row belongs to; ``None`` when there is no row."""
    row = transaction.execute(
        sql_sessions.SELECT_SESSION_MACHINE_ID, (session_id,)
    ).fetchone()
    return None if row is None else integer(row[0], "sessions.machine_id")


def live_member_ids(
    transaction: Transaction, now: datetime, stale_seconds: float, door_version: int
) -> frozenset[str]:
    """Active members with a fresh, push-confirmed session on ``door_version``, the
    version the hub serves: the liveness rule 244 wakes by (a session on another
    version cannot take a wake, 263 D6).

    A removed member's server keeps beating (D3); ``get_member`` skips it, so "a
    removed member is not a member" stays written once (``sql.ACTIVE_MEMBER``).
    """
    rows = transaction.execute(
        sql_sessions.SELECT_LIVE_MEMBER_IDS,
        (oldest_live_heartbeat(now, stale_seconds), door_version),
    ).fetchall()
    member_ids = (text(row[0], "sessions.member_id") for row in rows)
    return frozenset(
        member_id
        for member_id in member_ids
        if get_member(transaction, member_id) is not None
    )


def _session(row: tuple[object, ...]) -> Session:
    return Session(
        session_id=text(row[0], "sessions.session_id"),
        member_id=text(row[1], "sessions.member_id"),
        client=text(row[2], "sessions.client"),
        directory=text(row[3], "sessions.directory"),
        started_at=decode_timestamp(row[4], "sessions.started_at"),
        heartbeat_at=decode_timestamp(row[5], "sessions.heartbeat_at"),
        push_confirmed_at=optional_timestamp(row[6], "sessions.push_confirmed_at"),
        client_version=text(row[7], "sessions.client_version"),
        door_version=integer(row[8], "sessions.door_version"),
        client_process=optional_integer(row[9], "sessions.client_process"),
    )
