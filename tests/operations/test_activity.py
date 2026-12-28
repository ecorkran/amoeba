"""What ``activity`` is asked, and what it says beside its lines (slice 384)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from store.activity_cases import add_case
from store.activity_messages import message_to
from store.activity_rows import WakeTimes, give, note, say, send, start_wake
from store.activity_support import seed_every_event
from store.activity_world import (
    ALPHA,
    DESKTOP,
    GONE,
    HEIR,
    LOCAL,
    ONE,
    READ_AT,
    REUSED_NAME,
    TWO,
    at,
)

from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.activity_models import ActivityOutcome, ActivityRejection
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.store.case_values import CaseState
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityKind
from operations.activity_rig import (
    ask_activity,
    assert_rejected,
    empty_store,
    ids,
    listed,
    world_store,
)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with empty_store(tmp_path) as opened:
        yield opened


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


# --- pages ----------------------------------------------------------------------


def test_an_empty_store_is_listed_with_no_line(store: Store) -> None:
    result = listed(store)

    assert result.lines == ()
    assert result.next is None
    assert result.notice is None


def test_next_is_what_before_takes(world: Store) -> None:
    with world.write() as transaction:
        given = [
            str(give(transaction, f"ruling {number}", at(number)))
            for number in range(ACTIVITY_PAGE_SIZE + 2)
        ]

    first = listed(world)
    second = listed(world, before=first.next)

    assert ids(first) == given[:1:-1]
    assert ids(second) == [given[1], given[0]]
    assert second.next is None


def test_a_before_with_z_is_the_same_place(world: Store) -> None:
    with world.write() as transaction:
        for minute in range(3):
            send(transaction, f"ask-{minute}", ONE, TWO, at(minute))
    stored = f"{at(1).isoformat()},request_sent,ask-1"
    typed = stored.replace("+00:00", "Z")
    assert typed != stored

    assert ids(listed(world, before=typed)) == ["ask-0"]
    assert listed(world, before=typed) == listed(world, before=stored)


# --- what is refused ---------------------------------------------------------------


@pytest.mark.parametrize(
    "document",
    [
        {"before": "yesterday"},
        {"before": "2026-12-20T10:00:00Z,request_vanished,ask-1"},
        {"before": "2026-12-20T10:00:00,request_sent,ask-1"},
        {"before": "soon,request_sent,ask-1"},
        {"before": "2026-12-20T10:00:00Z,standing_given,first"},
        {"before": 5},
        {"kind": "rumour"},
        {"program": " "},
        {"page": 2},
    ],
    ids=str,
)
def test_a_malformed_request_is_refused(
    store: Store, document: dict[str, object]
) -> None:
    (field,) = document
    assert_rejected(ask_activity(store, **document), ActivityRejection.MALFORMED, field)


@pytest.mark.parametrize(
    ("field", "rejection"),
    [
        ("program", ActivityRejection.UNKNOWN_PROGRAM),
        ("member", ActivityRejection.UNKNOWN_MEMBER),
        ("machine", ActivityRejection.UNKNOWN_MACHINE),
    ],
)
def test_a_filter_that_names_nothing_known_is_refused(
    world: Store, field: str, rejection: ActivityRejection
) -> None:
    result = ask_activity(world, **{field: "nobody"})

    assert_rejected(result, rejection, "nobody")


# --- filters -----------------------------------------------------------------------


def test_filters_narrow_together(store: Store) -> None:
    seed_every_event(store)

    result = listed(store, member=TWO, machine=DESKTOP, kind="report")
    assert [line.text for line in result.lines] == ["line of s-1"]
    assert ids(listed(store, program=ALPHA, kind="standing")) == ["3", "2", "1"]


def test_a_kind_with_no_machine_is_an_empty_list(store: Store) -> None:
    seed_every_event(store)

    assert listed(store, machine=LOCAL, kind="note").lines == ()


def test_a_member_is_found_by_its_name_in_any_case(world: Store) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", ONE, HEIR, at(1))
        send(transaction, "ask-2", TWO, HEIR, at(2))

    assert ids(listed(world, member="ONE")) == ["ask-1"]


def test_a_removed_members_old_name_is_the_member_that_has_it_now(
    world: Store,
) -> None:
    with world.write() as transaction:
        send(transaction, "to-gone", ONE, GONE, at(1))
        send(transaction, "to-heir", ONE, HEIR, at(2))

    assert ids(listed(world, member=REUSED_NAME)) == ["to-heir"]
    assert ids(listed(world, member=GONE)) == ["to-gone"]


# --- the notice ----------------------------------------------------------------------


def _note(transaction: Transaction) -> None:
    note(transaction, "note-1", ONE, at(1), member=TWO, delivered=[TWO])


def _words(transaction: Transaction) -> None:
    say(transaction, "entry-1", at(2))


def _message(transaction: Transaction) -> None:
    message_to(transaction, "Friday", at(5))


def _case(transaction: Transaction) -> None:
    add_case(transaction, CaseState.SETTLED, at(6))


def _own(transaction: Transaction) -> None:
    give(transaction, "Use tabs", at(3))
    start_wake(transaction, "wake-1", ONE, WakeTimes(at(4), READ_AT))


@pytest.mark.parametrize(
    ("writers", "notice"),
    [
        ([_note], QUOTED_DATA_NOTICE),
        ([_words], SAID_NOTICE),
        ([_note, _words], f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"),
        ([_message], f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"),
        ([_case], f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"),
        ([_own], None),
    ],
    ids=["agents", "words", "both", "message", "case", "neither"],
)
def test_the_notice_says_whose_text_is_shown(
    world: Store,
    writers: list[Callable[[Transaction], None]],
    notice: str | None,
) -> None:
    with world.write() as transaction:
        for write in writers:
            write(transaction)

    result = listed(world)
    assert result.lines
    assert result.notice == notice


def test_every_kind_can_be_asked_for(store: Store) -> None:
    seed_every_event(store)

    for kind in ActivityKind:
        result = ask_activity(store, kind=kind.value)
        assert result.outcome is ActivityOutcome.LISTED
        assert {line.kind for line in result.lines} == {kind}
