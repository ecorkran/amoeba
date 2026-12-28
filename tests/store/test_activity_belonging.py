"""Which members, programs and machines a line of the activity belongs to (384 D3)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.activity import ActivityFilter
from amoeba.store.activity_lines import ActivityLine
from amoeba.store.checkouts import delete_checkouts_of_member
from amoeba.store.programs import remove_member
from amoeba.store.standing import withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityKind
from store.activity_rows import WakeTimes, give, note, report_session, say, send
from store.activity_rows import start_wake as wake
from store.activity_support import (
    read_page,
    seed_every_event,
)
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    GONE,
    HEIR,
    LOCAL,
    OLD,
    ONE,
    PROGRAMS_OF,
    TWO,
    at,
    build_world,
    remove_old_machine,
    write_on,
)
from store.seed import insert_membership


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def world(store: Store) -> Store:
    build_world(store)
    return store


def _listed(store: Store, narrowed: ActivityFilter) -> tuple[ActivityLine, ...]:
    return read_page(store, narrowed=narrowed).lines


def _keys(store: Store, narrowed: ActivityFilter) -> list[object]:
    return [line.position.key for line in _listed(store, narrowed)]


# --- members and programs -------------------------------------------------------


def test_a_member_in_two_programs_is_listed_once_under_each(world: Store) -> None:
    with world.write() as transaction:
        note(transaction, "note-1", BOTH, at(1), member=BOTH, delivered=[BOTH])

    for program in (ALPHA, BETA):
        assert _keys(world, ActivityFilter(program=program)) == ["note-1"]


def test_a_request_between_two_programs_is_under_both(world: Store) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", ONE, TWO, at(1))

    for program in (ALPHA, BETA):
        assert _keys(world, ActivityFilter(program=program)) == ["ask-1"]


def test_a_program_note_is_a_delivered_members_and_not_a_later_ones(
    world: Store,
) -> None:
    with world.write() as transaction:
        note(transaction, "note-1", BOTH, at(1), program=ALPHA, delivered=[ONE])
        insert_membership(transaction, member_id=TWO, program_id=ALPHA, added_at=at(2))

    assert _keys(world, ActivityFilter(member=ONE)) == ["note-1"]
    assert _keys(world, ActivityFilter(member=TWO)) == []


def test_a_standing_answer_for_all_is_under_everyone(world: Store) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(1))

    for member in PROGRAMS_OF:
        assert _keys(world, ActivityFilter(member=member)) == [ruling]
    for program in (ALPHA, BETA):
        assert _keys(world, ActivityFilter(program=program)) == [ruling]


def test_a_standing_answer_for_a_program_is_not_under_a_members_other_one(
    world: Store,
) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(1), program=ALPHA)

    assert _keys(world, ActivityFilter(member=BOTH)) == [ruling]
    assert _keys(world, ActivityFilter(program=ALPHA)) == [ruling]
    assert _keys(world, ActivityFilter(program=BETA)) == []


def test_a_standing_answer_is_under_a_member_that_joined_after_it(
    world: Store,
) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(1), program=ALPHA)
        insert_membership(transaction, member_id=TWO, program_id=ALPHA, added_at=at(2))

    assert _keys(world, ActivityFilter(member=TWO)) == [ruling]


def test_a_withdrawn_standing_answer_is_still_under_whom_it_reached(
    world: Store,
) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(1), program=ALPHA)
        withdraw_standing(transaction, ruling, "Spaces now", at(2))

    assert _keys(world, ActivityFilter(member=ONE)) == [ruling]


def test_a_removed_member_keeps_its_lines_and_its_programs_rulings(
    world: Store,
) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", GONE, TWO, at(1))
        send(transaction, "ask-2", HEIR, TWO, at(2))
        ruling = give(transaction, "Use tabs", at(3), program=ALPHA)

    assert _keys(world, ActivityFilter(member=GONE)) == [ruling, "ask-1"]
    assert _keys(world, ActivityFilter(member=HEIR)) == ["ask-2"]


# --- machines -------------------------------------------------------------------


def test_a_kind_with_no_machine_is_an_empty_list(store: Store) -> None:
    seed_every_event(store)

    for kind in set(ActivityKind) - {
        ActivityKind.WAKE,
        ActivityKind.REPORT,
        ActivityKind.SAID,
        ActivityKind.MESSAGE,
        ActivityKind.CASE,
    }:
        page = read_page(store, narrowed=ActivityFilter(kind=kind, machine=LOCAL))
        assert page.lines == ()
        assert page.next is None


def test_a_removed_machine_is_found_by_its_name_but_for_its_wakes(
    world: Store,
) -> None:
    with write_on(world, OLD) as transaction:
        wake(transaction, "wake-1", ONE, WakeTimes(at(1), at(2)))
        report = report_session(transaction, "s-1", ONE, at(3))
        words = say(transaction, "entry-1", at(4))
    remove_old_machine(world, at(5))

    assert _keys(world, ActivityFilter(machine=OLD)) == [words, report]
    (woken,) = _listed(world, ActivityFilter(kind=ActivityKind.WAKE))
    assert woken.machine is None


def test_one_project_id_on_two_machines_is_each_machines_member(world: Store) -> None:
    with world.write() as transaction:
        here = say(transaction, "entry-1", at(1))
    with write_on(world, DESKTOP) as transaction:
        there = say(transaction, "entry-2", at(2))

    assert _keys(world, ActivityFilter(member=ONE)) == [here]
    assert _keys(world, ActivityFilter(member=TWO)) == [there]


# --- words of no member -----------------------------------------------------------


def _assert_of_no_member(store: Store, words: int) -> None:
    (line,) = _listed(store, ActivityFilter())
    assert line.position.key == words
    assert line.member_id is None
    for program in (ALPHA, BETA):
        assert _keys(store, ActivityFilter(program=program)) == []


def test_words_in_a_directory_of_no_member(world: Store) -> None:
    with world.write() as transaction:
        words = say(transaction, "entry-1", at(1), project="cf-nobody")

    _assert_of_no_member(world, words)


def test_words_in_a_removed_members_checkout(world: Store) -> None:
    with world.write() as transaction:
        words = say(transaction, "entry-1", at(1))
        # As ``set_up`` with ``remove`` does.
        delete_checkouts_of_member(transaction, ONE)
        assert remove_member(transaction, ONE, at(2))

    _assert_of_no_member(world, words)
