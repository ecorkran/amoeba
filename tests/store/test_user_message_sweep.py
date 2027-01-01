"""The sweep of the user's messages: closed, expired, then pruned (386, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.deliveries import write_delivery
from amoeba.store.message_sweep import sweep, sweep_due
from amoeba.store.said import delete_expired_said, get_said
from amoeba.store.store import Store
from amoeba.store.user_messages import user_message
from amoeba.store.vocabulary import DeliveryEvent, UserMessageState
from store.message_support import (
    ADDRESSEE,
    NOW,
    SENDER,
    TTL,
    count,
    seed_members,
    send_request,
)
from store.sweep_support import TIMES
from store.user_message_support import (
    KEPT,
    QUESTION,
    SESSION,
    STALE,
    STALE_SECONDS,
    beat,
    end_message,
    read_message,
    write_message,
)

RETENTION_DAYS = 30
SOON = NOW + timedelta(seconds=1)
PAST_TTL = NOW + TTL
LONG_AFTER = NOW + timedelta(days=RETENTION_DAYS + 1)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
        yield opened


def _write(store: Store, *, live_at: datetime | None) -> str:
    """An open message with its delivery; its session's row beats at ``live_at``."""
    with store.write() as transaction:
        if live_at is not None:
            beat(transaction, now=live_at)
        message_id = write_message(transaction)
        write_delivery(
            transaction,
            ADDRESSEE,
            message_id,
            DeliveryEvent.SENT,
            NOW,
            session_id=SESSION,
        )
    return message_id


def _sweep(store: Store, when: datetime) -> None:
    with store.write() as transaction:
        sweep(transaction, when, RETENTION_DAYS, TIMES)


def _due(store: Store, when: datetime) -> bool:
    with store.read() as transaction:
        return sweep_due(transaction, when, RETENTION_DAYS, TIMES)


def _state(store: Store, message_id: str) -> tuple[UserMessageState, datetime]:
    """What is stored, not what a read works out."""
    with store.read() as transaction:
        message = read_message(transaction, message_id)
    return message.state, message.state_changed_at


def _deliveries(store: Store) -> list[tuple[object, ...]]:
    with store.read() as transaction:
        return transaction.execute(
            "SELECT member_id, session_id, event FROM deliveries ORDER BY seq"
        ).fetchall()


def test_past_its_expiry_with_its_session_live_it_expires_and_the_session_is_told(
    store: Store,
) -> None:
    message_id = _write(store, live_at=PAST_TTL)

    _sweep(store, PAST_TTL)
    _sweep(store, PAST_TTL)

    assert _state(store, message_id) == (UserMessageState.EXPIRED, PAST_TTL)
    assert _deliveries(store) == [
        (ADDRESSEE, SESSION, "sent"),
        (ADDRESSEE, SESSION, "expired"),
    ]


@pytest.mark.parametrize("live_at", [None, PAST_TTL - STALE])
def test_past_its_expiry_with_its_session_ended_it_is_undelivered_and_nobody_is_told(
    store: Store, live_at: datetime | None
) -> None:
    message_id = _write(store, live_at=live_at)

    _sweep(store, PAST_TTL)

    assert _state(store, message_id) == (UserMessageState.UNDELIVERED, PAST_TTL)
    assert _deliveries(store) == [(ADDRESSEE, SESSION, "sent")]


def test_a_session_that_serves_another_member_now_is_not_the_messages(
    store: Store,
) -> None:
    message_id = _write(store, live_at=None)
    with store.write() as transaction:
        beat(transaction, member_id=SENDER, now=SOON)

    _sweep(store, SOON)

    assert _state(store, message_id) == (UserMessageState.UNDELIVERED, SOON)


def test_an_open_message_of_a_live_session_is_left_open(store: Store) -> None:
    message_id = _write(store, live_at=NOW)

    _sweep(store, SOON)

    assert _state(store, message_id) == (UserMessageState.OPEN, NOW)


def test_an_undelivered_message_is_kept_after_the_record_of_its_words_is_gone(
    store: Store,
) -> None:
    message_id = _write(store, live_at=None)
    _sweep(store, SOON)
    later = LONG_AFTER + KEPT
    with store.write() as transaction:
        delete_expired_said(transaction, later)

    _sweep(store, later)

    with store.read() as transaction:
        message = read_message(transaction, message_id)
        record = get_said(transaction, message.said_id, later)
    assert record is None
    assert message.state is UserMessageState.UNDELIVERED
    assert (message.text, message.question) == ("Friday", QUESTION)


@pytest.mark.parametrize("state", sorted(UserMessageState.final()))
def test_a_final_message_is_pruned_with_its_deliveries_and_a_young_one_kept(
    store: Store, state: UserMessageState
) -> None:
    message_id = _write(store, live_at=NOW)
    with store.write() as transaction:
        end_message(transaction, message_id, state)
    _sweep(store, NOW + timedelta(days=RETENTION_DAYS))
    kept = _state(store, message_id)

    _sweep(store, LONG_AFTER)

    assert kept == (state, NOW)
    with store.read() as transaction:
        assert user_message(transaction, message_id, LONG_AFTER, STALE_SECONDS) is None
        assert count(transaction, "deliveries") == 0


def test_the_sweep_of_the_users_messages_leaves_requests_alone(store: Store) -> None:
    with store.write() as transaction:
        send_request(transaction, "ask")

    _sweep(store, SOON)

    with store.read() as transaction:
        rows = transaction.execute("SELECT state, state_changed_at FROM messages")
        assert [row[0] for row in rows] == ["open"]


def test_the_sweep_is_due_for_an_ended_session_alone(store: Store) -> None:
    _write(store, live_at=NOW)

    assert not _due(store, NOW + STALE - timedelta(seconds=1))
    assert _due(store, NOW + STALE)


def test_the_sweep_is_due_for_an_expiry_alone(store: Store) -> None:
    _write(store, live_at=PAST_TTL)

    assert not _due(store, PAST_TTL - timedelta(seconds=1))
    assert _due(store, PAST_TTL)


@pytest.mark.parametrize("state", sorted(UserMessageState.ended()))
def test_the_sweep_is_due_for_a_prune_alone_and_never_for_an_undelivered_one(
    store: Store, state: UserMessageState
) -> None:
    message_id = _write(store, live_at=NOW)
    with store.write() as transaction:
        end_message(transaction, message_id, state)

    assert not _due(store, NOW + timedelta(days=RETENTION_DAYS))
    assert _due(store, LONG_AFTER) is (state in UserMessageState.final())
