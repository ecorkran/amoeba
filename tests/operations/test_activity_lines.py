"""What each line of ``activity`` holds (slice 384, API Contracts)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.activity_rows import (
    TTL,
    WakeTimes,
    amoeba_answers,
    ask,
    give,
    key_of,
    pm_answers,
    say,
    send,
    start_wake,
)
from store.activity_world import (
    ONE,
    READ_AT,
    TWO,
    at,
)
from store.question_support import ANSWERING_RUN
from store.user_message_support import STALE_SECONDS

from amoeba.operations.activity_lines import CUT_MARK
from amoeba.store.answer_values import DeclineReason
from amoeba.store.answers import record_resume, retract_answer
from amoeba.store.message_sweep import sweep
from amoeba.store.questions import settle_waiting
from amoeba.store.sql_activity_columns import LINE_TEXT_MAX_CHARS
from amoeba.store.standing import withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import (
    ActivityEvent,
    ResumeOutcome,
    WakeOutcome,
)
from amoeba.store.wakes import finish_wake
from operations.activity_rig import listed, the_line, world_store

EVENT = ActivityEvent
KEEP_DAYS = 30


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


def test_a_line_has_its_events_time(world: Store) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", ONE, TWO, at(1.5))

    assert the_line(world, EVENT.REQUEST_SENT).at == at(1.5)


# --- what has become of a record --------------------------------------------------


def test_an_open_request_past_its_time_is_expired_before_the_sweep(
    world: Store,
) -> None:
    with world.write() as transaction:
        send(transaction, "ask-1", ONE, TWO, at(0))
    ends = at(0) + TTL

    before = listed(world, ends - timedelta(seconds=1))
    assert [line.state for line in before.lines] == ["open"]
    unswept = listed(world, ends)
    assert [line.state for line in unswept.lines] == ["expired"]

    with world.write() as transaction:
        sweep(transaction, ends, KEEP_DAYS, STALE_SECONDS)
    swept = listed(world, ends)
    assert [line.event for line in swept.lines] == [
        EVENT.REQUEST_ENDED,
        EVENT.REQUEST_SENT,
    ]
    assert {line.state for line in swept.lines} == {"expired"}


def test_a_wake_runs_until_its_deadline_and_is_overdue_from_it(world: Store) -> None:
    with world.write() as transaction:
        start_wake(transaction, "wake-1", ONE, WakeTimes(at(0), at(10)))

    assert the_line(world, EVENT.WAKE_STARTED, at(9)).state == "running"
    assert the_line(world, EVENT.WAKE_STARTED, at(10)).state == "overdue"


def test_a_failed_wake_says_why(world: Store) -> None:
    with world.write() as transaction:
        start_wake(transaction, "wake-1", ONE, WakeTimes(at(0), at(10)))
        finish_wake(
            transaction,
            "wake-1",
            WakeOutcome.START_FAILED,
            None,
            "no such script",
            at(1),
        )

    line = the_line(world, EVENT.WAKE_STARTED)
    assert (line.state, line.detail) == ("start_failed", "no such script")


def test_a_refused_answer_says_why(world: Store) -> None:
    with world.write() as transaction:
        seq = amoeba_answers(
            transaction, ask(transaction, key_of(1), ONE, at(0)), at(1)
        )
        record_resume(
            transaction,
            seq,
            ResumeOutcome.REFUSED,
            detail="the run moved on",
            log=None,
            at=at(2),
            claim_id=None,
        )

    line = the_line(world, EVENT.AMOEBA_ANSWERED)
    assert (line.state, line.detail) == ("refused", "the run moved on")


def test_a_retracted_answer_says_so_with_its_reason(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(0))
        seq = pm_answers(transaction, key, at(1))
        assert retract_answer(transaction, seq, "I misread it", now=at(2))

    line = the_line(world, EVENT.PM_ANSWERED)
    assert (line.state, line.detail) == ("retracted", "I misread it")


def test_a_withdrawn_standing_answer_says_so_with_its_reason(world: Store) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(0))
        withdraw_standing(transaction, ruling, "Spaces now", at(1))

    line = the_line(world, EVENT.STANDING_GIVEN)
    assert (line.state, line.detail) == ("withdrawn", "Spaces now")


def test_a_question_amoeba_declined_says_why(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(0))
        assert settle_waiting(
            transaction,
            key,
            ANSWERING_RUN,
            reason=DeclineReason.SOURCES_MISSING,
            detail=None,
            evidence=None,
            now=at(1),
        )

    line = the_line(world, EVENT.QUESTION_ASKED)
    assert (line.state, line.detail) == (
        "waiting_on_pm",
        DeclineReason.SOURCES_MISSING.value,
    )


# --- cut texts ----------------------------------------------------------------------

WHOLE = "a" * (LINE_TEXT_MAX_CHARS - 1) + "z"


def test_a_text_is_whole_at_the_limit_and_cut_past_it(world: Store) -> None:
    with world.write() as transaction:
        give(transaction, WHOLE, at(0))
        give(transaction, WHOLE + "!", at(1))

    cut, whole = listed(world).lines
    assert (whole.text, whole.text_cut) == (WHOLE, False)
    assert (cut.text, cut.text_cut) == (WHOLE + CUT_MARK, True)


def test_what_the_words_answer_keeps_its_end(world: Store) -> None:
    question = "x" + WHOLE
    with world.write() as transaction:
        say(transaction, "entry-1", at(0), question=question)

    line = the_line(world, EVENT.USER_SAID)
    assert line.about == CUT_MARK + WHOLE
    assert line.text == "Yes, go on"
    assert line.text_cut


def test_words_with_nothing_before_them_are_not_cut(world: Store) -> None:
    with world.write() as transaction:
        say(transaction, "entry-1", at(0), question=None)

    line = the_line(world, EVENT.USER_SAID)
    assert line.about is None
    assert not line.text_cut


def test_a_long_reason_is_cut_too(world: Store) -> None:
    with world.write() as transaction:
        ruling = give(transaction, "Use tabs", at(0))
        withdraw_standing(transaction, ruling, WHOLE + "!", at(1))

    line = the_line(world, EVENT.STANDING_GIVEN, READ_AT)
    assert line.detail == WHOLE + CUT_MARK
    assert not line.text_cut
