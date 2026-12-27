"""The user's messages in the store: rows, reads and states (slice 386, D4)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_user_messages
from amoeba.store.machines import LOCAL_MACHINE_NAME, the_owner
from amoeba.store.messages import get_message, insert_request
from amoeba.store.sessions import delete_session, prune_stale_sessions
from amoeba.store.store import Store, Transaction
from amoeba.store.user_messages import (
    change_user_message,
    is_user_message_id,
    undelivered_since,
    user_message,
    user_message_by_key,
    user_message_id,
    user_messages_of_session,
    user_state,
)
from amoeba.store.vocabulary import UserMessageState
from store.message_support import (
    ADDRESSEE,
    NOW,
    SENDER,
    THIRD,
    TTL,
    count,
    seed_members,
    send_request,
)
from store.user_message_support import (
    OTHER_SESSION,
    QUESTION,
    SESSION,
    STALE,
    beat,
    end_message,
    read_message,
    write_message,
)

SECONDS = STALE.total_seconds()
LATER = NOW + timedelta(minutes=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, SENDER, ADDRESSEE, THIRD)
            beat(transaction)
        yield opened


def test_an_id_is_made_from_the_number_and_known_by_its_form() -> None:
    assert user_message_id(412) == "user:412"
    assert is_user_message_id("user:412")
    assert not is_user_message_id("user-412")


def test_a_message_reads_back_as_written_under_an_owner_with_no_machine(
    store: Store,
) -> None:
    with store.read() as transaction:
        store_owner = the_owner(transaction)
    store.act_as_owner(store_owner)
    with store.write() as transaction:
        message_id = write_message(transaction, " Friday\n", key="key-1")

        message = read_message(transaction, message_id)

    assert (message.message_id, message.said_id, message.key) == ("user:1", 1, "key-1")
    assert (message.member_id, message.session_id) == (ADDRESSEE, SESSION)
    assert message.machine == LOCAL_MACHINE_NAME
    assert (message.text, message.question) == (" Friday\n", QUESTION)
    assert (message.state, message.answer, message.reason) == (
        UserMessageState.OPEN,
        None,
        None,
    )
    assert (message.created_at, message.state_changed_at) == (NOW, NOW)
    assert message.expires_at == NOW + TTL
    assert (message.session_live, message.session_heartbeat_at) == (True, NOW)


def test_the_key_finds_the_users_message_and_not_a_request_that_names_its_record(
    store: Store,
) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction, key="key-1")
        for request_id in ("ask-1", "ask-2"):
            insert_request(
                transaction,
                message_id=request_id,
                from_member=SENDER,
                to_member=ADDRESSEE,
                parent_id=None,
                parent_depth=None,
                subject="s",
                body="b",
                ttl=TTL,
                now=NOW,
                said_id=1,
                said_entry_uuid="key-1",
            )

        found = user_message_by_key(transaction, "key-1", NOW, SECONDS)

        assert found is not None and found.message_id == message_id
        assert user_message_by_key(transaction, "key-2", NOW, SECONDS) is None
        assert count(transaction, "messages") == 3


def test_a_sessions_messages_are_newest_first_and_limited(store: Store) -> None:
    with store.write() as transaction:
        # The tenth has the id that sorts before the ninth's as text.
        ids = [write_message(transaction, f"text {number}") for number in range(10)]
        write_message(transaction, "for another", session_id=OTHER_SESSION)
        late = write_message(transaction, "late", now=LATER)

        def of_session(limit: int | None) -> list[str]:
            found = user_messages_of_session(transaction, SESSION, limit, NOW, SECONDS)
            return [message.message_id for message in found]

        assert of_session(None) == [late, *reversed(ids)]
        assert of_session(2) == [late, ids[-1]]


def test_a_change_from_a_state_the_row_has_left_writes_nothing(store: Store) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction)
        read = read_message(transaction, message_id)
        first = change_user_message(
            transaction, read, UserMessageState.ANSWERED, LATER, answer="Will do."
        )
        assert first == read_message(transaction, message_id)
        assert (first.answer, first.state_changed_at) == ("Will do.", LATER)

        with pytest.raises(ValueError, match="no longer open"):
            change_user_message(
                transaction, read, UserMessageState.CANCELLED, LATER, reason="why"
            )

        assert read_message(transaction, message_id) == first
        assert count(transaction, "deliveries") == 0


def _stays(transaction: Transaction) -> None:
    beat(transaction, now=NOW + TTL)


def _nothing(transaction: Transaction) -> None:
    del transaction


def _goes(transaction: Transaction) -> None:
    delete_session(transaction, SESSION)


def _moves(transaction: Transaction) -> None:
    beat(transaction, member_id=THIRD, now=NOW + TTL)


EXPIRY = NOW + TTL
BEFORE_EXPIRY = EXPIRY - timedelta(seconds=1)


@pytest.mark.parametrize(
    ("happens", "at", "expected"),
    [
        (_stays, BEFORE_EXPIRY, UserMessageState.OPEN),
        (_stays, EXPIRY, UserMessageState.EXPIRED),
        # A row exactly the stale time old is gone.
        (_nothing, NOW + STALE - timedelta(seconds=1), UserMessageState.OPEN),
        (_nothing, NOW + STALE, UserMessageState.UNDELIVERED),
        (_nothing, EXPIRY, UserMessageState.UNDELIVERED),
        (_goes, NOW, UserMessageState.UNDELIVERED),
        (_goes, EXPIRY, UserMessageState.UNDELIVERED),
        (_moves, BEFORE_EXPIRY, UserMessageState.UNDELIVERED),
        (_moves, EXPIRY, UserMessageState.UNDELIVERED),
    ],
)
def test_the_state_of_an_open_message_as_it_is_read(
    store: Store,
    happens: Callable[[Transaction], None],
    at: datetime,
    expected: UserMessageState,
) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction)
        happens(transaction)

    with store.read() as transaction:
        message = read_message(transaction, message_id, at)

    assert user_state(message, at) is expected
    assert message.state is UserMessageState.OPEN


@pytest.mark.parametrize("state", sorted(UserMessageState.ended()))
@pytest.mark.parametrize("happens", [_stays, _nothing, _goes, _moves])
def test_a_recorded_state_stays_whatever_the_session_does(
    store: Store, happens: Callable[[Transaction], None], state: UserMessageState
) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction)
        end_message(transaction, message_id, state)
        happens(transaction)

        message = read_message(transaction, message_id, EXPIRY)

    assert user_state(message, EXPIRY) is state


def test_since_when_a_message_is_undelivered(store: Store) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction, now=LATER)
        read_only = read_message(transaction, message_id, LATER + STALE)
        assert undelivered_since(read_only) == NOW  # the last heartbeat

        prune_stale_sessions(transaction, LATER + STALE, SECONDS)
        assert undelivered_since(read_message(transaction, message_id)) == LATER

        recorded = LATER + timedelta(hours=1)
        ended = end_message(
            transaction, message_id, UserMessageState.UNDELIVERED, recorded
        )
        assert undelivered_since(ended) == recorded


def test_request_code_never_finds_a_users_message(store: Store) -> None:
    with store.write() as transaction:
        message_id = write_message(transaction)
        send_request(transaction, "ask-1")

        assert get_message(transaction, message_id) is None
        assert user_message(transaction, "ask-1", NOW, SECONDS) is None
        assert get_message(transaction, "ask-1") is not None


@pytest.mark.parametrize(
    ("statement", "parameters", "index"),
    [
        (
            sql_user_messages.SELECT_USER_MESSAGES_OF_SESSION,
            ("t", SESSION, -1),
            "messages_to_session (to_session=?)",
        ),
        (
            sql_user_messages.SELECT_USER_MESSAGE_BY_KEY,
            ("t", "key-1"),
            "messages_user_key (said_entry_uuid=?)",
        ),
    ],
)
def test_each_lookup_uses_the_index_made_for_it(
    store: Store, statement: str, parameters: tuple[object, ...], index: str
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", parameters
            )
        ]

    assert plan[0] == f"SEARCH message USING INDEX {index}"
