"""What the PM last asked a session for, as the stand-in is shown it.

The entries come from ``tests/transcript_entries.py``, which carries the fields Claude
Code wrote in a real session transcript on 2026-11-21.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from transcript_entries import (
    CUT_MID_CHARACTER,
    CUT_SHORT_LINE,
    HOOK_FEEDBACK,
    PEER_MESSAGE,
    SLASH_COMMAND_INSTRUCTIONS,
    SUMMARY_RESTORE,
    TASK_NOTIFICATION,
    TEXT,
    TOOL_RESULT,
    TOOL_USE,
    agent,
    newest_first,
    pm_harness_only,
    pm_image_only,
    pm_mid_turn,
    pm_prompt,
    pm_prompt_from_the_ide,
    write_transcript,
)

from amoeba.operations.pm_requests import (
    IMAGE_ONLY_WORDS,
    agent_words_before_last_request,
    last_agent_words,
    last_pm_entry_id,
    recent_pm_requests,
)


def test_the_pms_requests_are_his_messages_and_commands_oldest_first() -> None:
    lines = newest_first(
        pm_prompt("first", "p1"),
        TEXT,
        pm_prompt_from_the_ide("Implement slice 432.", "p2"),
        TOOL_USE,
        TOOL_RESULT,
        PEER_MESSAGE,
        TASK_NOTIFICATION,
        pm_mid_turn("and skip the review", "p3"),
        TEXT,
        SUMMARY_RESTORE,
        SLASH_COMMAND_INSTRUCTIONS,
        HOOK_FEEDBACK,
        TEXT,
    )

    assert recent_pm_requests(lines, limit=3) == [
        "Implement slice 432.",
        "and skip the review",
        SUMMARY_RESTORE["message"]["content"],
    ]


def test_a_transcript_with_nothing_from_the_pm_has_no_requests() -> None:
    lines = newest_first(PEER_MESSAGE, TEXT, TASK_NOTIFICATION, TOOL_RESULT, TEXT)

    assert recent_pm_requests(lines, limit=3) == []


def test_a_subagents_conversation_and_unreadable_lines_are_passed_over() -> None:
    sidechain = {**pm_prompt("not the PM's session", "s1"), "isSidechain": True}
    lines = ["{not json", *newest_first(pm_prompt("go", "p1"), sidechain)]

    assert recent_pm_requests(lines, limit=3) == ["go"]


#: The 20261129 miss: a plan, then a question about its first step only.
PLAN_THEN_QUESTION = agent(
    {
        "type": "text",
        "text": "Next: fix 264, then write tasks. Want me to start on 264?",
    }
)


def test_what_the_agent_said_before_the_pms_last_message_is_found() -> None:
    lines = newest_first(
        pm_prompt("where does this stand", "p1"),
        TEXT,
        TOOL_USE,
        TOOL_RESULT,
        PLAN_THEN_QUESTION,
        pm_prompt("yes, go ahead", "p2"),
        TOOL_USE,
        TOOL_RESULT,
        TEXT,
    )

    assert agent_words_before_last_request(lines) == (
        "Next: fix 264, then write tasks. Want me to start on 264?"
    )


def test_two_pm_messages_in_a_row_answer_the_same_agent_words() -> None:
    lines = newest_first(
        PLAN_THEN_QUESTION,
        pm_prompt("yes", "p1"),
        HOOK_FEEDBACK,
        pm_mid_turn("go ahead", "p2"),
        TEXT,
    )

    assert agent_words_before_last_request(lines) == (
        "Next: fix 264, then write tasks. Want me to start on 264?"
    )


def test_an_image_only_message_is_the_pms_newest_request() -> None:
    lines = newest_first(
        pm_prompt("start on 264", "p1"),
        TEXT,
        PLAN_THEN_QUESTION,
        pm_image_only("p2"),
        TEXT,
    )

    assert recent_pm_requests(lines, limit=2) == ["start on 264", IMAGE_ONLY_WORDS]
    assert agent_words_before_last_request(lines) == (
        "Next: fix 264, then write tasks. Want me to start on 264?"
    )


def test_a_first_message_answers_nothing_the_agent_said() -> None:
    assert agent_words_before_last_request(newest_first(TEXT)) is None
    lines = newest_first(pm_prompt("Implement the slice.", "p1"), TOOL_USE, TEXT)

    assert agent_words_before_last_request(lines) is None


#: A message holding U+2028, which ``splitlines()`` takes for a line end.
SEPARATED = pm_prompt("one\u2028two", "u2028")


@pytest.mark.parametrize(
    "newest",
    [
        pm_prompt("typed", "new"),
        pm_mid_turn("queued", "new"),
        pm_image_only("new"),
        pm_prompt("one\u2028two", "new"),
        {**SUMMARY_RESTORE, "uuid": "new"},
    ],
    ids=["typed", "queued", "image-only", "u2028", "slash-command"],
)
def test_the_last_pm_entry_is_his_newest_message(
    tmp_path: Path, newest: dict[str, Any]
) -> None:
    path = write_transcript(
        tmp_path / "s.jsonl", pm_prompt("older", "old"), TEXT, newest, TOOL_USE
    )

    assert last_pm_entry_id(path) == "new"


@pytest.mark.parametrize(
    "newer",
    [
        TASK_NOTIFICATION,
        PEER_MESSAGE,
        HOOK_FEEDBACK,
        TOOL_RESULT,
        pm_harness_only("new"),
        {**pm_prompt("a subagent's", "new"), "isSidechain": True},
    ],
    ids=["task", "peer", "hook", "tool-result", "harness-only", "sidechain"],
)
def test_an_entry_that_is_not_his_does_not_count(
    tmp_path: Path, newer: dict[str, Any]
) -> None:
    path = write_transcript(
        tmp_path / "s.jsonl", pm_prompt("older", "old"), TEXT, newer
    )

    assert last_pm_entry_id(path) == "old"


@pytest.mark.parametrize("tail", [CUT_SHORT_LINE, CUT_MID_CHARACTER])
def test_a_line_still_being_written_is_passed_over(tmp_path: Path, tail: bytes) -> None:
    path = write_transcript(
        tmp_path / "s.jsonl", pm_prompt("older", "old"), TEXT, tail=tail
    )

    assert last_pm_entry_id(path) == "old"


def test_a_transcript_with_no_message_of_his_has_no_last_entry(tmp_path: Path) -> None:
    path = write_transcript(tmp_path / "s.jsonl", PEER_MESSAGE, TEXT, TOOL_RESULT)

    assert last_pm_entry_id(path) is None


def test_the_u2028_fixture_would_break_a_splitlines_reader(tmp_path: Path) -> None:
    path = write_transcript(tmp_path / "s.jsonl", SEPARATED)
    content = path.read_text(encoding="utf-8")

    assert len(content.splitlines()) > len(content.split("\n"))


def test_the_mid_character_cut_fails_to_decode() -> None:
    with pytest.raises(UnicodeDecodeError):
        CUT_MID_CHARACTER.decode("utf-8")


def test_the_last_agent_words_are_found_past_a_tool_call() -> None:
    assert last_agent_words(newest_first(TEXT)) == "Here is the answer."
    assert last_agent_words(newest_first(TEXT, TOOL_USE)) == "Here is the answer."
    assert last_agent_words(newest_first(PLAN_THEN_QUESTION, TEXT, TOOL_RESULT)) == (
        "Here is the answer."
    )


def test_an_agent_that_has_said_nothing_has_no_last_words() -> None:
    lines = newest_first(pm_prompt("go", "p1"), TOOL_USE, TOOL_RESULT)

    assert last_agent_words(lines) is None
