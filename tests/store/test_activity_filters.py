"""The activity list narrowed by kind, program, member and machine (384 D3)."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import combinations, product
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.activity import ActivityFilter, machine_is_known
from amoeba.store.case_values import CaseState
from amoeba.store.decisions import advance_markers, unread_records
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.store import Store
from amoeba.store.vocabulary import KIND_OF_EVENT, ActivityEvent, ActivityKind
from store.activity_cases import add_case
from store.activity_messages import message_to
from store.activity_random import RandomRows
from store.activity_rows import give, note, report_session, say
from store.activity_support import (
    ExpectedLine,
    expected,
    in_order,
    lines_of,
    plain_filter,
    read_page,
    read_to_the_end,
    seed_every_event,
)
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    GONE,
    LOCAL,
    OLD,
    ONE,
    PROGRAMS_OF,
    START,
    TWO,
    at,
    build_world,
    remove_old_machine,
    write_on,
)

#: Every value a filter can have in the world.
VALUES: dict[str, list[str]] = {
    "kind": list(ActivityKind),
    "program": [ALPHA, BETA],
    "member": sorted(PROGRAMS_OF),
    "machine": [LOCAL, DESKTOP, OLD],
}
ONES = [(name,) for name in VALUES]
PAIRS = list(combinations(VALUES, 2))


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def world(store: Store) -> Store:
    build_world(store)
    return store


def _narrowings(names: Iterable[str]) -> Iterator[ActivityFilter]:
    names = tuple(names)
    for values in product(*(VALUES[name] for name in names)):
        given = dict(zip(names, values, strict=True))
        kind = given.pop("kind", None)
        yield ActivityFilter(
            kind=None if kind is None else ActivityKind(kind),
            program=given.get("program"),
            member=given.get("member"),
            machine=given.get("machine"),
        )


def _kept(lines: list[ExpectedLine], narrowed: ActivityFilter) -> list[ExpectedLine]:
    return plain_filter(
        lines,
        kind=narrowed.kind,
        program=narrowed.program,
        member=narrowed.member,
        machine=narrowed.machine,
    )


# --- every filter against a plain check -----------------------------------------


@pytest.mark.parametrize("names", [*ONES, *PAIRS], ids="+".join)
def test_a_filter_keeps_what_a_plain_check_keeps(
    store: Store, names: tuple[str, ...]
) -> None:
    lines = seed_every_event(store)

    for narrowed in _narrowings(names):
        pages = read_to_the_end(store, narrowed=narrowed, page_size=2)

        assert lines_of(pages) == expected(_kept(lines, narrowed)), narrowed


@pytest.mark.parametrize("names", [*ONES, *PAIRS], ids="+".join)
def test_a_filter_keeps_the_same_of_random_rows(
    world: Store, names: tuple[str, ...]
) -> None:
    """With a scan limit too, so pages end early and are still complete together."""
    lines = in_order(RandomRows(world, 7).add(120, at(0)))

    for narrowed in _narrowings(names):
        kept = expected(_kept(lines, narrowed))
        for scan_limit in (11, 5000):
            pages = read_to_the_end(
                world, narrowed=narrowed, page_size=7, scan_limit=scan_limit
            )

            assert lines_of(pages) == kept, (narrowed, scan_limit)


ANSWERED = {ActivityEvent.AMOEBA_ANSWERED, ActivityEvent.PM_ANSWERED}


@pytest.mark.parametrize(
    ("through", "cases_through", "read", "count"),
    [
        (None, None, ANSWERED | {ActivityEvent.CASE_OPENED}, 4),
        (None, 2, ANSWERED, 2),
        (2, None, {ActivityEvent.CASE_OPENED}, 2),
        (2, 2, set[ActivityEvent](), 0),
    ],
    ids=["both", "answers", "cases", "neither"],
)
def test_unread_reads_only_the_sources_that_have_some(
    store: Store,
    through: int | None,
    cases_through: int | None,
    read: set[ActivityEvent],
    count: int,
) -> None:
    """Of the cases it keeps the two that were decided, the declined one too."""
    lines = seed_every_event(store)
    advance_markers(store, through=through, cases_through=cases_through)
    with store.read() as transaction:
        narrowed = ActivityFilter(unread=unread_records(transaction))

    pages = read_to_the_end(store, narrowed=narrowed, page_size=2)

    assert {each.event for each in SOURCES if not narrowed.rules_out(each)} == read
    found = lines_of(pages)
    assert {event for event, *_ in found} == read
    assert len(found) == count
    assert found == [each for each in expected(lines) if each in found]


def test_a_match_behind_the_scan_limit_is_on_a_later_page(world: Store) -> None:
    with world.write() as transaction:
        note(transaction, "wanted", TWO, at(0), member=BOTH, delivered=[BOTH])
        for minute in range(1, 6):
            note(transaction, f"n{minute}", ONE, at(minute), member=GONE, delivered=[])

    first = read_page(world, narrowed=ActivityFilter(member=TWO), scan_limit=5)
    assert first.lines == ()
    assert first.next is not None

    second = read_page(
        world, first.next, narrowed=ActivityFilter(member=TWO), scan_limit=5
    )
    assert [line.position.key for line in second.lines] == ["wanted"]
    assert second.next is None


def test_a_source_the_filter_rules_out_never_stops_the_read(world: Store) -> None:
    with world.write() as transaction:
        for minute in range(1, 6):
            note(transaction, f"n{minute}", ONE, at(minute), member=GONE, delivered=[])
        ruling = give(transaction, "Use tabs", at(0))

    page = read_page(
        world, narrowed=ActivityFilter(kind=ActivityKind.STANDING), scan_limit=3
    )

    assert [line.position.key for line in page.lines] == [ruling]
    assert page.next is None


# --- which machines are known -----------------------------------------------------


@pytest.mark.parametrize("left", ["report", "words", "message", "case"])
def test_a_machine_is_known_while_it_is_registered_or_something_names_it(
    world: Store, left: str
) -> None:
    with write_on(world, OLD) as transaction:
        if left == "report":
            report_session(transaction, "s-1", ONE, START)
        elif left == "words":
            say(transaction, "entry-1", START)
        elif left == "message":
            message_to(transaction, "Friday", START, machine=OLD)
        else:
            add_case(transaction, CaseState.SETTLED, START, machine=OLD)
    remove_old_machine(world, at(1))

    with world.read() as transaction:
        assert machine_is_known(transaction, LOCAL)
        assert machine_is_known(transaction, OLD)
        assert not machine_is_known(transaction, "nowhere")


def test_a_removed_machine_that_nothing_names_is_not_known(world: Store) -> None:
    remove_old_machine(world, at(1))

    with world.read() as transaction:
        assert not machine_is_known(transaction, OLD)


def test_every_kind_has_an_event() -> None:
    assert set(KIND_OF_EVENT.values()) == set(ActivityKind)
