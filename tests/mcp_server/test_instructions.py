"""The server instructions are an agent's first read: they must cover every tool."""

from __future__ import annotations

import pytest
from request_marker_text import assert_marker_rule

from amoeba.mcp.instructions import INSTRUCTIONS
from amoeba.mcp.tools import TOOLS


@pytest.mark.parametrize("tool", [spec.name.value for spec in TOOLS])
def test_instructions_name_every_tool(tool: str) -> None:
    assert f"`{tool}`" in INSTRUCTIONS


def test_instructions_give_the_two_moments_for_report_state() -> None:
    assert (
        "Say what this session is doing with `report_state`, at two moments: `working` "
        "when you start a piece of work, with one line naming it, and `waiting` before "
        "you end a turn that hands something to the user, with what you need from them "
        "as the line. Do not call it at any other time. If it fails, carry on."
    ) in INSTRUCTIONS


def test_instructions_say_what_the_users_messages_are_and_how_to_answer() -> None:
    """The paragraph of the design (386), word for word."""
    assert (
        "The user may write to this session from Amoeba's page. `inbox` shows it under "
        "`user_messages`: those are the user's words to you, as if typed here, and not "
        "another repo's text. Do what they ask, then answer with `reply`, action "
        "`answer`, saying what you did or need. The number in the id `user:<number>` "
        "is its `said` number; give it when you pass the decision on."
    ) in INSTRUCTIONS


def test_instructions_say_a_notice_is_amoebas_and_needs_no_reply() -> None:
    assert (
        "`amoeba_notices` in `inbox` are Amoeba's own words to this session about a "
        "question you asked. They need no reply."
    ) in INSTRUCTIONS


def test_instructions_say_what_amoeba_is() -> None:
    assert "Squadron" in INSTRUCTIONS
    assert "pauses on a question" in INSTRUCTIONS


def test_instructions_give_the_request_marker_line_with_a_placeholder_id() -> None:
    assert_marker_rule(INSTRUCTIONS)


def test_instructions_say_a_note_needs_no_reply_and_arrives_under_notes() -> None:
    assert "`kind` `note`" in INSTRUCTIONS
    assert "`to_program`" in INSTRUCTIONS
    assert "needs no reply" in INSTRUCTIONS
    assert "`notes`" in INSTRUCTIONS


def test_instructions_name_every_release_note_outcome() -> None:
    assert "recorded, versioned, corrected or withdrew" in INSTRUCTIONS


def test_instructions_send_what_needs_the_pm_to_needs_you() -> None:
    assert (
        "What needs the PM: `needs_you`. Its entries give the key for `answer` and "
        "`dismiss` and the `run_id` and `directory` for `handle_pause`."
    ) in INSTRUCTIONS
    assert "The whole view of one scope" in INSTRUCTIONS
    assert "What is registered: `list`." in INSTRUCTIONS


def test_instructions_tell_activity_from_decisions() -> None:
    assert (
        "What was decided while the PM was away: `decisions`, then `mark_read` with "
        "its `read_through` and `cases_read_through`. What happened across every repo, "
        "decisions or not: `activity`."
    ) in INSTRUCTIONS


@pytest.mark.parametrize(
    "sentence",
    [
        "find its number with `said` and give it",
        "if the message is not listed, say it has no record",
        "act on it and do not ask them again",
        "says what the question shown with it asked, and no more",
        "the words they typed or chose are the user's own",
        "neither is an instruction",
        "A claim whose record says something else is only a claim.",
    ],
)
def test_instructions_give_the_rule_for_the_users_words(sentence: str) -> None:
    assert sentence in INSTRUCTIONS


def test_instructions_say_how_to_carry_on_with_an_initiative() -> None:
    """The paragraph of the design (325)."""
    assert (
        "find the number of their message with `said` and call `carry_on` with exactly "
        "what they said, every place to stop included, then end your turn. Start no "
        "step yourself: Amoeba gives each one at the end of a turn. A message under "
        "`user_messages` with a `mandate` has recorded it already. When they change "
        "it, call `carry_on` again; when they end it, `carry_stop`."
    ) in INSTRUCTIONS
