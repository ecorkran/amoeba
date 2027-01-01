"""``answer`` for a case, from the page, a terminal and MCP (slice 324, D4, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.question_support import MEMBER_ID, NOW

from amoeba.operations.answer_case import AnsweredCase
from amoeba.operations.case_recommendation import TAKEN_OPENING
from amoeba.operations.decisions import decisions
from amoeba.operations.errors import NOT_WAITING, CallRefused
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_values import (
    CaseClosedReason,
)
from amoeba.store.questions import pm_precedent
from amoeba.store.said import get_said
from amoeba.store.session_notices import notices_of_session
from amoeba.store.sessions import delete_session
from amoeba.store.user_messages import user_message
from amoeba.store.vocabulary import (
    Door,
    NoticeEvent,
    SaidSource,
    SessionState,
    UserMessageState,
)
from amoeba.wire.times import DOOR_VERSION
from operations.answer_case_rig import (
    QUESTION,
    RECOMMENDED,
    SESSION,
    TEXT,
    answer,
    answered,
    asks_to_decide,
    case_of,
    count,
    session_reports,
)
from operations.needs_you_rig import ASKED, asks, entries_in
from operations.work_support import CONFIG, Rig, open_rig

MACHINE_DOORS = pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
EVERY_DOOR = pytest.mark.parametrize("door", list(Door))
STALE = timedelta(seconds=CONFIG.session_stale_seconds)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


# --- from the page -------------------------------------------------------------


def test_an_answer_on_the_page_is_recorded_as_his_and_sent_to_the_session(
    rig: Rig,
) -> None:
    number = asks_to_decide(rig)
    session_reports(rig, push_confirmed_at=NOW)

    done = answered(rig, case=number)

    assert done == AnsweredCase(number, 1, TEXT, Writing.TOLD_AT_ONCE, "user:1", False)
    case = case_of(rig, number)
    assert case.status.closed_reason is CaseClosedReason.ANSWERED
    assert (case.closed_said, case.closed_words) == (1, TEXT)
    assert case.closed_via is Door.PAGE
    assert not case.took_recommendation
    with rig.store.read() as transaction:
        record = get_said(transaction, 1, rig.now)
        message = user_message(transaction, "user:1", rig.now, STALE.total_seconds())
        delivered = transaction.execute(
            "SELECT member_id, session_id, message_id, event FROM deliveries"
        ).fetchall()
    assert record is not None and message is not None
    assert (record.text, record.question, record.source) == (
        TEXT,
        QUESTION,
        SaidSource.PAGE,
    )
    assert (message.text, message.question, message.case_id) == (TEXT, QUESTION, number)
    assert (message.key, message.session_id) == (record.entry_uuid, SESSION)
    assert delivered == [(MEMBER_ID, SESSION, "user:1", "sent")]
    # Neither the question nor the window that asked it.
    assert entries_in(rig) == ()


def test_a_session_that_has_confirmed_no_push_reads_it_when_it_checks(rig: Rig) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)

    done = answered(rig, case=number)

    assert (done.writing, done.message) == (Writing.WHEN_IT_CHECKS, "user:1")


def test_do_this_is_the_whole_recommendation_in_his_name(rig: Rig) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)

    done = answered(rig, case=number, text=None, recommended=True)

    assert done.words == f"{TAKEN_OPENING}{RECOMMENDED}"
    case = case_of(rig, number)
    assert (case.closed_words, case.took_recommendation) == (done.words, True)
    with rig.store.read() as transaction:
        record = get_said(transaction, 1, rig.now)
    assert record is not None and record.text == done.words


def test_an_open_case_from_before_the_judge_said_what_it_needs(rig: Rig) -> None:
    number = asks(rig)

    answered(rig, case=number)

    with rig.store.read() as transaction:
        record = get_said(transaction, 1, rig.now)
    assert record is not None and record.question == ASKED


def test_two_cases_of_one_session_are_answered_each_by_its_own(rig: Rig) -> None:
    first, second = asks_to_decide(rig), asks_to_decide(rig)
    session_reports(rig)

    answered(rig, case=first)

    (left,) = entries_in(rig)
    assert left.case is not None and left.case.case == second
    assert answered(rig, case=second).message == "user:2"
    assert entries_in(rig) == ()


def test_a_second_press_is_not_waiting_and_writes_nothing(rig: Rig) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)
    answered(rig, case=number)

    with pytest.raises(CallRefused) as refused:
        answer(rig, case=number, text="again")

    assert refused.value.code == NOT_WAITING
    assert (count(rig.store, "said_records"), count(rig.store, "messages")) == (1, 1)


# --- whether the session is told ------------------------------------------------


@EVERY_DOOR
@pytest.mark.parametrize("push", [None, NOW])
def test_a_session_on_another_door_version_is_not_told(
    rig: Rig, door: Door, push: object
) -> None:
    number = asks_to_decide(rig)
    session_reports(
        rig, door_version=DOOR_VERSION - 1, push_confirmed_at=NOW if push else None
    )

    done = answered(rig, door, case=number)

    assert (done.writing, done.message) == (Writing.BEHIND, None)
    assert count(rig.store, "messages") == 0
    (window,) = entries_in(rig)
    assert window.kind is NeedsYouKind.SESSION


@EVERY_DOOR
def test_a_session_that_ended_since_the_list_was_read_is_not_told(
    rig: Rig, door: Door
) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)
    assert len(entries_in(rig)) == 1
    with rig.store.write() as transaction:
        delete_session(transaction, SESSION)

    done = answered(rig, door, case=number)

    assert (done.writing, done.message) == (Writing.ENDED, None)
    assert count(rig.store, "messages") == 0
    assert case_of(rig, number).status.closed_reason is CaseClosedReason.ANSWERED


def test_a_laptop_that_slept_is_listed_when_it_wakes(rig: Rig) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)
    rig.advance(STALE + timedelta(minutes=5))
    assert answered(rig, case=number).writing is Writing.ENDED
    assert entries_in(rig) == ()

    session_reports(rig)

    (window,) = entries_in(rig)
    assert window.kind is NeedsYouKind.SESSION


def test_a_session_that_ends_before_it_answers_leaves_the_message_to_him(
    rig: Rig,
) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)
    answered(rig, case=number)
    with rig.store.write() as transaction:
        delete_session(transaction, SESSION)

    (entry,) = entries_in(rig)

    assert entry.kind is NeedsYouKind.UNDELIVERED_MESSAGE
    assert entry.message is not None
    message = entry.message
    assert message.state is UserMessageState.UNDELIVERED
    assert (message.text, message.question, message.case) == (TEXT, QUESTION, number)


# --- from a terminal and over MCP -----------------------------------------------


@MACHINE_DOORS
def test_an_answer_from_elsewhere_is_no_record_and_tells_the_session_by_a_notice(
    rig: Rig, door: Door
) -> None:
    number = asks_to_decide(rig)
    session_reports(rig)

    done = answered(rig, door, case=number)

    notice_id = f"case:{number}:answered"
    assert done == AnsweredCase(
        number, None, TEXT, Writing.WHEN_IT_CHECKS, notice_id, False
    )
    case = case_of(rig, number)
    assert (case.closed_said, case.closed_words, case.closed_via) == (None, TEXT, door)
    assert count(rig.store, "said_records") == 0
    with rig.store.read() as transaction:
        (stored,) = notices_of_session(transaction, SESSION, None)
    assert stored.message_id == notice_id
    assert stored.notice.event is NoticeEvent.ANSWERED
    assert (stored.notice.question, stored.notice.words) == (QUESTION, TEXT)
    assert entries_in(rig) == ()


@MACHINE_DOORS
def test_only_the_page_counts_a_recommendation_as_taken(rig: Rig, door: Door) -> None:
    number = asks_to_decide(rig)

    done = answered(rig, door, case=number, text=None, recommended=True)

    assert done.words == f"{TAKEN_OPENING}{RECOMMENDED}"
    assert not case_of(rig, number).took_recommendation


@EVERY_DOOR
def test_an_answer_to_a_case_is_no_precedent(rig: Rig, door: Door) -> None:
    number = asks_to_decide(rig)
    session_reports(rig, SessionState.WAITING)

    answered(rig, door, case=number)

    assert count(rig.store, "answers") == 0
    listed = decisions(rig.store, {}, now=rig.now)
    assert (listed.records, listed.cases) == ((), ())
    with rig.store.read() as transaction:
        assert pm_precedent(transaction, MEMBER_ID) == ()
