"""``activity`` with ``unread``: the answers (slice 384, D4) and the decided cases (320,
D6) above the PM's markers."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.activity_cases import add_case
from store.activity_rows import amoeba_answers, ask, give, key_of, pm_answers
from store.activity_world import ALPHA, BETA, DESKTOP, LOCAL, ONE, TWO, at

from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.activity_models import ActivityRejection, ActivityResult
from amoeba.operations.decisions import decisions
from amoeba.operations.mark_read import MarkReadOutcome, mark_read
from amoeba.store.activity import ACTIVITY_SCAN_LIMIT
from amoeba.store.case_values import CaseState
from amoeba.store.row_values import encode_timestamp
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


def _case(
    store: Store,
    decision_no: int,
    opened: float,
    member: str = ONE,
    *,
    judged: float | None = None,
) -> str:
    """A settled case, as a line names it; judged a minute after it opened unless
    ``judged`` says when."""
    settled = at(opened + 1 if judged is None else judged)
    with store.write() as transaction:
        number = add_case(
            transaction,
            CaseState.SETTLED,
            at(opened),
            member=member,
            changed_at=settled,
            judged_at=encode_timestamp(settled),
            decision_no=decision_no,
        )
    return str(number)


def _mark(store: Store, through: int | None, cases_through: int | None = None) -> None:
    given = {"through": through, "cases_through": cases_through}
    document = {name: number for name, number in given.items() if number is not None}
    assert mark_read(store, document).outcome is MarkReadOutcome.MOVED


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


def test_cases_alone_are_unread_until_their_marker_passes_them(world: Store) -> None:
    with world.write() as transaction:
        add_case(transaction, CaseState.FOR_PM, at(1))
    read = _case(world, 1, 2)
    first, second = _case(world, 2, 3), _case(world, 3, 4)
    _mark(world, None, 1)

    result = _unread(world)

    assert read not in ids(result)
    assert ids(result) == [second, first]
    assert result.unread_count == 2
    assert (result.read_through, result.cases_read_through) == (None, 3)
    assert (result.marker, result.cases_marker) == (0, 1)

    _mark(world, None, result.cases_read_through)
    after = _unread(world)
    assert (after.lines, after.unread_count, after.cases_read_through) == ((), 0, None)


def test_answers_and_cases_are_listed_over_several_pages_in_one_order(
    world: Store,
) -> None:
    expected: list[str] = []
    for number in range(1, ACTIVITY_PAGE_SIZE + 4):
        expected.append(f"case:{_case(world, number, number, judged=100)}")
        answered = _answer(world, number)
        kind = "amoeba_answer" if number % 2 else "pm_answer"
        expected.append(f"{kind}:{answered}")

    pages = [_unread(world)]
    while pages[-1].next is not None:
        pages.append(_unread(world, before=pages[-1].next))

    listed_lines = [line for page in pages for line in page.lines]
    assert len(pages) == 3
    assert sorted(f"{line.kind}:{line.id}" for line in listed_lines) == sorted(expected)
    assert [line.at for line in listed_lines] == sorted(
        (line.at for line in listed_lines), reverse=True
    )
    assert {page.unread_count for page in pages} == {len(expected)}
    known = decisions(world, {}, now=at(0))
    assert pages[0].unread_count == len(known.records) + len(known.cases)
    assert pages[0].read_through == known.read_through
    assert pages[0].cases_read_through == known.cases_read_through
    assert pages[1].read_through is None
    assert pages[1].cases_read_through is None


def test_a_case_opened_before_every_unread_answer_and_settled_after_is_listed(
    world: Store,
) -> None:
    """The list looks back to when it opened, not to when it was decided."""
    early = _case(world, 1, 1, judged=90)
    answered = _answer(world, 60)

    assert ids(_unread(world)) == [str(answered), early]


def test_a_case_settled_after_a_later_one_was_marked_read_is_unread(
    world: Store,
) -> None:
    _case(world, 1, 5)
    _mark(world, None, 1)
    slow = _case(world, 2, 1, judged=9)

    result = _unread(world)

    assert ids(result) == [slow]
    assert [str(case.case) for case in decisions(world, {}, now=at(9)).cases] == [slow]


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
        ({"kind": "case"}, []),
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

    case = _case(world, 1, 0, TWO)

    result = _unread(world, **narrowed)

    with_case = narrowed in ({"program": BETA}, {"member": TWO}, {"kind": "case"})
    assert ids(result) == [
        *(str(seqs[number]) for number in reversed(kept)),
        *([case] if with_case else []),
    ]
    assert result.unread_count == 4
    assert (result.read_through, result.cases_read_through) == (None, None)


@pytest.mark.parametrize(
    "document",
    [
        {"unread": True, "machine": LOCAL},
        {"unread": True, "machine": DESKTOP, "kind": "case"},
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


def test_without_unread_nothing_is_said_of_the_markers(world: Store) -> None:
    _answer(world, 1)
    _case(world, 1, 2)

    result = listed(world)

    assert (
        result.marker,
        result.cases_marker,
        result.unread_count,
        result.read_through,
        result.cases_read_through,
    ) == (None,) * 5
