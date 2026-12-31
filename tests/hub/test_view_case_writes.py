"""The page's answer and dismiss for a case, at handler level (slice 324, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from operations.answer_case_rig import QUESTION, SESSION, TEXT, session_reports
from operations.needs_you_rig import CASE_WAITS, CONVERSATION, asks
from store.mandate_support import another, given, held
from store.question_support import MEMBER_ID

from amoeba.store.case_ends import close_cases
from amoeba.store.case_values import CaseClosedReason, CaseNeeds, CaseState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.said import NewSaid, get_said, record_said
from amoeba.wire.protocol import RefusalCode
from hub.page_rig import Page, open_page

RECOMMENDED = "Use the new layout."
#: What an answer to a case writes to.
CASE_TABLES = ("cases", "said_records", "messages", "deliveries")


@pytest.fixture
def page(tmp_path: Path) -> Iterator[Page]:
    with open_page(tmp_path) as opened:
        yield opened


def _asks(page: Page) -> int:
    """A case whose session waits, on ``alpha``."""
    session_reports(page.rig)
    return asks(
        page.rig,
        needs=CaseNeeds.DECISION.value,
        question=QUESTION,
        recommendation=RECOMMENDED,
    )


def _entries(page: Page) -> list[dict[str, Any]]:
    return page.done("needs_you", {})["entries"]


def _stored(page: Page) -> list[list[tuple[object, ...]]]:
    return [page.hub.rows(f"SELECT * FROM {table}") for table in CASE_TABLES]  # noqa: S608


def test_an_answer_closes_the_case_records_it_and_sends_it_in_one_write(
    page: Page,
) -> None:
    number = _asks(page)
    (entry,) = _entries(page)
    assert (entry["kind"], entry["case"]["writing"]) == ("case", "when_it_checks")

    recorded = page.done("answer", {"case": number, "text": TEXT})

    assert recorded["claim"] is None
    result = recorded["result"]
    assert (result["outcome"], result["key"], result["answer_seq"]) == (
        "recorded",
        None,
        None,
    )
    assert result["case"] == {
        "number": number,
        "said": 1,
        "words": TEXT,
        "writing": "when_it_checks",
        "message": "user:1",
        "stays_open": False,
    }
    # The owner has no machine: the message names the session's.
    sent = "SELECT to_session, to_machine, case_id, body FROM messages"
    assert page.hub.rows(sent) == [(SESSION, "alpha", number, TEXT)]
    assert page.opened["write"] == 1
    assert _entries(page) == []


def test_one_press_takes_the_recommendation(page: Page) -> None:
    number = _asks(page)

    result = page.done("answer", {"case": number, "recommended": True})["result"]

    assert result["case"]["words"] == f"Do what Amoeba recommends: {RECOMMENDED}"
    taken = "SELECT took_recommendation, closed_via FROM cases"
    assert page.hub.rows(taken) == [(1, "page")]


def test_a_dismissal_hides_the_case_and_its_session(page: Page) -> None:
    number = _asks(page)

    result = page.done("dismiss", {"case": number})

    assert result["outcome"] == "dismissed"
    assert result["case"] == {"number": number, "closed": "dismissed", "words": None}
    assert _entries(page) == []
    assert page.hub.rows("SELECT * FROM messages") == []


def test_the_same_case_answered_in_two_tabs_is_one_record_and_one_message(
    page: Page,
) -> None:
    number = _asks(page)
    page.done("answer", {"case": number, "text": "first"})
    before = _stored(page)

    for name, document in (
        ("answer", {"case": number, "text": "second"}),
        ("answer", {"case": number, "recommended": True}),
        ("dismiss", {"case": number}),
    ):
        assert page.refused(name, document) is RefusalCode.NOT_WAITING

    assert _stored(page) == before
    assert page.hub.rows("SELECT text FROM said_records") == [("first",)]
    assert page.hub.rows("SELECT body FROM messages") == [("first",)]


def test_he_typed_in_the_session_meanwhile_so_nothing_is_recorded(page: Page) -> None:
    number = _asks(page)
    now = page.rig.now
    with page.rig.store.write() as transaction:
        typed = record_said(
            transaction,
            NewSaid(
                session_id=CONVERSATION,
                entry_uuid="entry-1",
                project_id=None,
                directory="/work",
                text="Leave it.",
                text_cut=False,
                question=None,
                question_cut=False,
            ),
            now=now,
            expires_at=now.replace(year=now.year + 1),
        )
        record = get_said(transaction, typed, now)
        assert record is not None
        close_cases(transaction, record, CONVERSATION, now, door=None)
    before = _stored(page)

    assert page.refused("answer", {"case": number, "text": TEXT}) is (
        RefusalCode.NOT_WAITING
    )

    assert _stored(page) == before
    closed = page.hub.rows("SELECT closed_reason, closed_words FROM cases")
    assert closed == [(CaseClosedReason.HE_WROTE.value, "Leave it.")]


@pytest.mark.parametrize("state", [CaseState.JUDGING, CaseState.SETTLED])
def test_a_case_that_is_not_his_is_not_waiting(page: Page, state: CaseState) -> None:
    later = encode_timestamp(page.rig.now.replace(year=page.rig.now.year + 1))
    number = asks(page.rig, state=state, judge_by=later)
    before = _stored(page)

    for name, document in (("answer", {"text": TEXT}), ("dismiss", {})):
        refused = page.refused(name, {"case": number, **document})
        assert refused is RefusalCode.NOT_WAITING

    assert _stored(page) == before


@pytest.mark.parametrize("name", ["answer", "dismiss"])
@pytest.mark.parametrize(
    "named",
    [
        {"case": 0},
        {"case": "1"},
        {"case": None},
        {"case": 1, "run_id": "run-1"},
        {"case": 1, "run_id": "run-1", "paused_at": "2026-11-10T09:00:00+00:00"},
    ],
)
def test_a_write_that_names_no_question_or_two_is_malformed(
    page: Page, name: str, named: dict[str, object]
) -> None:
    _asks(page)

    assert page.refused(name, {**named, "text": TEXT}) is RefusalCode.MALFORMED_CALL
    assert page.opened["write"] == 0


def test_an_answer_over_4000_characters_is_rejected_and_records_nothing(
    page: Page,
) -> None:
    number = _asks(page)
    before = _stored(page)

    result = page.done("answer", {"case": number, "text": "x" * 4_001})["result"]

    assert (result["outcome"], result["rejection"]) == ("rejected", "malformed")
    assert _stored(page) == before


# --- a held mandate (325, D7) ------------------------------------------------------


def _holds(page: Page) -> int:
    """A mandate of the session is stopped where the user said; the number of its
    case."""
    session_reports(page.rig)
    now = page.rig.now
    terms = another(member_id=MEMBER_ID, conversation_id=CONVERSATION, machine="alpha")
    closes_at = now + CASE_WAITS
    with page.rig.store.write() as transaction:
        mandate = given(transaction, terms, now=now, closes_at=closes_at)
        return held(transaction, mandate, now=now, closes_at=closes_at)


def test_do_this_on_the_page_lets_a_held_mandate_go_on(page: Page) -> None:
    number = _holds(page)
    (entry,) = _entries(page)
    assert (entry["stalls"], entry["case"]["mandate"]["mandate"]) == ("mandate", 1)

    result = page.done("answer", {"case": number, "recommended": True})["result"]

    assert not result["case"]["stays_open"]
    assert page.hub.rows("SELECT state, hold_reason FROM mandates") == [
        ("standing", None)
    ]
    assert page.opened["write"] == 1
    assert _entries(page) == []


def test_his_own_words_on_the_page_leave_the_hold_as_it_is(page: Page) -> None:
    number = _holds(page)

    result = page.done("answer", {"case": number, "text": TEXT})["result"]

    assert result["case"]["stays_open"]
    assert page.hub.rows("SELECT state FROM mandates") == [("held",)]
    assert [entry["case"]["case"] for entry in _entries(page)] == [number]


def test_a_hold_is_not_dismissed_but_stopped_on_the_page(page: Page) -> None:
    number = _holds(page)

    refused = page.done("dismiss", {"case": number})
    assert (refused["outcome"], refused["rejection"]) == ("rejected", "mandate_waits")

    stopped = page.done("carry_stop", {"mandate": 1})

    assert (stopped["outcome"], stopped["mandate"]["ended_via"]) == ("stopped", "page")
    # Its session still sits at its prompt, and nothing says any more what for.
    assert [entry["kind"] for entry in _entries(page)] == ["session"]
