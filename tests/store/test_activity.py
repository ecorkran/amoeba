"""The activity list's order and its pages (384 D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityEvent
from store.activity_random import RandomRows
from store.activity_rows import (
    amoeba_answers,
    as_key,
    ask,
    give,
    key_of,
    note,
    pm_answers,
    report_release,
    send,
)
from store.activity_support import (
    ExpectedLine,
    expected,
    identities,
    in_order,
    lines_of,
    read_page,
    read_to_the_end,
    seed_every_event,
    with_a_source,
)
from store.activity_world import BOTH, ONE, TWO, at, build_world

PAGE = 50


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def world(store: Store) -> Store:
    build_world(store)
    return store


# --- the order and the pages ---------------------------------------------------


def test_every_event_is_listed_once_in_order(store: Store) -> None:
    lines = with_a_source(seed_every_event(store))

    page = read_page(store)

    assert identities(page.lines) == expected(lines)
    assert page.next is None


def test_an_empty_store_has_no_line_and_no_next(store: Store) -> None:
    page = read_page(store)

    assert page.lines == ()
    assert page.next is None


@pytest.mark.parametrize("page_size", range(1, 28))
def test_reading_page_by_page_gives_every_line_once(
    store: Store, page_size: int
) -> None:
    lines = with_a_source(seed_every_event(store))

    pages = read_to_the_end(store, page_size=page_size)

    assert lines_of(pages) == expected(lines)
    assert all(len(page.lines) <= page_size for page in pages)


@pytest.mark.parametrize("page_size", [1, 2, 3, 5, 7, 11, 19, 50, 200])
@pytest.mark.parametrize("seed", [1, 2])
def test_rows_added_between_pages_disturb_nothing(
    world: Store, page_size: int, seed: int
) -> None:
    rows = RandomRows(world, seed)
    there_at_the_start = with_a_source(rows.add(96, at(0)))
    added: list[ExpectedLine] = []

    def add_newer_rows() -> None:
        if len(added) < 160:
            added.extend(rows.add(8, at(60) + timedelta(minutes=len(added))))

    pages = read_to_the_end(world, page_size=page_size, between=add_newer_rows)

    assert lines_of(pages) == expected(in_order(there_at_the_start))
    everything = in_order([*there_at_the_start, *with_a_source(added)])
    assert lines_of(read_to_the_end(world)) == expected(everything)


def test_a_page_ends_between_three_kinds_of_one_time(world: Store) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", ONE, TWO, at(1))
        standing = give(transaction, "A ruling", at(1))
        release = report_release(transaction, ONE, 1, at(1))

    pages = read_to_the_end(world, page_size=1)

    moment = encode_timestamp(at(1))
    assert lines_of(pages) == [
        (ActivityEvent.REQUEST_SENT, "ask-1", moment),
        (ActivityEvent.STANDING_GIVEN, standing, moment),
        (ActivityEvent.RELEASE_REPORTED, release, moment),
    ]


@pytest.mark.parametrize("page_size", [1, 2, 3])
def test_two_rows_of_one_event_and_time_give_the_higher_id_first(
    world: Store, page_size: int
) -> None:
    keys = [key_of("b"), key_of("a-b"), key_of("a")]
    with world.write() as transaction:
        first = give(transaction, "first", at(1))
        second = give(transaction, "second", at(1))
        for name in ("note-1", "note-2"):
            note(transaction, name, ONE, at(2), member=TWO, delivered=[TWO])
        for key in keys:
            ask(transaction, key, ONE, at(3))

    pages = read_to_the_end(world, page_size=page_size)

    assert [key for _, key, _ in lines_of(pages)] == [
        *(as_key(key) for key in keys),
        "note-2",
        "note-1",
        second,
        first,
    ]


def test_a_page_ends_within_a_second_stored_two_ways(world: Store) -> None:
    whole, part = at(1), at(1) + timedelta(microseconds=5)
    with world.write() as transaction:
        send(transaction, "ask-whole", ONE, TWO, whole)
        send(transaction, "ask-part", ONE, TWO, part)
        note(transaction, "note-whole", ONE, whole, member=TWO, delivered=[TWO])
        note(transaction, "note-part", ONE, part, member=TWO, delivered=[TWO])

    pages = read_to_the_end(world, page_size=1)

    assert [key for _, key, _ in lines_of(pages)] == [
        "ask-part",
        "note-part",
        "ask-whole",
        "note-whole",
    ]


def _give_many(store: Store, number: int) -> list[int]:
    with store.write() as transaction:
        return [give(transaction, f"r{n}", at(n)) for n in range(number)]


def test_exactly_one_page_has_no_next(world: Store) -> None:
    _give_many(world, PAGE)

    page = read_page(world, page_size=PAGE)

    assert len(page.lines) == PAGE
    assert page.next is None


def test_one_more_line_is_on_the_second_page(world: Store) -> None:
    given = _give_many(world, PAGE + 1)

    first, second = read_to_the_end(world, page_size=PAGE)

    assert len(first.lines) == PAGE
    assert [line.position.key for line in second.lines] == [given[0]]


def test_a_position_whose_row_is_gone_still_says_where_to_go_on(world: Store) -> None:
    with world.write() as transaction:
        for number in (1, 2, 3):
            note(
                transaction,
                f"note-{number}",
                ONE,
                at(number),
                member=TWO,
                delivered=[TWO],
            )
    before = read_page(world, page_size=2).next
    assert before is not None
    with world.write() as transaction:
        transaction.execute("DELETE FROM deliveries WHERE message_id = 'note-2'")
        transaction.execute("DELETE FROM messages WHERE message_id = 'note-2'")

    page = read_page(world, before, page_size=2)

    assert [line.position.key for line in page.lines] == ["note-1"]


def test_both_answers_to_one_question_are_lines(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), BOTH, at(1))
        automatic = amoeba_answers(transaction, key, at(2))
        by_pm = pm_answers(transaction, key, at(3))

    assert identities(read_page(world).lines) == [
        (ActivityEvent.PM_ANSWERED, by_pm, encode_timestamp(at(3))),
        (ActivityEvent.AMOEBA_ANSWERED, automatic, encode_timestamp(at(2))),
    ]
