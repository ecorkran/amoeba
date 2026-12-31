"""``answer`` for a case, from the page, a terminal and MCP (slice 324, D4, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.question_support import MEMBER_ID, NOW

from amoeba.operations.answer import AnswerOutcome, AnswerRejection
from amoeba.operations.answer_case import AnsweredCase
from amoeba.operations.case_recommendation import CASE_ANSWER_MAX_CHARS, TAKEN_OPENING
from amoeba.operations.decisions import decisions
from amoeba.operations.errors import NOT_WAITING, CallRefused
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.questions import pm_precedent
from amoeba.store.row_values import encode_timestamp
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
    SESSION,
    TEXT,
    answer,
    answered,
    case_of,
    count,
    session_reports,
)
from operations.needs_you_rig import ASKED, CASE_WAITS, asks, entries_in
from operations.work_support import CONFIG, Rig, open_rig

RECOMMENDED = "Use the new layout."
MACHINE_DOORS = pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
EVERY_DOOR = pytest.mark.parametrize("door", list(Door))
STALE = timedelta(seconds=CONFIG.session_stale_seconds)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _asks(rig: Rig, recommendation: str | None = RECOMMENDED) -> int:
    return asks(
        rig,
        needs=CaseNeeds.DECISION.value,
        question=QUESTION,
        recommendation=recommendation,
    )


# --- from the page -------------------------------------------------------------


def test_an_answer_on_the_page_is_recorded_as_his_and_sent_to_the_session(
    rig: Rig,
) -> None:
    number = _asks(rig)
    session_reports(rig, push_confirmed_at=NOW)

    done = answered(rig, case=number)

    assert done == AnsweredCase(number, 1, TEXT, Writing.TOLD_AT_ONCE, "user:1")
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
    number = _asks(rig)
    session_reports(rig)

    done = answered(rig, case=number)

    assert (done.writing, done.message) == (Writing.WHEN_IT_CHECKS, "user:1")


def test_do_this_is_the_whole_recommendation_in_his_name(rig: Rig) -> None:
    number = _asks(rig)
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
    first, second = _asks(rig), _asks(rig)
    session_reports(rig)

    answered(rig, case=first)

    (left,) = entries_in(rig)
    assert left.case is not None and left.case.case == second
    assert answered(rig, case=second).message == "user:2"
    assert entries_in(rig) == ()


def test_a_second_press_is_not_waiting_and_writes_nothing(rig: Rig) -> None:
    number = _asks(rig)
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
    number = _asks(rig)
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
    number = _asks(rig)
    session_reports(rig)
    assert len(entries_in(rig)) == 1
    with rig.store.write() as transaction:
        delete_session(transaction, SESSION)

    done = answered(rig, door, case=number)

    assert (done.writing, done.message) == (Writing.ENDED, None)
    assert count(rig.store, "messages") == 0
    assert case_of(rig, number).status.closed_reason is CaseClosedReason.ANSWERED


def test_a_laptop_that_slept_is_listed_when_it_wakes(rig: Rig) -> None:
    number = _asks(rig)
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
    number = _asks(rig)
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
    number = _asks(rig)
    session_reports(rig)

    done = answered(rig, door, case=number)

    notice_id = f"case:{number}:answered"
    assert done == AnsweredCase(number, None, TEXT, Writing.WHEN_IT_CHECKS, notice_id)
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
    number = _asks(rig)

    done = answered(rig, door, case=number, text=None, recommended=True)

    assert done.words == f"{TAKEN_OPENING}{RECOMMENDED}"
    assert not case_of(rig, number).took_recommendation


# --- what is refused ------------------------------------------------------------


@EVERY_DOOR
def test_an_answer_may_have_4000_characters_and_no_more(rig: Rig, door: Door) -> None:
    number = _asks(rig)

    refused = answer(rig, door, case=number, text="x" * (CASE_ANSWER_MAX_CHARS + 1))
    assert (refused.outcome, refused.rejection) == (
        AnswerOutcome.REJECTED,
        AnswerRejection.MALFORMED,
    )
    assert "4000" in refused.problems[0]
    assert case_of(rig, number).status.state is CaseState.FOR_PM

    longest = "x" * CASE_ANSWER_MAX_CHARS
    assert answered(rig, door, case=number, text=longest).words == longest


@pytest.mark.parametrize(
    ("recommendation", "says"),
    [(None, "recommends nothing"), ("x" * CASE_ANSWER_MAX_CHARS, "too long")],
)
@EVERY_DOOR
def test_recommended_needs_a_recommendation_that_an_answer_can_hold(
    rig: Rig, door: Door, recommendation: str | None, says: str
) -> None:
    number = _asks(rig, recommendation)

    refused = answer(rig, door, case=number, text=None, recommended=True)

    assert refused.rejection is AnswerRejection.NO_RECOMMENDATION
    assert says in refused.problems[0]
    assert case_of(rig, number).status.state is CaseState.FOR_PM
    assert count(rig.store, "said_records") == 0


_MARKED = "MARKED-TEXT"
_STATES: list[tuple[CaseState, dict[str, str], str]] = [
    (CaseState.JUDGING, {}, "still judging"),
    (CaseState.SETTLED, {"decision": _MARKED}, "settled"),
    (CaseState.CLOSED, {"closed_reason": "aged"}, "waited too long"),
    (
        CaseState.CLOSED,
        {"closed_reason": "dismissed", "closed_via": "cli"},
        "dismissed",
    ),
]


@pytest.mark.parametrize(("state", "columns", "says"), _STATES)
@MACHINE_DOORS
def test_a_case_that_is_not_his_is_not_open_and_says_what_became_of_it(
    rig: Rig, door: Door, state: CaseState, columns: dict[str, str], says: str
) -> None:
    later = encode_timestamp(rig.now + CASE_WAITS)
    number = asks(rig, state=state, judge_by=later, asked=_MARKED, **columns)

    refused = answer(rig, door, case=number)

    assert refused.rejection is AnswerRejection.NOT_OPEN
    (problem,) = refused.problems
    assert says in problem and f"amoeba activity case:{number}" in problem
    assert _MARKED not in problem
    with pytest.raises(CallRefused) as on_page:
        answer(rig, case=number)
    assert on_page.value.code == NOT_WAITING


def test_a_case_that_is_not_there(rig: Rig) -> None:
    assert answer(rig, Door.CLI, case=7).rejection is AnswerRejection.NO_SUCH_CASE
    with pytest.raises(CallRefused) as on_page:
        answer(rig, case=7)
    assert on_page.value.code == NOT_WAITING


@EVERY_DOOR
def test_a_judgement_that_never_came_back_can_be_answered(rig: Rig, door: Door) -> None:
    number = asks(rig, state=CaseState.JUDGING)

    answered(rig, door, case=number)

    status = case_of(rig, number).status
    assert (status.reason, status.closed_reason) == (
        CaseReason.NO_REPLY,
        CaseClosedReason.ANSWERED,
    )


@MACHINE_DOORS
def test_a_case_that_aged_with_no_sweep_cannot(rig: Rig, door: Door) -> None:
    number = _asks(rig)
    rig.advance(CASE_WAITS)

    refused = answer(rig, door, case=number)

    assert refused.rejection is AnswerRejection.NOT_OPEN
    assert "waited too long" in refused.problems[0]
    with pytest.raises(CallRefused):
        answer(rig, case=number)


@pytest.mark.parametrize(
    "document",
    [
        {"case": 1, "run_id": "run-1", "text": TEXT},
        {"text": TEXT},
        {"case": 1, "text": TEXT, "recommended": True},
        {"case": 1},
        {"case": 1, "text": TEXT, "paused_at": "2026-11-10T09:00:00+00:00"},
        {"run_id": "run-1", "recommended": True},
        {"run_id": "run-1"},
        {"case": 0, "text": TEXT},
        {"case": "1", "text": TEXT},
        {"case": 2**63, "text": TEXT},
        {"case": 1, "text": "  "},
    ],
)
def test_a_request_names_one_question_and_gives_one_answer(
    rig: Rig, document: dict[str, object]
) -> None:
    number = _asks(rig)
    assert number == 1

    refused = answer(rig, Door.CLI, **{"text": None, **document})

    assert refused.rejection is AnswerRejection.MALFORMED
    assert refused.problems
    assert case_of(rig, number).status.state is CaseState.FOR_PM


@EVERY_DOOR
def test_an_answer_to_a_case_is_no_precedent(rig: Rig, door: Door) -> None:
    number = _asks(rig)
    session_reports(rig, SessionState.WAITING)

    answered(rig, door, case=number)

    assert count(rig.store, "answers") == 0
    listed = decisions(rig.store, {}, now=rig.now)
    assert (listed.records, listed.cases) == ((), ())
    with rig.store.read() as transaction:
        assert pm_precedent(transaction, MEMBER_ID) == ()
