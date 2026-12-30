"""The stand-in's pure parts: spotting a hand-off, the prompt, reading the verdict."""

from __future__ import annotations

import traceback

import pytest

from amoeba.operations.stand_in import (
    Verdict,
    VerdictError,
    handoff_line,
    hands_off,
    read_verdict,
    reason_for,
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
    ("look_ups", "numbers"),
    [
        ("[1, 3]", (1, 3)),
        ('["#1", " 2 ", 1]', (1, 2)),
        ("2", (2,)),
        ('["the first", true, null, 4]', (4,)),
        ("[]", ()),
        ("null", ()),
        ('{"1": true}', ()),
    ],
)
def test_the_look_ups_numbers_are_read_leniently(
    look_ups: str, numbers: tuple[int, ...]
) -> None:
    reply = f'{{"verdict": "for_pm", "text": "Theirs.", "look_ups": {look_ups}}}'
    assert read_verdict(reply).look_ups == numbers


@pytest.mark.parametrize(
    ("rule", "path"),
    [
        ('"/repo/CLAUDE.md"', "/repo/CLAUDE.md"),
        ('" `/repo/CLAUDE.md` "', "/repo/CLAUDE.md"),
        ('""', None),
        ("null", None),
        ("7", None),
        ('["/repo/CLAUDE.md"]', None),
    ],
)
def test_a_rule_that_is_no_text_is_none(rule: str, path: str | None) -> None:
    reply = f'{{"verdict": "settled", "text": "Go on.", "rule": {rule}}}'
    assert read_verdict(reply).rule == path


#: Replies that hold no verdict, each with a word that no error may repeat.
UNREADABLE = {
    "no JSON object": "I would say what the user said: marked",
    "is not JSON: at its line 1, column 51": (
        '{"verdict": "settled", "text": "The user: marked" "x"}'
    ),
    "the reply's verdict is none of those asked for": (
        '{"verdict": "marked", "text": "x"}'
    ),
    "the verdict has no text": '{"verdict": "settled", "text": " ", "why": "marked"}',
}


@pytest.mark.parametrize(("why", "reply"), UNREADABLE.items())
def test_an_unreadable_verdict_raises_and_is_not_quoted(why: str, reply: str) -> None:
    with pytest.raises(VerdictError, match=why) as raised:
        read_verdict(reply)

    assert "marked" not in "".join(traceback.format_exception(raised.value, limit=0))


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


def test_the_agent_is_told_to_name_what_produced_the_work() -> None:
    assert "name the pipeline or command" in reason_for("Run it.", 12)
