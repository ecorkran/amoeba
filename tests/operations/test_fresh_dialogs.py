"""Answered question dialogs among the user's fresh entries (slice 271, D2)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from transcript_entries import dialog_answer, dialog_question, newest_first

from amoeba.operations.pm_requests import UserEntry, fresh_user_entries

NOW = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)
SINCE = NOW - timedelta(seconds=10)
QUESTION = dialog_question(
    "Which way?",
    ("Merge", "Merges into main now."),
    ("Wait", "Leaves the branch."),
)


def _fresh(*entries: dict[str, Any]) -> list[UserEntry]:
    return fresh_user_entries(newest_first(*entries), SINCE)


def _answer(answers: dict[str, str], **kwargs: Any) -> dict[str, Any]:
    questions = kwargs.pop("questions", [QUESTION])
    return dialog_answer(questions, answers, "d1", NOW, **kwargs)


def test_one_answered_question_has_the_chosen_options_description() -> None:
    assert _fresh(_answer({"Which way?": "Merge"})) == [
        UserEntry("d1", "Merge", "Which way? (Merges into main now.)", NOW)
    ]


def test_two_questions_are_numbered_lines() -> None:
    second = dialog_question("And then?", ("Push", "Pushes it."), ("Stop", "Ends."))

    [found] = _fresh(
        _answer(
            {"Which way?": "Wait", "And then?": "Stop"}, questions=[QUESTION, second]
        )
    )

    assert found.words == "1. Wait\n2. Stop"
    assert found.question == (
        "1. Which way? (Leaves the branch.)\n2. And then? (Ends.)"
    )


def test_typed_other_text_has_no_description() -> None:
    [found] = _fresh(_answer({"Which way?": "rebase first"}))

    assert (found.words, found.question) == ("rebase first", "Which way?")


def test_notes_follow_the_answer() -> None:
    [found] = _fresh(
        _answer(
            {"Which way?": "Merge"},
            annotations={"Which way?": {"notes": "squash it"}},
        )
    )

    assert found.words == "Merge (notes: squash it)"


def test_notes_only_are_the_words() -> None:
    [found] = _fresh(
        _answer(
            {"Which way?": "(notes only)"},
            annotations={"Which way?": {"notes": "neither, ask me tomorrow"}},
        )
    )

    assert found.words == "neither, ask me tomorrow"


def test_a_typed_response_is_the_words() -> None:
    [found] = _fresh(_answer({}, response="do something else"))

    assert (found.words, found.question) == ("do something else", "Which way?")


def test_several_choices_each_give_their_description() -> None:
    question = dialog_question(
        "Which?",
        ("Tests, all of them", "Runs them."),
        ("Lint", "Checks style."),
        ("Docs", "Writes them."),
        multi_select=True,
    )

    [found] = _fresh(
        _answer({"Which?": "Tests, all of them, Docs"}, questions=[question])
    )

    assert found.words == "Tests, all of them, Docs"
    assert found.question == "Which? (Runs them.; Writes them.)"


@pytest.mark.parametrize(
    "extra",
    [
        {"source": "classifier"},
        {"source": None},
        {"decision": "reject"},
        {"afk_timeout_ms": 60000},
    ],
    ids=["not_a_persons", "no_source", "not_accepted", "nobody_there"],
)
def test_a_dialog_no_person_answered_is_not_returned(extra: dict[str, Any]) -> None:
    assert _fresh(_answer({"Which way?": "Merge"}, **extra)) == []


def test_a_dismissed_dialog_is_not_returned() -> None:
    entry = _answer({"Which way?": "Merge"})
    del entry["toolUseResult"]["answers"]

    assert _fresh(entry) == []


def test_a_dialog_with_no_words_is_not_returned() -> None:
    assert _fresh(_answer({})) == []
