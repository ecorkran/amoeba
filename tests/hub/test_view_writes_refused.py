"""The page's writes that are refused, with nothing written (slice 383, D4)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from operations.needs_you_rig import answer_it, wait_on_pm
from operations.work_support import Rig, claimed_row
from store.question_support import insert_held_row

from amoeba.store.question_closing import close_question, dismiss_question
from amoeba.store.questions import get_question
from amoeba.store.vocabulary import ClosedReason, QuestionState, ResumeOutcome
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from hub.call_support import NOW, result_of
from hub.page_rig import (
    KEY,
    Page,
    answer_document,
    dismiss_document,
    open_page,
)
from hub.view_support import (
    COOKIE_NAME,
    HOST,
    own_headers,
)

WRITES = [("answer", answer_document()), ("dismiss", dismiss_document())]


@pytest.fixture
def page(tmp_path: Path) -> Iterator[Page]:
    with open_page(tmp_path) as opened:
        yield opened


# --- who may write ------------------------------------------------------------------


@pytest.mark.parametrize(("name", "document"), WRITES)
def test_a_write_from_another_site_or_with_no_origin_never_opens_the_store(
    page: Page, name: str, document: object
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    before = page.records()
    cookie = {"Cookie": f"{COOKIE_NAME}={page.cookie}", "Host": HOST}

    for headers in ({**cookie, "Origin": "https://elsewhere.example"}, cookie):
        reply = result_of(page.post(name, document, headers))
        assert isinstance(reply, RefusedReply)
        assert reply.code is RefusalCode.WRONG_ORIGIN

    assert page.opened == {"read": 0, "write": 0}
    assert page.records() == before


@pytest.mark.parametrize(("name", "document"), WRITES)
def test_a_write_with_no_cookie_or_an_ended_one_is_signed_out_and_writes_nothing(
    page: Page, name: str, document: object
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    before = page.records()

    for headers in (own_headers(), own_headers(Cookie=f"{COOKIE_NAME}=unknown")):
        reply = result_of(page.post(name, document, headers))
        assert isinstance(reply, RefusedReply)
        assert reply.code is RefusalCode.SIGNED_OUT

    assert page.records() == before


# --- what a page may not write to ---------------------------------------------------


@pytest.mark.parametrize("name", ["answer", "dismiss"])
@pytest.mark.parametrize("paused_at", [None, "", 7])
def test_a_write_that_does_not_name_its_pause_is_malformed(
    page: Page, name: str, paused_at: object
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    before = page.records()
    said = {"answer": "text", "dismiss": "reason"}[name]
    document = {"run_id": KEY.run_id, "paused_at": paused_at, said: "x"}

    assert page.refused(name, document) is RefusalCode.MALFORMED_CALL
    del document["paused_at"]
    assert page.refused(name, document) is RefusalCode.MALFORMED_CALL

    assert page.opened == {"read": 0, "write": 0}
    assert page.records() == before


def _dismissed(rig: Rig) -> None:
    wait_on_pm(rig, KEY, machine=rig.beta)
    with rig.store.write() as transaction:
        question = get_question(transaction, KEY)
        assert question is not None
        assert dismiss_question(transaction, question, "not now", now=NOW)


def _run_gone(rig: Rig) -> None:
    wait_on_pm(rig, KEY, machine=rig.beta)
    with rig.store.write() as transaction:
        question = get_question(transaction, KEY)
        assert question is not None
        assert close_question(
            transaction,
            KEY,
            ClosedReason.RUN_GONE,
            "it finished",
            question.state,
            question.updated_at,
            NOW,
        )


def _held(rig: Rig) -> None:
    with rig.store.write() as transaction:
        insert_held_row(transaction, KEY)


def _claimed(rig: Rig) -> None:
    claimed_row(rig, 1)


def _being_handed_back(rig: Rig) -> None:
    wait_on_pm(rig, KEY, machine=rig.beta)
    answer_it(rig, KEY)


def _resumed(rig: Rig) -> None:
    wait_on_pm(rig, KEY, machine=rig.beta)
    answer_it(rig, KEY, ResumeOutcome.RESUMED)


def _not_on_record(_rig: Rig) -> None:
    return


STATES = [_dismissed, _run_gone, _held, _claimed, _being_handed_back, _resumed]


@pytest.mark.parametrize("seed", [*STATES, _not_on_record])
def test_a_question_that_does_not_wait_on_the_pm_is_not_waiting(
    page: Page, seed: Callable[[Rig], None]
) -> None:
    seed(page.rig)
    before = page.records()

    for name, document in WRITES:
        assert page.refused(name, document) is RefusalCode.NOT_WAITING

    assert page.records() == before
    assert page.opened == {"read": 0, "write": 2}


@pytest.mark.parametrize("seed", STATES)
def test_a_terminal_still_answers_a_question_in_any_of_those_states(
    page: Page, seed: Callable[[Rig], None]
) -> None:
    seed(page.rig)
    answers = len(page.hub.rows("SELECT seq FROM answers"))

    reply = result_of(page.hub.call("answer", answer_document(), extra={"via": "cli"}))

    assert isinstance(reply, DoneReply), reply
    assert len(page.hub.rows("SELECT seq FROM answers")) == answers + 1
    states = page.hub.rows("SELECT state FROM questions")
    assert states == [(QuestionState.ANSWERED.value,)]


def test_the_second_of_two_answers_to_one_question_is_not_waiting(page: Page) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)

    page.done("answer", answer_document(text="first"))

    second = page.refused("answer", answer_document(text="second"))
    assert second is RefusalCode.NOT_WAITING
    assert page.hub.rows("SELECT answer FROM answers") == [("first",)]


def test_a_blank_answer_is_rejected_by_the_operation_and_records_nothing(
    page: Page,
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    before = page.records()

    result = page.done("answer", answer_document(text="  "))["result"]

    assert (result["outcome"], result["rejection"]) == ("rejected", "malformed")
    assert page.records() == before
