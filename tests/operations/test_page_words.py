"""What the user writes on Amoeba's page, tied to its conversation (slice 324, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.grants import MISSING_TEXTS, Missing
from amoeba.operations.said_models import SAID_LIST_LIMIT
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.sessions import delete_session
from amoeba.store.vocabulary import Door, SaidSource
from operations.case_steps_support import (
    CONFIG,
    check_document,
    order_document,
    standing_source,
)
from operations.page_words_rig import ONE, SECOND, TWO, PageRig, open_page_rig

OTHER = "conversation-2"


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[PageRig]:
    yield from open_page_rig(tmp_path)


def _shown(rig: PageRig) -> tuple[tuple[PageWordsView, ...], bool]:
    """The page's words in the terms of a case opened now."""
    rig.later(SECOND)
    _, terms = rig.open_judged()
    return terms.page_words, terms.page_words_left_out


def _numbers(rig: PageRig) -> list[tuple[int, int | None]]:
    words, _ = _shown(rig)
    return [(each.record.id, each.case) for each in words]


def _state(rig: PageRig, number: int) -> tuple[CaseState, CaseClosedReason | None]:
    status = rig.case(number).status
    return status.state, status.closed_reason


# --- what a judgement is shown -------------------------------------------------


def test_answers_and_messages_are_shown_newest_first_each_with_its_case(
    rig: PageRig,
) -> None:
    case = rig.asks()
    answer = rig.answers_on_page(case, "Yes, release it.")
    message = rig.writes("And no more today.")

    (second, first), left_out = _shown(rig)

    assert not left_out
    assert (first.record.id, first.case) == (answer, case)
    assert (first.record.text, first.record.question) == (
        "Yes, release it.",
        "Release 0.9.0 now?",
    )
    assert first.record.source is SaidSource.PAGE
    # The message that brought the answer to the session is not there beside it.
    assert (second.record.id, second.case) == (message, None)


def test_typed_words_and_answers_from_other_doors_are_not_there(rig: PageRig) -> None:
    rig.say("entry-1", "Go on.")
    for door in (Door.CLI, Door.MCP):
        rig.answers(rig.asks(), "Yes.", door)

    assert _shown(rig) == ((), False)


def test_what_was_written_to_another_conversation_is_not_there(rig: PageRig) -> None:
    rig.is_in(TWO, OTHER)
    rig.answers(rig.asks(OTHER), "Yes.")
    rig.writes("Stop.", TWO)

    assert _shown(rig) == ((), False)


def test_a_message_to_a_session_that_was_in_the_conversation_before_is_not_there(
    rig: PageRig,
) -> None:
    case = rig.asks()
    answer = rig.answers_on_page(case)
    rig.writes("Stop.")
    rig.is_in(TWO)

    assert _numbers(rig) == [(answer, case)]


def test_messages_count_when_the_session_has_ended(rig: PageRig) -> None:
    message = rig.writes("Stop.")
    rig.later(timedelta(seconds=2 * CONFIG.session_stale_seconds))

    assert _numbers(rig) == [(message, None)]


def test_with_no_session_the_answers_are_there(rig: PageRig) -> None:
    case = rig.asks()
    answer = rig.answers_on_page(case)
    with rig.store.write() as transaction:
        delete_session(transaction, ONE)
        transaction.execute("DELETE FROM session_reports")

    assert _numbers(rig) == [(answer, case)]


def test_an_expired_record_is_not_there(rig: PageRig) -> None:
    rig.writes("Stop.")
    rig.later(timedelta(days=CONFIG.said_keep_days))

    assert _shown(rig) == ((), False)


def test_of_more_than_the_limit_the_newest_are_there_and_nothing_is_allowed(
    rig: PageRig,
) -> None:
    answer = rig.answers_on_page(rig.asks(), "Yes, release it.")
    for number in range(SAID_LIST_LIMIT - 1):
        rig.writes(f"Note {number}.")
    words, left_out = _shown(rig)
    assert (len(words), words[-1].record.id, left_out) == (
        SAID_LIST_LIMIT,
        answer,
        False,
    )

    newest = rig.writes("One more.")
    words, left_out = _shown(rig)

    assert (len(words), words[0].record.id, left_out) == (SAID_LIST_LIMIT, newest, True)
    assert answer not in {each.record.id for each in words}


# --- while a case is judged ----------------------------------------------------


def _order_that_holds(rig: PageRig) -> dict[str, object]:
    return order_document("push", standing_source(rig.stand("Always push."), "push"))


def test_an_answer_to_one_case_withholds_an_order_in_the_next(rig: PageRig) -> None:
    order = _order_that_holds(rig)
    asked, judged = rig.asks(), rig.opens()
    rig.answers(asked, "Wait with that.")

    rig.settle(judged, check=check_document(order))

    case = rig.case(judged)
    # An answer closes its own case only.
    assert _state(rig, judged) == (CaseState.FOR_PM, None)
    assert case.status.reason is CaseReason.NO_GRANT
    assert case.detail is not None
    assert MISSING_TEXTS[Missing.WROTE_SINCE] in case.detail


def test_a_message_closes_what_waits_and_withholds_what_is_judged(rig: PageRig) -> None:
    order = _order_that_holds(rig)
    first, second, judged = rig.asks(), rig.asks(), rig.opens()

    said = rig.writes("Don't.")

    for number in (first, second):
        case = rig.case(number)
        assert _state(rig, number) == (CaseState.CLOSED, CaseClosedReason.HE_WROTE)
        assert (case.closed_said, case.closed_words) == (said, "Don't.")
        assert case.closed_via is Door.PAGE
    assert _state(rig, judged) == (CaseState.JUDGING, None)
    rig.settle(judged, check=check_document(order))
    assert _state(rig, judged) == (CaseState.FOR_PM, None)
    assert rig.case(judged).status.reason is CaseReason.NO_GRANT


def test_what_was_written_before_the_case_withholds_nothing(rig: PageRig) -> None:
    order = _order_that_holds(rig)
    rig.answers(rig.asks(), "Go on.")
    rig.writes("Go on.")

    assert _state(rig, rig.decides(order)) == (CaseState.SETTLED, None)


# --- what a message closes -----------------------------------------------------


def test_a_message_leaves_the_cases_of_another_session(rig: PageRig) -> None:
    rig.is_in(TWO, OTHER)
    other = rig.asks(OTHER)

    rig.writes()

    assert _state(rig, other) == (CaseState.FOR_PM, None)


def test_a_message_to_the_older_of_two_windows_closes_nothing(rig: PageRig) -> None:
    case = rig.asks()
    rig.is_in(TWO)

    rig.writes(session_id=ONE)
    assert _state(rig, case) == (CaseState.FOR_PM, None)

    rig.writes(session_id=TWO)
    assert _state(rig, case) == (CaseState.CLOSED, CaseClosedReason.HE_WROTE)


def test_a_message_after_a_clear_leaves_the_question_from_before(rig: PageRig) -> None:
    before = rig.asks()
    rig.is_in(ONE, OTHER)

    rig.writes()

    assert _state(rig, before) == (CaseState.FOR_PM, None)


def test_a_case_that_waited_too_long_is_not_closed_by_a_message(rig: PageRig) -> None:
    case = rig.asks()
    rig.later(timedelta(days=CONFIG.case_open_days))
    rig.is_in()

    rig.writes()

    assert _state(rig, case) == (CaseState.CLOSED, CaseClosedReason.AGED)


def test_an_answer_sent_again_arrives_with_its_question_and_closes_nothing(
    rig: PageRig,
) -> None:
    """The first session ended before it answered; the second has a question too."""
    rig.answers(rig.asks(), "Yes, release it.")
    rig.later(timedelta(seconds=2 * CONFIG.session_stale_seconds))
    rig.is_in(TWO, OTHER)
    waits = rig.asks(OTHER)

    said = rig.writes("Yes, release it.", TWO, replaces="user:1")

    assert _state(rig, waits) == (CaseState.FOR_PM, None)
    with rig.store.read() as transaction:
        row = transaction.execute(
            "SELECT question, case_id FROM messages WHERE said_id = ?", (said,)
        ).fetchone()
    assert row == ("Release 0.9.0 now?", None)


def test_the_judge_may_cite_an_answer_and_no_message(rig: PageRig) -> None:
    answer = rig.answers_on_page(rig.asks(), "Yes, release it.")
    message = rig.writes("Go on.")

    by_answer = rig.decides(said=answer)
    by_message = rig.decides(said=message)

    assert [basis.number for basis in rig.case(by_answer).based_on] == [answer]
    assert [basis.number for basis in rig.case(by_message).based_on] == [None]
