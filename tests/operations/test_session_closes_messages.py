"""The user's open messages when their session's row goes (386, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store.message_support import NOW
from store.user_message_support import write_message

from amoeba.operations.message_sweep import sweep_messages
from amoeba.operations.steps.session import write_behind_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import UserMessageState
from operations.message_support import RECIPIENT, STRANGER, THIRD, open_message_store
from operations.session_steps_rig import (
    CONFIG,
    SESSION_ID,
    STALE,
    end_session,
    run_tick,
    seed_row,
)

OTHER = "b" * 32
SOON = NOW + timedelta(seconds=1)
OPEN = UserMessageState.OPEN.value
UNDELIVERED = UserMessageState.UNDELIVERED.value


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


def _write(store: Store, *sessions: str) -> None:
    """One open message to each session of the member."""
    with store.write() as transaction:
        for session_id in sessions:
            write_message(
                transaction,
                f"to {session_id}",
                session_id=session_id,
                member_id=RECIPIENT,
            )


def _states(store: Store) -> dict[str, tuple[object, object]]:
    """The stored state of each session's message, and when it got it."""
    with store.read() as transaction:
        rows = transaction.execute(
            "SELECT to_session, state, state_changed_at FROM messages"
        ).fetchall()
        assert transaction.execute("SELECT COUNT(*) FROM deliveries").fetchone() == (0,)
    return {str(row[0]): (row[1], row[2]) for row in rows}


def _at(state: str, when: datetime) -> tuple[str, str]:
    return state, when.isoformat()


def test_the_exit_call_closes_its_own_sessions_messages_only(store: Store) -> None:
    run_tick(store)
    run_tick(store, session_id=OTHER)
    _write(store, SESSION_ID, OTHER)

    end_session(store)

    assert _states(store) == {
        SESSION_ID: _at(UNDELIVERED, NOW),
        OTHER: _at(OPEN, NOW),
    }


def test_a_tick_that_finds_no_member_closes_its_sessions_messages(store: Store) -> None:
    run_tick(store)
    run_tick(store, session_id=OTHER)
    _write(store, SESSION_ID, OTHER)

    run_tick(store, SOON, project_id=STRANGER)

    assert _states(store) == {
        SESSION_ID: _at(UNDELIVERED, SOON),
        OTHER: _at(OPEN, NOW),
    }


def test_a_session_that_moves_to_another_member_closes_the_old_members_messages(
    store: Store,
) -> None:
    run_tick(store)
    run_tick(store, session_id=OTHER)
    _write(store, SESSION_ID, OTHER)

    run_tick(store, SOON, project_id=THIRD)

    assert _states(store) == {
        SESSION_ID: _at(UNDELIVERED, SOON),
        OTHER: _at(OPEN, NOW),
    }


def test_a_refresh_that_prunes_another_session_closes_that_ones_messages(
    store: Store,
) -> None:
    run_tick(store, session_id=OTHER)
    _write(store, SESSION_ID, OTHER)

    run_tick(store, NOW + STALE)

    assert _states(store) == {
        SESSION_ID: _at(OPEN, NOW),
        OTHER: _at(UNDELIVERED, NOW + STALE),
    }


def test_a_session_that_wakes_and_ticks_first_keeps_its_message_open(
    store: Store,
) -> None:
    run_tick(store)
    _write(store, SESSION_ID)
    woken = NOW + 10 * STALE

    run_tick(store, woken)
    assert sweep_messages(store, CONFIG, woken) is None

    assert _states(store) == {SESSION_ID: _at(OPEN, NOW)}


def test_another_commands_sweep_first_closes_it_and_a_tick_does_not_open_it(
    store: Store,
) -> None:
    run_tick(store)
    _write(store, SESSION_ID)
    woken = NOW + 10 * STALE

    assert sweep_messages(store, CONFIG, woken) is None
    run_tick(store, woken + timedelta(seconds=1))

    assert _states(store) == {SESSION_ID: _at(UNDELIVERED, woken)}


def test_a_session_found_behind_has_its_messages_closed_though_its_row_stays(
    store: Store,
) -> None:
    run_tick(store)
    run_tick(store, session_id=OTHER)
    _write(store, SESSION_ID, OTHER)

    with store.write() as transaction:
        write_behind_session(
            transaction,
            SOON,
            RECIPIENT,
            SESSION_ID,
            "claude-code",
            "/work",
            "0.9.0",
            1,
        )

    assert _states(store) == {
        SESSION_ID: _at(UNDELIVERED, SOON),
        OTHER: _at(OPEN, NOW),
    }


def test_a_tick_that_writes_nothing_closes_nothing(store: Store) -> None:
    run_tick(store)
    seed_row(store, NOW, session_id=OTHER, member_id=THIRD)
    _write(store, OTHER)

    run_tick(store, SOON)

    assert _states(store) == {OTHER: _at(OPEN, NOW)}
