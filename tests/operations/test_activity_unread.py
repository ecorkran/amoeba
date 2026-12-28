"""``activity`` with ``unread``: the answers above the PM's marker (slice 384, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.activity_rows import amoeba_answers, ask, give, key_of, pm_answers
from store.activity_world import ALPHA, BETA, LOCAL, ONE, TWO, at

from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.activity_models import ActivityRejection, ActivityResult
from amoeba.operations.decisions import decisions
from amoeba.operations.mark_read import MarkReadOutcome, mark_read
from amoeba.store.activity import ACTIVITY_SCAN_LIMIT
from amoeba.store.store import Store
from operations.activity_rig import (
    ask_activity,
    assert_rejected,
    ids,
    listed,
    world_store,
)


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


def _answer(store: Store, number: int, member: str = ONE) -> int:
    """One answer, by Amoeba or by the PM in turn, at the minute ``number``."""
    with store.write() as transaction:
        key = ask(transaction, key_of(number), member, at(number))
        write = amoeba_answers if number % 2 else pm_answers
        return write(transaction, key, at(number))


def _mark(store: Store, through: int | None) -> None:
    assert mark_read(store, {"through": through}).outcome is MarkReadOutcome.MOVED


def _unread(store: Store, **document: object) -> ActivityResult:
    return listed(store, unread=True, **document)


def test_the_unread_lines_are_the_records_decisions_lists(world: Store) -> None:
    seqs = [_answer(world, number) for number in range(1, 7)]
    with world.write() as transaction:
        give(transaction, "Use tabs", at(9))
    _mark(world, seqs[1])

    result = _unread(world)

    known = decisions(world, {}, now=at(0))
    assert ids(result) == [str(record.seq) for record in reversed(known.records)]
    assert result.unread_count == len(known.records) == 4
    assert result.read_through == known.read_through == seqs[-1]
    assert result.marker == known.marker == seqs[1]


def test_more_than_a_page_is_counted_and_read_through_as_a_whole(
    world: Store,
) -> None:
    seqs = [_answer(world, number) for number in range(1, ACTIVITY_PAGE_SIZE + 4)]

    first = _unread(world)
    second = _unread(world, before=first.next)

    assert ids(first) + ids(second) == [str(seq) for seq in reversed(seqs)]
    assert first.unread_count == second.unread_count == len(seqs)
    assert first.read_through == seqs[-1]
    # Marking from a later page would pass answers that page did not tell of.
    assert second.read_through is None
    assert second.next is None


def test_read_through_is_the_highest_number_and_not_the_newest_time(
    world: Store,
) -> None:
    _answer(world, 5)
    last = _answer(world, 2)

    result = _unread(world)

    assert ids(result)[0] != str(last)
    assert result.read_through == last


def test_an_answer_recorded_after_the_read_stays_unread(world: Store) -> None:
    _answer(world, 1)
    seen = _unread(world)
    later = _answer(world, 2)

    _mark(world, seen.read_through)

    assert ids(_unread(world)) == [str(later)]


def test_with_none_unread_there_is_nothing_to_mark(world: Store) -> None:
    """Also with more read answers than a source looks at in one read."""
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(0))
        last, *_ = [
            pm_answers(transaction, key, at(number / 60))
            for number in range(ACTIVITY_SCAN_LIMIT + 1)
        ][::-1]
    _mark(world, last)

    result = _unread(world)

    assert result.lines == ()
    assert result.next is None
    assert result.unread_count == 0
    assert result.read_through is None
    assert result.marker == last

    newest = _answer(world, 200)
    one = _unread(world)
    assert ids(one) == [str(newest)]
    assert one.next is None


@pytest.mark.parametrize(
    ("narrowed", "kept"),
    [
        ({"program": ALPHA}, [1, 2]),
        ({"program": BETA}, [3]),
        ({"member": TWO}, [3]),
        ({"kind": "amoeba_answer"}, [1, 3]),
        ({"kind": "pm_answer"}, [2]),
    ],
    ids=str,
)
def test_a_filter_narrows_the_lines_and_not_the_count(
    world: Store, narrowed: dict[str, object], kept: list[int]
) -> None:
    seqs = {
        number: _answer(world, number, TWO if number == 3 else ONE)
        for number in (1, 2, 3)
    }

    result = _unread(world, **narrowed)

    assert ids(result) == [str(seqs[number]) for number in reversed(kept)]
    assert result.unread_count == 3
    assert result.read_through is None


@pytest.mark.parametrize(
    "document",
    [
        {"unread": True, "machine": LOCAL},
        {"unread": True, "kind": "note"},
        {"unread": False},
        {"unread": "yes"},
    ],
    ids=str,
)
def test_unread_that_can_match_nothing_is_malformed(
    world: Store, document: dict[str, object]
) -> None:
    assert_rejected(
        ask_activity(world, **document), ActivityRejection.MALFORMED, "unread"
    )


def test_without_unread_nothing_is_said_of_the_marker(world: Store) -> None:
    _answer(world, 1)

    result = listed(world)

    assert (result.marker, result.unread_count, result.read_through) == (
        None,
        None,
        None,
    )
