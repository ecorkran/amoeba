"""Amoeba's own words to one session, in the store (slice 324, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_notices
from amoeba.store.deliveries import deliveries_since, highest_assigned_seq
from amoeba.store.errors import StoreIntegrityError
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.messages import get_message
from amoeba.store.row_values import encode_timestamp
from amoeba.store.session_notices import (
    NewNotice,
    notices_due,
    notices_of_session,
    prune_notices,
    write_notice,
)
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import DeliveryEvent, NoticeEvent
from store.message_support import (
    ADDRESSEE,
    NOW,
    SENDER,
    count,
    insert_raw_note,
    seed_members,
)
from store.user_message_support import (
    OTHER_SESSION,
    QUESTION,
    SESSION,
    beat,
    write_message,
)

LATER = NOW + timedelta(minutes=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE)
            beat(transaction)
        yield opened


def _new(
    case_id: int = 4,
    event: NoticeEvent = NoticeEvent.AGED,
    session_id: str = SESSION,
    words: str = "",
) -> NewNotice:
    return NewNotice(
        case_id=case_id,
        event=event,
        member_id=ADDRESSEE,
        session_id=session_id,
        machine=LOCAL_MACHINE_NAME,
        question=QUESTION,
        words=words,
    )


def _ids(
    transaction: Transaction, since: int | None = None, session_id: str = SESSION
) -> list[str]:
    found = notices_of_session(transaction, session_id, since)
    return [each.message_id for each in found]


def test_a_notice_is_kept_with_one_delivery_to_its_session(store: Store) -> None:
    new = _new(event=NoticeEvent.ANSWERED, words="Teal.")
    with store.write() as transaction:
        message_id = write_notice(transaction, new, NOW)

        assert message_id == "case:4:answered"
        (stored,) = notices_of_session(transaction, SESSION, None)
        assert (stored.message_id, stored.notice, stored.created_at) == (
            message_id,
            new,
            NOW,
        )
        (delivery,) = deliveries_since(transaction, ADDRESSEE, SESSION, 0)
        assert (delivery.message_id, delivery.event, delivery.session_id) == (
            message_id,
            DeliveryEvent.SENT,
            SESSION,
        )
        # Another session of the same member has none, and neither has the member.
        assert deliveries_since(transaction, ADDRESSEE, OTHER_SESSION, 0) == ()
        assert deliveries_since(transaction, ADDRESSEE, None, 0) == ()
        assert get_message(transaction, message_id) is None


def test_a_case_has_one_notice_of_an_event(store: Store) -> None:
    with store.write() as transaction:
        write_notice(transaction, _new(), NOW)
    with pytest.raises(StoreIntegrityError), store.write() as transaction:
        write_notice(transaction, _new(), LATER)

    with store.read() as transaction:
        assert _ids(transaction) == ["case:4:aged"]
        assert count(transaction, "deliveries") == 1


def test_a_sessions_own_newest_first_and_since_a_number(store: Store) -> None:
    with store.write() as transaction:
        write_notice(transaction, _new(1), NOW)
        write_notice(transaction, _new(2), NOW)
        write_notice(transaction, _new(3, session_id=OTHER_SESSION), NOW)
        write_message(transaction)
        before = highest_assigned_seq(transaction)
        write_notice(transaction, _new(4), LATER)

        assert _ids(transaction) == ["case:4:aged", "case:2:aged", "case:1:aged"]
        assert _ids(transaction, before) == ["case:4:aged"]
        assert _ids(transaction, highest_assigned_seq(transaction)) == []
        assert _ids(transaction, None, OTHER_SESSION) == ["case:3:aged"]


def test_the_prune_takes_old_notices_and_nothing_else(store: Store) -> None:
    def due(cutoff: datetime) -> bool:
        with store.read() as transaction:
            return notices_due(transaction, encode_timestamp(cutoff))

    with store.write() as transaction:
        insert_raw_note(transaction, "note-1", changed=NOW)
        message = write_message(transaction)
    assert not due(LATER)

    with store.write() as transaction:
        write_notice(transaction, _new(1), NOW)
        write_notice(transaction, _new(2), LATER)
    assert not due(NOW)
    assert due(LATER)

    with store.write() as transaction:
        prune_notices(transaction, encode_timestamp(LATER))
        assert _ids(transaction) == ["case:2:aged"]
        kept = transaction.execute("SELECT message_id FROM messages").fetchall()
        assert {row[0] for row in kept} == {"note-1", message, "case:2:aged"}
        assert count(transaction, "deliveries") == 1
    assert not due(LATER)


@pytest.mark.parametrize(
    ("statement", "index"),
    [
        (sql_notices.SELECT_NOTICES_OF_SESSION, "messages_notices (to_session=?)"),
        (sql_notices.DELETE_PRUNABLE_NOTICES, "messages_state_expires (state=?)"),
        (
            sql_notices.DELETE_PRUNABLE_NOTICE_DELIVERIES,
            "messages_state_expires (state=?)",
        ),
        (sql_notices.SELECT_NOTICES_DUE, "messages_state_expires (state=?)"),
    ],
)
def test_each_statement_searches_its_index(
    store: Store, statement: str, index: str
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", ("x",) * statement.count("?")
            )
        ]

    assert any(index in step for step in plan), plan
    assert not any(step.startswith("SCAN m") for step in plan), plan
    assert not any(step.startswith("SCAN d") for step in plan), plan
