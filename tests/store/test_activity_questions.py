"""Questions, recorded words and what a line holds in the activity list (384 D1, D5),
through the functions that write each."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.activity_lines import ActivityLine, WakeFacts
from amoeba.store.answer_values import DeclineReason
from amoeba.store.held_questions import (
    HeldQuestion,
    claim_held,
    insert_held,
    settle_held_waiting,
)
from amoeba.store.models import QuestionKey
from amoeba.store.questions import settle_waiting
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityEvent, WakeOutcome
from store.activity_rows import (
    amoeba_answers,
    as_key,
    ask,
    commit_of,
    dismiss,
    key_of,
    note,
    pm_answers,
    report_session,
    say,
)
from store.activity_support import (
    identities,
    read_page,
    seed_every_event,
)
from store.activity_world import (
    ONE,
    READ_AT,
    TWO,
    at,
    build_world,
)
from store.question_support import ANSWERING_RUN, PASSAGE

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


# --- questions ------------------------------------------------------------------


def _decline(transaction: Transaction, key: QuestionKey, now: datetime) -> None:
    assert settle_waiting(
        transaction,
        key,
        ANSWERING_RUN,
        reason=DeclineReason.CHECK_SAID_NO,
        detail=None,
        evidence=None,
        now=now,
    )


def test_a_question_amoeba_answers_is_the_answers_line(world: Store) -> None:
    with world.write() as transaction:
        amoeba_answers(transaction, ask(transaction, key_of(1), ONE, at(1)), at(2))

    (line,) = _lines(world)
    assert line.event is ActivityEvent.AMOEBA_ANSWERED
    assert line.about == "What is the file length limit?"


def test_a_declined_question_the_pm_answers_is_two_lines(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(1))
        _decline(transaction, key, at(2))
        pm_answers(transaction, key, at(3))

    assert _events(world) == _at(
        (ActivityEvent.PM_ANSWERED, at(3)), (ActivityEvent.QUESTION_ASKED, at(1))
    )


def test_the_pms_answer_over_amoebas_is_two_answers(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(1))
        amoeba_answers(transaction, key, at(2))
        pm_answers(transaction, key, at(3))

    assert _events(world) == _at(
        (ActivityEvent.PM_ANSWERED, at(3)), (ActivityEvent.AMOEBA_ANSWERED, at(2))
    )


def test_a_dismissed_question_answered_after_all_loses_its_closing_line(
    world: Store,
) -> None:
    asked = (ActivityEvent.QUESTION_ASKED, at(1))
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(1))
        dismiss(transaction, key, at(2))
    assert _events(world) == _at((ActivityEvent.QUESTION_CLOSED, at(2)), asked)

    with world.write() as transaction:
        pm_answers(transaction, key, at(3))
    assert _events(world) == _at((ActivityEvent.PM_ANSWERED, at(3)), asked)


def _hold(transaction: Transaction, key: QuestionKey) -> None:
    held = HeldQuestion(key, ONE, "What did the request add?", "/work/a")
    assert insert_held(transaction, held, HELD_ON, at(1))


def test_a_question_whose_request_is_declined_stays_where_it_was_held(
    world: Store,
) -> None:
    with world.write() as transaction:
        _hold(transaction, key_of(1))
        assert settle_held_waiting(
            transaction,
            key_of(1),
            reason=DeclineReason.REQUEST_DECLINED,
            detail=HELD_ON,
            now=at(2 * DAY),
        )

    assert _events(world) == _at((ActivityEvent.QUESTION_ASKED, at(1)))


def test_a_question_whose_request_is_done_moves_to_when_it_was_taken_up(
    world: Store,
) -> None:
    with world.write() as transaction:
        _hold(transaction, key_of(1))
        assert claim_held(
            transaction,
            key_of(1),
            answering_run_id=ANSWERING_RUN,
            passages=(PASSAGE,),
            slice_label="384 activity",
            source_commit="abc123",
            now=at(2 * DAY),
        )
        _decline(transaction, key_of(1), at(2 * DAY + 1))

    (line,) = _lines(world)
    assert line.position.key == as_key(key_of(1))
    assert line.position.at == encode_timestamp(at(2 * DAY))


# --- recorded words -------------------------------------------------------------


def test_expired_words_are_no_line_before_they_are_deleted(world: Store) -> None:
    with world.write() as transaction:
        say(transaction, "entry-1", at(1), expires_at=READ_AT)
        kept = say(transaction, "entry-2", at(2))

    assert identities(_lines(world)) == [
        (ActivityEvent.USER_SAID, kept, encode_timestamp(at(2)))
    ]


def test_words_have_the_session_of_the_newest_report_of_their_conversation(
    world: Store,
) -> None:
    with world.write() as transaction:
        report_session(transaction, "s-old", ONE, at(1), "talk-1")
        report_session(transaction, "s-new", ONE, at(2), "talk-1")
        report_session(transaction, "s-none", ONE, at(2))
        say(transaction, "entry-1", at(3), conversation="talk-1")
        say(transaction, "entry-2", at(4), conversation="talk-2")

    alone, known = _lines(world)[:2]

    assert (alone.position.at, alone.session_id) == (encode_timestamp(at(4)), None)
    assert (known.position.at, known.session_id) == (encode_timestamp(at(3)), "s-new")


# --- what a line holds ----------------------------------------------------------


def test_long_texts_are_read_to_one_character_past_the_cut(world: Store) -> None:
    before = "a" * 500 + "Shall I?"
    with world.write() as transaction:
        note(transaction, "note-1", ONE, at(1), member=TWO, delivered=[TWO])
        say(transaction, "entry-1", at(2), words="b" * 400, question=before)
        say(transaction, "entry-2", at(3), words="Yes", question=None)

    short, long, _ = _lines(world)

    assert (short.text, short.about) == ("Yes", None)
    assert long.text == "b" * 301
    assert long.about == before[-301:]


def test_a_wake_of_a_removed_machine_has_no_machine(store: Store) -> None:
    seed_every_event(store)

    wakes = {
        line.position.key: line
        for line in _lines(store)
        if line.event is ActivityEvent.WAKE_STARTED
    }

    assert (wakes["wake-1"].machine, wakes["wake-2"].machine) == ("desktop", None)
    assert wakes["wake-1"].facts == WakeFacts(WakeOutcome.EXITED, at(75), 0, None)
