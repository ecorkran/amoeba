"""The stand-in's pure parts: spotting a hand-off, the prompt, reading the verdict."""

from __future__ import annotations

import re

import pytest

from amoeba.operations.stand_in import (
    ANSWERED_MAX_CHARS,
    MESSAGE_MAX_CHARS,
    REQUEST_MAX_CHARS,
    STANDING_MAX_CHARS,
    StandingAnswer,
    Verdict,
    VerdictError,
    build_prompt,
    handoff_line,
    hands_off,
    instructions,
    read_verdict,
    reason_for,
    standing_shown,
)


@pytest.mark.parametrize(
    "message",
    [
        "Want me to run the same pass on the task files?",
        "264, no-checkout restore (your call): add a command or not.",
        "Say the word and I'll fix them.",
        "Two options: A or B. Let me know.",
        "This is a PM decision.",
        "**Needs you:** the paused run.",
        "The run is paused at its review. I have not resumed it.",
        "The last review predates this revision, and I didn't re-run it.",
        "The fix is in. I haven\u2019t run the review.",
    ],
)
def test_a_message_that_hands_something_off_is_spotted(message: str) -> None:
    assert hands_off(message)


@pytest.mark.parametrize(
    "message",
    [
        "Done. Tests pass and the fix is committed as abc123.",
        "Committed and pushed.",
        "Committed. **Needs you:** nothing.",
        "Committed. Nothing needs you.",
    ],
)
def test_a_report_of_finished_work_is_not_a_handoff(message: str) -> None:
    assert not hands_off(message)


@pytest.mark.parametrize(
    ("message", "line"),
    [
        ("Want me to run it?", "Want me to run it?"),
        ("Which one?\n\n  Or shall I pick?  \nTests pass.", "Or shall I pick?"),
        ("Done.\nTests pass.", None),
        # The line alone would match; the message does not.
        ("Committed.\nNeeds you:\nnothing.", None),
        ("", None),
    ],
)
def test_the_last_line_that_hands_something_over(
    message: str, line: str | None
) -> None:
    assert handoff_line(message) == line
    assert hands_off(message) == (line is not None)


def test_the_prompt_holds_every_part_and_cuts_a_long_message() -> None:
    prompt = build_prompt(
        requests=["Implement slice 432."],
        answered=None,
        message="x" * (MESSAGE_MAX_CHARS + 50),
        rules="RULES-TEXT",
        memory="",
        standing="- [all] STANDING-TEXT",
        cwd="/some/repo",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )
    assert "RULES-TEXT" in prompt
    assert "STANDING-TEXT" in prompt
    assert "/some/repo" in prompt
    assert "(none found)" in prompt
    assert "[... cut for length ...]" in prompt


def test_a_verdict_inside_a_code_fence_is_read() -> None:
    reply = 'Here it is:\n```json\n{"verdict": "settled", "text": " Do B. "}\n```'
    judgement = read_verdict(reply)
    assert judgement.verdict is Verdict.SETTLED
    assert judgement.text == "Do B."


@pytest.mark.parametrize(
    ("standing", "number"),
    [
        ("1", 1),
        ('"1"', 1),
        ('"#2"', 2),
        ('" 3 "', 3),
        ("true", None),
        ("null", None),
        ('"the first"', None),
    ],
)
def test_the_standing_number_is_read_leniently(
    standing: str, number: int | None
) -> None:
    reply = f'{{"verdict": "settled", "text": "Do B.", "standing": {standing}}}'
    assert read_verdict(reply).standing == number


@pytest.mark.parametrize(
    ("said", "number"),
    [
        ("1", 1),
        ('"1"', 1),
        ('"#1"', 1),
        ("true", None),
        ('"that one"', None),
        ('"²"', None),
    ],
)
def test_the_record_number_is_read_the_same_way(said: str, number: int | None) -> None:
    reply = f'{{"verdict": "settled", "text": "Do B.", "said": {said}}}'
    judgement = read_verdict(reply)
    assert (judgement.verdict, judgement.said) == (Verdict.SETTLED, number)


@pytest.mark.parametrize(
    "reply",
    [
        "no object here",
        '{"verdict": "maybe", "text": "x"}',
        '{"verdict": "for_pm", "text": "  "}',
        '{"verdict": "settled"',
    ],
)
def test_an_unreadable_verdict_raises(reply: str) -> None:
    with pytest.raises(VerdictError):
        read_verdict(reply)


def test_asking_the_pm_whether_to_ask_a_peer_is_a_handoff_the_judge_settles() -> None:
    message = "Should I ask the ai-project-guide session to release the guide?"

    assert hands_off(message)
    prompt = build_prompt(
        requests=["Get the guide released."],
        answered=None,
        message=message,
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )
    assert "message that session directly" in prompt
    assert "that session's question to raise" in prompt


def test_the_prompt_gives_the_pms_requests_in_order_and_never_cuts_the_last() -> None:
    prompt = build_prompt(
        requests=["y" * (REQUEST_MAX_CHARS + 50), "LAST-REQUEST"],
        answered=None,
        message="Next step is the task breakdown. Want me to start?",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None, None],
        dialogs="",
        decided=(),
    )

    first, last = prompt.index("[1 of 2]"), prompt.index("[2 of 2]\nLAST-REQUEST")
    assert first < last < prompt.index("The agent's closing message")
    assert "[... cut for length ...]" in prompt[first:last]


def test_the_judge_is_told_it_never_starts_work_the_pm_did_not_ask_for() -> None:
    prompt = build_prompt(
        requests=["x"],
        answered=None,
        message="m",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )

    assert "You never start work they did not ask for" in prompt
    assert "summary or context restore" in prompt
    assert "never a request from them" in prompt


def test_the_judge_is_shown_what_the_pms_last_message_answered() -> None:
    prompt = build_prompt(
        requests=["yes, go ahead"],
        answered="Next: fix 264, then write tasks. Want me to start on 264?",
        message="264 is fixed. Next I write the task breakdowns.",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )

    answered = prompt.index("Want me to start on 264?")
    assert prompt.index("yes, go ahead") < answered
    assert answered < prompt.index("The agent's closing message")
    assert "approves exactly what the agent's message asked them" in prompt
    assert "is the agent's plan, never their request" in prompt


def test_a_long_answered_message_keeps_its_end_where_the_question_is() -> None:
    prompt = build_prompt(
        requests=["yes"],
        answered="x" * (ANSWERED_MAX_CHARS + 50) + " THE-QUESTION?",
        message="m",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )

    assert "THE-QUESTION?" in prompt
    assert "[... start cut for length ...]" in prompt


def test_a_first_message_is_shown_as_answering_nothing() -> None:
    prompt = build_prompt(
        requests=["Implement slice 432."],
        answered=None,
        message="m",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )

    assert "(nothing: it was the first thing the user said to this session)" in prompt


def test_the_reason_is_the_stand_ins_own_word_and_never_the_pms() -> None:
    reason = reason_for("Run it.", 12)

    assert reason.startswith("Amoeba's stand-in")
    assert "not a message from the user" in reason
    assert "standing in for the user" not in reason
    assert "Run it." in reason
    assert "work the user did not ask you for" in reason


def test_the_reason_ends_with_its_case_and_the_command_that_shows_it() -> None:
    assert reason_for("Run it.", 12).endswith(
        " This is case 12; `amoeba activity case:12` shows it."
    )


def test_the_judge_is_told_to_speak_as_itself_and_name_what_settles_it() -> None:
    prompt = build_prompt(
        requests=["x"],
        answered=None,
        message="m",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None],
        dialogs="",
        decided=(),
    )

    assert "You speak as yourself and never as them" in prompt
    assert "name what settles it" in prompt


@pytest.mark.parametrize("answered", [None, "Want me to start on 264?"])
def test_the_stand_ins_texts_say_the_user(answered: str | None) -> None:
    prompt = build_prompt(
        requests=["first", "second"],
        answered=answered,
        message="m",
        rules="",
        memory="",
        standing="",
        cwd="/r",
        said_numbers=[None, None],
        dialogs="",
        decided=(),
    )

    for text in (prompt, reason_for("x", 12)):
        # The phrase agents write stays: the instructions quote it.
        rest = text.replace("PM decision", "")
        assert re.findall(r"\b(pm|he|his|him)\b", rest, re.IGNORECASE) == []


def test_the_judge_is_told_that_starting_unnamed_work_is_the_users() -> None:
    assert "asks whether to start work they did not name" in instructions()


def test_the_judge_is_told_a_review_of_the_work_in_hand_is_part_of_it() -> None:
    assert "It is never a new start." in instructions()
    assert "run the review, fix the real findings and commit" in instructions()


def test_the_judge_is_told_a_pipeline_the_user_started_runs_to_its_end() -> None:
    assert "through every phase it covers, to its end" in instructions()
    assert "The answer is to keep it going." in instructions()


def test_the_judge_is_told_a_standing_answer_can_start_what_it_covers() -> None:
    assert "A standing answer is their own words" in instructions()
    assert "It covers those cases and nothing near them" in instructions()
    assert "that question goes to them: never answer it" in instructions()


def test_the_judge_is_told_a_short_reply_covers_only_what_it_answered() -> None:
    assert "and nothing after it" in instructions()
    assert 'Never read one as a request for "the whole feature"' in instructions()


def test_the_agent_is_told_to_name_what_produced_the_work() -> None:
    assert "name the pipeline or command" in reason_for("Run it.", 12)


def test_an_answer_past_the_prompts_bound_is_not_shown() -> None:
    long = "x" * (STANDING_MAX_CHARS // 2)
    answers = tuple(
        StandingAnswer(number=number, reach="all", given="2026-12-01", text=long)
        for number in (4, 7, 9)
    )

    assert list(standing_shown(answers)) == [4, 7]
