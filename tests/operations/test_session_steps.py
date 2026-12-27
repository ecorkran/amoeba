"""The session_tick step: the row and the due rule (slice 263, D2, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.message_support import NOW
from store.user_message_support import write_message

from amoeba.operations.steps.dispatch import StepDocumentError, StepEdges, run_step
from amoeba.store.deliveries import write_delivery
from amoeba.store.store import Store
from amoeba.store.vocabulary import DeliveryEvent, MessageKind
from amoeba.wire.times import DOOR_VERSION
from operations.message_support import (
    RECIPIENT,
    RECIPIENT_NAME,
    THIRD,
    open_message_store,
)
from operations.session_steps_rig import (
    CLIENT_VERSION,
    CONFIG,
    HEARTBEAT,
    SESSION_ID,
    STALE,
    request_to,
    row_of,
    run_tick,
    seed_row,
)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


def test_a_first_tick_writes_the_row_with_the_hubs_time_and_versions(
    store: Store,
) -> None:
    reply = run_tick(store)

    row = row_of(store)
    assert row is not None
    assert (row.member_id, row.started_at, row.heartbeat_at) == (RECIPIENT, NOW, NOW)
    assert (row.client_version, row.door_version) == (CLIENT_VERSION, DOOR_VERSION)
    assert (reply.member_id, reply.member_name) == (RECIPIENT, RECIPIENT_NAME)
    assert reply.notify_poll_seconds == CONFIG.notify_poll_seconds


def test_a_tick_with_nothing_due_changes_no_row_of(store: Store) -> None:
    run_tick(store)

    run_tick(store, NOW + HEARTBEAT - timedelta(seconds=1))

    row = row_of(store)
    assert row is not None
    assert row.heartbeat_at == NOW


def test_a_tick_refreshes_the_row_when_its_heartbeat_is_that_old(store: Store) -> None:
    run_tick(store)

    later = NOW + HEARTBEAT
    run_tick(store, later)

    row = row_of(store)
    assert row is not None
    assert (row.started_at, row.heartbeat_at) == (NOW, later)


def test_a_changed_member_makes_the_tick_write_the_row_again(store: Store) -> None:
    run_tick(store)

    run_tick(store, NOW + timedelta(seconds=1), project_id=THIRD)

    row = row_of(store)
    assert row is not None
    assert (row.member_id, row.heartbeat_at) == (THIRD, NOW + timedelta(seconds=1))


def test_a_new_push_confirmation_makes_the_tick_write_and_stays(store: Store) -> None:
    run_tick(store)
    confirmed = NOW + timedelta(seconds=1)

    run_tick(store, confirmed, push_confirmed=True)
    run_tick(store, confirmed + timedelta(seconds=1), push_confirmed=True)

    row = row_of(store)
    assert row is not None
    assert (row.push_confirmed_at, row.heartbeat_at) == (confirmed, confirmed)


def test_a_refresh_deletes_the_stale_rows_of_other_members(store: Store) -> None:
    seed_row(store, NOW - STALE - timedelta(seconds=1), session_id="b" * 32)
    seed_row(store, NOW - timedelta(seconds=5), session_id="c" * 32, member_id=THIRD)

    run_tick(store)

    assert row_of(store, "b" * 32) is None
    assert row_of(store, "c" * 32) is not None
    assert row_of(store) is not None


def test_a_client_clock_an_hour_ahead_changes_nothing_stored(store: Store) -> None:
    document = {
        "here": {"project_id": RECIPIENT},
        "session_id": SESSION_ID,
        "client": "claude-code",
        "directory": "/work",
        "client_version": CLIENT_VERSION,
        "last_seen": None,
        "push_confirmed": False,
        "client_process": None,
        "client_time": (NOW + timedelta(hours=1)).isoformat(),
    }
    with pytest.raises(StepDocumentError, match="client_time"):
        run_step(
            "session_tick", store, document, StepEdges(lambda: NOW, lambda: CONFIG)
        )
    run_tick(store)

    row = row_of(store)
    assert row is not None
    assert row.heartbeat_at == NOW


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("client", "has/slash"),
        ("client", ""),
        ("directory", ""),
        ("directory", "/work\nsecond line"),
        ("directory", "/" + "d" * 5000),
    ],
)
def test_a_tick_with_a_bad_client_or_directory_is_refused_and_writes_nothing(
    store: Store, field: str, value: str
) -> None:
    document = {
        "here": {"project_id": RECIPIENT},
        "session_id": SESSION_ID,
        "client": "claude-code",
        "directory": "/work",
        "client_version": CLIENT_VERSION,
        "last_seen": None,
        "push_confirmed": False,
        "client_process": None,
        field: value,
    }

    with pytest.raises(StepDocumentError, match=field):
        run_step(
            "session_tick", store, document, StepEdges(lambda: NOW, lambda: CONFIG)
        )

    assert row_of(store) is None


def test_a_tick_stores_the_client_process_and_a_changed_one_before_the_heartbeat(
    store: Store,
) -> None:
    run_tick(store, client_process=4242)
    first = row_of(store)
    soon = NOW + timedelta(seconds=1)
    assert soon - NOW < HEARTBEAT

    run_tick(store, soon, client_process=4242)
    unchanged = row_of(store)
    run_tick(store, soon, client_process=5353)
    changed = row_of(store)

    assert first is not None and first.client_process == 4242
    assert unchanged == first
    assert changed is not None
    assert (changed.client_process, changed.heartbeat_at) == (5353, soon)


@pytest.mark.parametrize("value", [0, -1, 2**31, "a number", 1.5])
def test_a_tick_with_a_client_process_that_is_no_process_id_is_refused(
    store: Store, value: object
) -> None:
    with pytest.raises(StepDocumentError, match="client_process"):
        run_tick(store, client_process=value)  # pyright: ignore[reportArgumentType]

    assert row_of(store) is None


def test_a_message_to_one_session_is_in_that_sessions_tick_alone(store: Store) -> None:
    other = "b" * 32
    request_to(store, 1)
    before = run_tick(store)
    run_tick(store, session_id=other)
    with store.write() as transaction:
        message_id = write_message(
            transaction, session_id=SESSION_ID, member_id=RECIPIENT
        )
        write_delivery(
            transaction,
            RECIPIENT,
            message_id,
            DeliveryEvent.SENT,
            NOW,
            session_id=SESSION_ID,
        )

    seen = before.high_seq
    others = run_tick(store, session_id=other, last_seen=seen)
    own = run_tick(store, last_seen=seen)

    assert (others.high_seq, others.count, others.entries) == (seen, 0, ())
    assert own.high_seq > seen
    [entry] = own.entries
    assert (entry.kind, entry.event) == (MessageKind.USER, DeliveryEvent.SENT)
    assert (entry.seq, entry.counterparty) == (own.high_seq, None)
