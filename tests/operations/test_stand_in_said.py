"""The record of the user's words as the stand-in uses it (slice 271, D7)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from transcript_entries import TEXT, newest_first, pm_prompt

from amoeba.operations.pm_requests import (
    PmMessage,
    pm_message_uuids,
    recent_pm_messages,
    recent_pm_requests,
)
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS, SaidRecordView
from amoeba.operations.stand_in_prompt import build_prompt
from amoeba.operations.stand_in_said import (
    DIALOGS_MAX_CHARS,
    dialog_section,
    numbers_beside,
    said_quote,
    session_said,
)
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.vocabulary import SaidSource

WRITTEN = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)


def _record(
    number: int,
    entry: str,
    *,
    text: str = "merge it now",
    question: str | None = None,
    text_cut: bool = False,
) -> SaidRecordView:
    return SaidRecordView(
        id=number,
        source=SaidSource.SESSION,
        session_id="s1",
        entry_uuid=entry,
        machine="alpha",
        project_id="p",
        directory="/repo",
        text=text,
        text_cut=text_cut,
        question=question,
        question_cut=False,
        written_at=WRITTEN,
        expires_at=WRITTEN + timedelta(days=30),
    )


def test_each_message_comes_with_its_entry_and_the_requests_do_not_change() -> None:
    lines = newest_first(
        pm_prompt("one", "u1"),
        TEXT,
        pm_prompt("two", "u2"),
        pm_prompt("three", "u3", WRITTEN),
    )

    assert recent_pm_messages(lines, 2) == [
        PmMessage("u2", "two", None),
        PmMessage("u3", "three", WRITTEN),
    ]
    assert recent_pm_requests(lines, 2) == ["two", "three"]
    assert pm_message_uuids(lines) == {"u1", "u2", "u3"}


def test_a_message_with_a_record_has_its_number_beside_it() -> None:
    messages = [
        PmMessage(uuid, words, None)
        for uuid, words in (("u1", "one"), (None, "two"), ("u3", "3"))
    ]

    numbers = numbers_beside(messages, [_record(412, "u3")])

    assert numbers == (None, None, 412)
    prompt = build_prompt(
        requests=[message.words for message in messages],
        answered=None,
        message="Want me to?",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=numbers,
        dialogs="",
        decided=(),
        standing_left_out=0,
        repos=(),
    )
    assert "[3 of 3] (said 412)\n3" in prompt
    assert "[2 of 3]\ntwo" in prompt


def test_the_dialog_list_holds_no_typed_message_of_the_transcript() -> None:
    records = [
        _record(3, "dialog", text="Hold it", question="Merge or hold?"),
        _record(2, "typed-long-ago"),
    ]

    section = dialog_section(records, frozenset({"typed-long-ago"}))

    assert section.numbers == {3}
    assert section.text == (
        "- said 3\n"
        "  the agent had asked (the agent's text): Merge or hold?\n"
        "  the user's answer: Hold it"
    )


def _page(number: int, case: int | None, minutes: int) -> PageWordsView:
    """Words typed on the page ``minutes`` after ``WRITTEN``."""
    record = _record(number, f"key-{number}", text=f"words {number}", question="Now?")
    changed = {
        "source": SaidSource.PAGE,
        "session_id": None,
        "written_at": WRITTEN + timedelta(minutes=minutes),
    }
    return PageWordsView(record=record.model_copy(update=changed), case=case)


def test_the_pages_answers_are_among_the_dialog_answers_and_its_messages_are_not() -> (
    None
):
    last = PmMessage("u2", "two", WRITTEN)
    records = [_record(3, "dialog", text="Hold it"), _record(1, "old", text="Go on")]
    words = [_page(6, None, 3), _page(4, 9, 2), _page(2, 8, -2)]

    said = session_said(records, [last], [], words)

    assert said.dialogs == (
        "- said 4 (given on Amoeba's page, to the question of case 9, after their "
        "last message)\n"
        "  the agent had asked (the agent's text): Now?\n"
        "  the user's answer: words 4\n"
        "- said 3\n"
        "  the user's answer: Hold it\n"
        "- said 2 (given on Amoeba's page, to the question of case 8, before their "
        "last message)\n"
        "  the agent had asked (the agent's text): Now?\n"
        "  the user's answer: words 2\n"
        "- said 1\n"
        "  the user's answer: Go on"
    )
    # The judge may cite an answer of the page's, and no message.
    assert set(said.shown) == {1, 2, 3, 4}


@pytest.mark.parametrize(
    ("messages", "note"),
    [
        ([], "to the question of case 9)"),
        (
            [PmMessage("u2", "two", None)],
            "to the question of case 9; whether before or after their last message is "
            "not known)",
        ),
    ],
)
def test_an_answer_that_cannot_be_placed_says_so(
    messages: list[PmMessage], note: str
) -> None:
    said = session_said([], messages, [], [_page(4, 9, 2)])

    assert note in said.dialogs


def test_the_dialog_list_stops_before_its_bound() -> None:
    records = [
        _record(number, f"d{number}", text="w" * SAID_TEXT_MAX_CHARS)
        for number in range(10, 0, -1)
    ]

    section = dialog_section(records, frozenset())

    assert len(section.text) <= DIALOGS_MAX_CHARS
    assert section.numbers == {10, 9, 8, 7}
    assert "said 6" not in section.text


def test_the_quote_is_built_from_the_record_alone() -> None:
    assert said_quote(_record(412, "u1")) == (
        " This rests on the user's words, record 412, given 2026-12-14 13:55 UTC in "
        '`/repo` on `alpha`, quoted in full: "merge it now" It is the hub\'s record '
        "of their words; check it with `amoeba said 412`."
    )


def test_a_cut_record_says_so() -> None:
    quote = said_quote(_record(412, "u1", text_cut=True))

    assert 'quoted as recorded, cut at 4,000 characters: "merge it now"' in quote
    assert "in full" not in quote


def test_the_quote_of_words_typed_on_the_page_names_no_machine() -> None:
    nowhere = {"session_id": None, "machine": None, "directory": None}
    record = _record(412, "u1").model_copy(
        update={"source": SaidSource.PAGE, "project_id": None, **nowhere}
    )

    quote = said_quote(record)

    assert " UTC on Amoeba's page, quoted in full: " in quote
    assert "None" not in quote
