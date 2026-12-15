"""``send`` naming a record of the user's words: the write (slice 271, D6)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations import note_room, send_write
from amoeba.operations.deps import Deps
from amoeba.operations.message_models import SendOutcome
from amoeba.operations.reject_codes import RejectCode
from amoeba.store.messages import get_message
from amoeba.store.said import NewSaid, delete_expired_said, record_said
from amoeba.store.store import Store
from amoeba.store.vocabulary import RequestState
from operations.message_support import (
    end_request,
    message_deps,
    message_ids,
    open_message_store,
    rejection_rows,
    send_note_as_sender,
    send_request_as_sender,
)
from operations.release_support import SettableClock

#: How long a record written here lasts: less than a request stays open.
KEPT = timedelta(minutes=5)
SENDERS = {"request": send_request_as_sender, "note": send_note_as_sender}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def clock() -> SettableClock:
    return SettableClock()


@pytest.fixture
def deps(tmp_path: Path, clock: SettableClock) -> Deps:
    return message_deps(tmp_path, clock)


def record_the_users_words(
    store: Store, clock: SettableClock, entry: str = "entry-1"
) -> int:
    new = NewSaid(
        session_id="s1",
        entry_uuid=entry,
        project_id=None,
        directory="/repo",
        text=f"words of {entry}",
        text_cut=False,
        question=None,
        question_cut=False,
    )
    with store.write() as transaction:
        return record_said(transaction, new, now=clock.now, expires_at=clock.now + KEPT)


def _named(store: Store, message_id: str) -> tuple[int | None, str | None]:
    with store.read() as transaction:
        message = get_message(transaction, message_id)
    assert message is not None
    return message.said_id, message.said_entry_uuid


@pytest.mark.parametrize("kind", SENDERS)
def test_a_message_stores_the_number_and_the_records_entry(
    store: Store, deps: Deps, clock: SettableClock, kind: str
) -> None:
    number = record_the_users_words(store, clock)

    sent = SENDERS[kind](store, deps, "m1", said=number)

    assert sent.outcome is SendOutcome.SENT, sent
    assert _named(store, "m1") == (number, "entry-1")


@pytest.mark.parametrize("kind", SENDERS)
def test_a_message_that_names_no_record_stores_neither(
    store: Store, deps: Deps, kind: str
) -> None:
    SENDERS[kind](store, deps, "m1")

    assert _named(store, "m1") == (None, None)


def _never_given(store: Store, clock: SettableClock) -> int:
    return record_the_users_words(store, clock) + 1


def _unswept_expired(store: Store, clock: SettableClock) -> int:
    number = record_the_users_words(store, clock)
    clock.now += KEPT
    return number


def _deleted(store: Store, clock: SettableClock) -> int:
    number = _unswept_expired(store, clock)
    with store.write() as transaction:
        delete_expired_said(transaction, clock.now)
    return number


@pytest.mark.parametrize("gone", [_never_given, _unswept_expired, _deleted])
@pytest.mark.parametrize("kind", SENDERS)
def test_a_record_that_is_not_there_refuses_the_send_and_drops_nothing(
    store: Store,
    deps: Deps,
    clock: SettableClock,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
    gone: Callable[[Store, SettableClock], int],
) -> None:
    # One message is as many as a sender keeps, so a stored send would drop it.
    monkeypatch.setattr(send_write, "MAX_REQUESTS_PER_SENDER", 1)
    monkeypatch.setattr(note_room, "MAX_NOTES_PER_SENDER", 1)
    SENDERS[kind](store, deps, "old")
    if kind == "request":
        end_request(store, "old", RequestState.CANCELLED, deps)
    number = gone(store, clock)

    refused = SENDERS[kind](store, deps, "m1", said=number)

    assert refused.rejection is RejectCode.UNKNOWN_SAID, refused
    assert "amoeba said" in refused.problems[0]
    assert message_ids(store) == ["old"]
    (row,) = rejection_rows(store)
    assert (row[3], row[5]) == ("m1", RejectCode.UNKNOWN_SAID.value)


@pytest.mark.parametrize("kind", SENDERS)
def test_a_retry_is_unchanged_even_after_the_record_expired(
    store: Store, deps: Deps, clock: SettableClock, kind: str
) -> None:
    number = record_the_users_words(store, clock)
    SENDERS[kind](store, deps, "m1", said=number)
    clock.now += KEPT
    with store.write() as transaction:
        delete_expired_said(transaction, clock.now)

    again = SENDERS[kind](store, deps, "m1", said=number)

    assert again.outcome is SendOutcome.UNCHANGED, again


@pytest.mark.parametrize("other", [None, "another"])
@pytest.mark.parametrize("kind", SENDERS)
def test_the_same_id_with_another_record_or_none_is_reused(
    store: Store, deps: Deps, clock: SettableClock, kind: str, other: str | None
) -> None:
    number = record_the_users_words(store, clock)
    SENDERS[kind](store, deps, "m1", said=number)
    fields = (
        {}
        if other is None
        else {"said": record_the_users_words(store, clock, "entry-2")}
    )

    again = SENDERS[kind](store, deps, "m1", **fields)

    assert again.rejection is RejectCode.ID_REUSED, again
    assert _named(store, "m1") == (number, "entry-1")


@pytest.mark.parametrize("number", [0, -1, "1", True])
def test_a_said_that_is_no_number_is_malformed(
    store: Store, deps: Deps, number: object
) -> None:
    refused = send_request_as_sender(store, deps, "m1", said=number)

    assert refused.rejection is RejectCode.MALFORMED, refused
    assert message_ids(store) == []
