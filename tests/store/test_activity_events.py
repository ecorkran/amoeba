"""What each record's life looks like in the activity list (384 D1), through the
functions that write it."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.operations.release_notes import write_release_notes
from amoeba.operations.report_release_models import ReportOutcome
from amoeba.store.activity_lines import ActivityLine, ReleaseFacts
from amoeba.store.models import Release
from amoeba.store.releases import (
    add_version,
    correct_release,
    delete_release,
    release_for_commit,
)
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityEvent, ConsumedMode, UserMessageState
from store.activity_messages import message_to
from store.activity_rows import (
    commit_of,
    end_request,
    give,
    report_release,
    send,
)
from store.activity_support import (
    lines_of,
    read_page,
    read_to_the_end,
)
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    ONE,
    START,
    TWO,
    at,
    build_world,
)
from store.seed import insert_pair
from store.user_message_support import end_message

DAY = 24 * 60
HELD_ON = "ask-1"
COMMIT = commit_of(1)

type EventAt = tuple[ActivityEvent, datetime]


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def world(store: Store) -> Store:
    build_world(store)
    return store


def _lines(store: Store) -> tuple[ActivityLine, ...]:
    page = read_page(store)
    assert page.next is None
    return page.lines


def _events(store: Store) -> list[tuple[ActivityEvent, str]]:
    return [(line.event, line.position.at) for line in _lines(store)]


def _at(*events: EventAt) -> list[tuple[ActivityEvent, str]]:
    return [(event, encode_timestamp(moment)) for event, moment in events]


# --- lines that move ------------------------------------------------------------


def test_a_dropped_message_ends_again_when_it_is_dropped(world: Store) -> None:
    sent, ended = ActivityEvent.MESSAGE_SENT, ActivityEvent.MESSAGE_ENDED
    with world.write() as transaction:
        written = message_to(transaction, "Friday", at(1))
    assert _events(world) == _at((sent, at(1)))

    with world.write() as transaction:
        end_message(transaction, written, UserMessageState.UNDELIVERED, at(5))
    assert _events(world) == _at((ended, at(5)), (sent, at(1)))

    with world.write() as transaction:
        end_message(transaction, written, UserMessageState.CANCELLED, at(9))
    assert _events(world) == _at((ended, at(9)), (sent, at(1)))


def test_a_request_done_while_the_list_is_open_is_new_at_the_top(world: Store) -> None:
    with world.write() as transaction:
        for minute in range(1, 7):
            send(transaction, f"ask-{minute}", ONE, TWO, at(minute))

    def end_the_newest() -> None:
        with world.write() as transaction:
            message = transaction.execute(
                "SELECT state FROM messages WHERE message_id = 'ask-6'"
            ).fetchone()
            if message == ("open",):
                end_request(transaction, "ask-6", at(20))

    pages = read_to_the_end(world, page_size=2, between=end_the_newest)

    assert [key for _, key, _ in lines_of(pages)] == [
        f"ask-{minute}" for minute in range(6, 0, -1)
    ]
    newest = _lines(world)[0]
    assert (newest.event, newest.position.key) == (
        ActivityEvent.REQUEST_ENDED,
        "ask-6",
    )


def test_a_release_corrected_before_its_page_is_read_moves_to_the_top(
    world: Store,
) -> None:
    with world.write() as transaction:
        release = report_release(transaction, ONE, 1, at(1))
        rulings = [give(transaction, f"r{n}", at(n)) for n in (0, 2, 3, 4)]

    def correct() -> None:
        with world.write() as transaction:
            correct_release(transaction, ONE, COMMIT, None, "better", (), at(20))

    pages = read_to_the_end(world, page_size=2, between=correct)

    assert [key for _, key, _ in lines_of(pages)] == rulings[::-1]
    newest = _lines(world)[0]
    assert (newest.event, newest.position.key) == (
        ActivityEvent.RELEASE_REPORTED,
        release,
    )


# --- releases -------------------------------------------------------------------


def test_a_release_is_one_line_or_two_by_when_it_got_its_version(world: Store) -> None:
    with world.write() as transaction:
        report_release(transaction, ONE, 1, at(1), version="v1")
    assert _events(world) == _at((ActivityEvent.RELEASE_REPORTED, at(1)))

    with world.write() as transaction:
        add_version(transaction, ONE, COMMIT, "v2", "changed", (), at(DAY))
    assert _events(world) == _at(
        (ActivityEvent.RELEASE_VERSIONED, at(DAY)),
        (ActivityEvent.RELEASE_REPORTED, at(1)),
    )

    with world.write() as transaction:
        correct_release(transaction, ONE, COMMIT, None, "better", (), at(2 * DAY))
    (line,) = _lines(world)
    assert (line.event, line.position.at) == (
        ActivityEvent.RELEASE_REPORTED,
        encode_timestamp(at(2 * DAY)),
    )
    assert line.facts == ReleaseFacts(version="v2")


def _told(store: Store, outcome: ReportOutcome, now: datetime) -> None:
    """The release's notes, as ``report_release`` writes them."""
    with store.write() as transaction:
        write_release_notes(transaction, BOTH, outcome, _release(transaction), now)


def _release(transaction: Transaction) -> Release:
    release = release_for_commit(transaction, BOTH, COMMIT)
    assert release is not None
    return release


def test_a_release_two_consumers_see_has_two_notes_which_outlive_it(
    world: Store,
) -> None:
    with world.write() as transaction:
        for program, consumer in ((ALPHA, ONE), (BETA, TWO)):
            insert_pair(
                transaction,
                program_id=program,
                provider_id=BOTH,
                consumer_id=consumer,
                consumed=ConsumedMode.FROM_SOURCE,
                registered_at=START,
                updated_at=START,
            )
        report_release(transaction, BOTH, 1, at(1))
    _told(world, ReportOutcome.RECORDED, at(1))
    note_line = (ActivityEvent.NOTE_SENT, at(1))
    assert _events(world) == _at(
        note_line, note_line, (ActivityEvent.RELEASE_REPORTED, at(1))
    )

    _told(world, ReportOutcome.WITHDRAWN, at(5))
    with world.write() as transaction:
        assert delete_release(transaction, BOTH, COMMIT)

    withdrawal = (ActivityEvent.NOTE_SENT, at(5))
    assert _events(world) == _at(withdrawal, withdrawal, note_line, note_line)
