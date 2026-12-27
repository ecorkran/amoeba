"""What a source's scan limit does to a page of the activity list (384 D2)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.activity_position import ActivityPosition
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
    report_release,
)
from store.activity_support import (
    expected,
    in_order,
    lines_of,
    read_page,
    read_to_the_end,
    with_a_source,
)
from store.activity_world import ONE, TWO, at, build_world


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def world(store: Store) -> Store:
    build_world(store)
    return store


def _give_many(store: Store, number: int) -> list[int]:
    with store.write() as transaction:
        return [give(transaction, f"r{n}", at(n)) for n in range(number)]


def test_a_source_that_stops_holds_back_older_lines_of_another(world: Store) -> None:
    """Six notes, with a ruling among them and a release below: with a limit of 3 rows
    the notes stop first, so what is older comes later, in order and once.

    ``request_sent`` reads the same rows and stops at the third of them, so that note,
    whose event comes after, is on the second page."""
    with world.write() as transaction:
        for minute in range(10, 16):
            note(
                transaction,
                f"note-{minute}",
                ONE,
                at(minute),
                member=TWO,
                delivered=[TWO],
            )
        ruling = give(transaction, "between", at(11.5))
        oldest = report_release(transaction, ONE, 1, at(1))

    pages = read_to_the_end(world, scan_limit=3)

    assert [line.position.key for line in pages[0].lines] == ["note-15", "note-14"]
    assert [key for _, key, _ in lines_of(pages)] == [
        "note-15",
        "note-14",
        "note-13",
        "note-12",
        ruling,
        "note-11",
        "note-10",
        oldest,
    ]


def test_a_page_can_be_empty_and_still_lead_to_a_line(world: Store) -> None:
    """The questions Amoeba answered are no lines, and count to the limit."""
    asked = key_of("open")
    with world.write() as transaction:
        ask(transaction, asked, ONE, at(1))
        for number in range(8):
            key = ask(transaction, key_of(number), ONE, at(10 + number))
            # Answered before every question of the list, so its line is older.
            amoeba_answers(transaction, key, at(0))

    pages = read_to_the_end(world, scan_limit=4)

    assert pages[0].lines == ()
    assert pages[0].next is not None
    assert lines_of(pages)[0] == (
        ActivityEvent.QUESTION_ASKED,
        as_key(asked),
        encode_timestamp(at(1)),
    )
    assert len(lines_of(pages)) == 9


@pytest.mark.parametrize(("limit", "stopped"), [(5, False), (4, True)])
def test_a_source_has_stopped_only_when_one_more_row_exists(
    world: Store, limit: int, stopped: bool
) -> None:
    given = _give_many(world, 5)

    page = read_page(world, scan_limit=limit)

    assert (page.next is not None) is stopped
    if stopped:
        assert page.next == ActivityPosition(
            encode_timestamp(at(1)), ActivityEvent.STANDING_GIVEN, given[1]
        )


@pytest.mark.parametrize("scan_limit", [1, 2, 3, 7, 40])
@pytest.mark.parametrize("page_size", [1, 4, 50])
def test_any_limit_gives_every_line_once_in_order(
    world: Store, scan_limit: int, page_size: int
) -> None:
    lines = with_a_source(RandomRows(world, seed=3).add(80, at(0)))

    pages = read_to_the_end(world, page_size=page_size, scan_limit=scan_limit)

    assert lines_of(pages) == expected(in_order(lines))
