"""``said`` in the request and note views of ``send``, ``inbox``, ``reply`` and
``cancel`` (slice 271, D6). In its own file, beside the write's ``test_send_said``."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT

from amoeba.operations.deps import Deps
from amoeba.operations.message_results import InboxResult
from amoeba.operations.said_models import SAID_NOTICE, AttachedSaid, AttachedState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.said import record_page_words
from amoeba.store.store import Store
from amoeba.store.vocabulary import SaidSource
from operations.message_placed import cancel, inbox, reply
from operations.message_support import (
    CONFIG,
    RECIPIENT_NAME,
    message_cf,
    message_deps,
    open_message_store,
    send_note_as_sender,
    send_request_as_sender,
)
from operations.release_support import SettableClock
from operations.set_up_support import DIRECTORY
from operations.test_send_said import KEPT, record_the_users_words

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


def _from_outside(tmp_path: Path, clock: SettableClock) -> Deps:
    """A directory in no project, so the caller is the one ``member`` names."""
    return message_deps(tmp_path, clock, message_cf(OUTSIDE_ANY_PROJECT))


def _received(store: Store, outside: Deps) -> InboxResult:
    document = {"member": RECIPIENT_NAME}
    return inbox(store, document, directory=DIRECTORY, deps=outside)


def _attached(result: InboxResult, kind: str) -> AttachedSaid | None:
    views: tuple[Any, ...] = result.requests if kind == "request" else result.notes
    (view,) = views
    return view.said


def _assert_shows_the_words(said: AttachedSaid | None, number: int) -> None:
    assert said is not None
    assert (said.number, said.state) == (number, AttachedState.SHOWN)
    assert said.notice == SAID_NOTICE
    assert said.record is not None
    assert said.record.text == "words of entry-1"


@pytest.mark.parametrize("kind", SENDERS)
def test_send_and_inbox_show_the_record(
    store: Store, deps: Deps, clock: SettableClock, tmp_path: Path, kind: str
) -> None:
    number = record_the_users_words(store, clock)

    sent = SENDERS[kind](store, deps, "m1", said=number)
    received = _received(store, _from_outside(tmp_path, clock))

    view = sent.request if kind == "request" else sent.note
    assert view is not None
    _assert_shows_the_words(view.said, number)
    _assert_shows_the_words(_attached(received, kind), number)


def test_reply_and_cancel_show_the_record(
    store: Store, deps: Deps, clock: SettableClock, tmp_path: Path
) -> None:
    number = record_the_users_words(store, clock)
    send_request_as_sender(store, deps, "m1", said=number)
    accept = {"id": "m1", "action": "accept", "member": RECIPIENT_NAME}
    outside = _from_outside(tmp_path, clock)

    accepted = reply(store, CONFIG, accept, directory=DIRECTORY, deps=outside)
    cancelled = cancel(store, CONFIG, {"id": "m1"}, directory=DIRECTORY, deps=deps)

    for result in (accepted, cancelled):
        assert result.request is not None, result
        _assert_shows_the_words(result.request.said, number)


@pytest.mark.parametrize("kind", SENDERS)
def test_a_message_that_names_no_record_has_a_null_said(
    store: Store, deps: Deps, clock: SettableClock, tmp_path: Path, kind: str
) -> None:
    SENDERS[kind](store, deps, "m1")

    assert _attached(_received(store, _from_outside(tmp_path, clock)), kind) is None


def _expire(store: Store, clock: SettableClock) -> None:
    clock.now += KEPT


def _give_the_number_away(store: Store, clock: SettableClock) -> None:
    """The number now belongs to another entry, as after a store was replaced."""
    with store.write() as transaction:
        transaction.execute(
            "UPDATE said_records SET entry_uuid = ?, text = ?, expires_at = ?",
            ("entry-other", "other words", encode_timestamp(clock.now + KEPT)),
        )


@pytest.mark.parametrize("change", [_expire, _give_the_number_away])
def test_a_record_that_is_gone_shows_expired_and_no_other_words(
    store: Store,
    deps: Deps,
    clock: SettableClock,
    tmp_path: Path,
    change: Any,
) -> None:
    number = record_the_users_words(store, clock)
    send_request_as_sender(store, deps, "m1", said=number)
    change(store, clock)

    received = _received(store, _from_outside(tmp_path, clock))

    said = _attached(received, "request")
    assert said is not None
    assert (said.number, said.state, said.record) == (
        number,
        AttachedState.EXPIRED,
        None,
    )
    assert "other words" not in received.model_dump_json()


@pytest.mark.parametrize("kind", SENDERS)
def test_words_typed_on_the_page_reach_the_receiver_with_no_machine(
    store: Store, deps: Deps, clock: SettableClock, tmp_path: Path, kind: str
) -> None:
    with store.write() as transaction:
        number = record_page_words(
            transaction,
            "Friday",
            "now or Friday?",
            "key-1",
            now=clock.now,
            expires_at=clock.now + KEPT,
        )

    SENDERS[kind](store, deps, "m1", said=number)
    said = _attached(_received(store, _from_outside(tmp_path, clock)), kind)

    assert said is not None and said.record is not None
    assert (said.number, said.notice) == (number, SAID_NOTICE)
    assert (said.record.text, said.record.question) == ("Friday", "now or Friday?")
    assert said.record.source is SaidSource.PAGE
    assert (said.record.machine, said.record.directory) == (None, None)
