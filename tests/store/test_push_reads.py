"""Push reads: the member's high seq and the rows above it (slice 241, D2, D4, 3.5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_messages
from amoeba.store.deliveries import write_delivery
from amoeba.store.models import PushRow
from amoeba.store.push_reads import NO_DELIVERY_SEQ, member_high_seq, push_rows_after
from amoeba.store.store import Store
from amoeba.store.vocabulary import DeliveryEvent, MessageKind
from store.message_support import (
    ADDRESSEE,
    NOW,
    SENDER,
    THIRD,
    count,
    insert_raw_note,
    seed_members,
    send_request,
)
from store.user_message_support import OTHER_SESSION, SESSION, write_message


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE, THIRD)
            send_request(transaction, "req")
            insert_raw_note(transaction, "note", changed=NOW)
        yield opened


def _deliver(store: Store, *deliveries: tuple[str, str, DeliveryEvent]) -> None:
    with store.write() as transaction:
        for member, message, event in deliveries:
            write_delivery(transaction, member, message, event, NOW)


def test_a_member_with_no_delivery_reads_the_baseline_value(store: Store) -> None:
    with store.read() as transaction:
        assert member_high_seq(transaction, ADDRESSEE, None) == NO_DELIVERY_SEQ


def test_the_high_seq_counts_only_the_members_own_rows(store: Store) -> None:
    _deliver(
        store,
        (ADDRESSEE, "req", DeliveryEvent.SENT),
        (SENDER, "req", DeliveryEvent.ACCEPTED),
        (ADDRESSEE, "req", DeliveryEvent.CANCELLED),
        (THIRD, "req", DeliveryEvent.SENT),
    )

    with store.read() as transaction:
        assert member_high_seq(transaction, ADDRESSEE, None) == 3
        assert member_high_seq(transaction, SENDER, None) == 2
        assert member_high_seq(transaction, THIRD, None) == 4


def test_rows_above_the_number_in_order_with_their_counterparty(store: Store) -> None:
    _deliver(
        store,
        (ADDRESSEE, "req", DeliveryEvent.SENT),
        (SENDER, "req", DeliveryEvent.ACCEPTED),
        (ADDRESSEE, "note", DeliveryEvent.SENT),
        (ADDRESSEE, "req", DeliveryEvent.CANCELLED),
    )

    with store.read() as transaction:
        received = push_rows_after(transaction, ADDRESSEE, None, 0)
        later = push_rows_after(transaction, ADDRESSEE, None, 1)
        accepted = push_rows_after(transaction, SENDER, None, 0)

    assert received == (
        PushRow(1, DeliveryEvent.SENT, MessageKind.REQUEST, SENDER),
        PushRow(3, DeliveryEvent.SENT, MessageKind.NOTE, SENDER),
        PushRow(4, DeliveryEvent.CANCELLED, MessageKind.REQUEST, SENDER),
    )
    assert [row.seq for row in later] == [3, 4]
    # The sender learns of the acceptance; its counterparty is the other party.
    assert accepted == (
        PushRow(2, DeliveryEvent.ACCEPTED, MessageKind.REQUEST, ADDRESSEE),
    )


def test_the_reads_write_nothing(store: Store) -> None:
    _deliver(store, (ADDRESSEE, "req", DeliveryEvent.SENT))

    def state() -> tuple[object, ...]:
        with store.read() as transaction:
            sequence = transaction.execute(
                "SELECT name, seq FROM sqlite_sequence ORDER BY name"
            ).fetchall()
            tables = ("deliveries", "messages", "sessions", "members")
            return (*(count(transaction, table) for table in tables), sequence)

    before = state()
    with store.read() as transaction:
        member_high_seq(transaction, ADDRESSEE, None)
        push_rows_after(transaction, ADDRESSEE, None, 0)

    assert state() == before


def _deliver_to_two_sessions(store: Store) -> None:
    """One for the member, then one for each of two sessions of the member."""
    with store.write() as transaction:
        write_delivery(transaction, ADDRESSEE, "req", DeliveryEvent.SENT, NOW)
        for session_id in (SESSION, OTHER_SESSION):
            message_id = write_message(
                transaction, f"to {session_id}", session_id=session_id
            )
            write_delivery(
                transaction,
                ADDRESSEE,
                message_id,
                DeliveryEvent.SENT,
                NOW,
                session_id=session_id,
            )


@pytest.mark.parametrize(
    ("reader", "expected"),
    [(SESSION, [1, 2]), (OTHER_SESSION, [1, 3]), (None, [1]), ("session-3", [1])],
)
def test_a_delivery_that_names_a_session_is_that_sessions_alone(
    store: Store, reader: str | None, expected: list[int]
) -> None:
    _deliver_to_two_sessions(store)

    with store.read() as transaction:
        high = member_high_seq(transaction, ADDRESSEE, reader)
        rows = push_rows_after(transaction, ADDRESSEE, reader, 0)

    assert high == expected[-1]
    assert [row.seq for row in rows] == expected


def test_a_message_of_the_users_has_no_counterparty(store: Store) -> None:
    _deliver_to_two_sessions(store)

    with store.read() as transaction:
        rows = push_rows_after(transaction, ADDRESSEE, SESSION, 1)

    assert rows == (PushRow(2, DeliveryEvent.SENT, MessageKind.USER, None),)


@pytest.mark.parametrize(
    ("statement", "parameters"),
    [
        (sql_messages.SELECT_MEMBER_HIGH_SEQ, (ADDRESSEE, SESSION)),
        (sql_messages.SELECT_PUSH_ROWS_AFTER, (ADDRESSEE, SESSION, 0)),
        (sql_messages.SELECT_DELIVERIES_SINCE, (ADDRESSEE, SESSION, 0)),
    ],
)
def test_the_reads_of_a_session_search_the_members_index(
    store: Store, statement: str, parameters: tuple[object, ...]
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", parameters
            )
        ]

    assert any(
        "SEARCH delivery" in step and "deliveries_member_seq" in step for step in plan
    ), plan
    assert not any("TEMP B-TREE" in step for step in plan), plan
