"""The stand-in's own decisions in one turn, read from the transcript."""

from __future__ import annotations

import pytest
from transcript_entries import (
    HOOK_FEEDBACK,
    PEER_MESSAGE,
    TASK_NOTIFICATION,
    TEXT,
    TOOL_RESULT,
    TOOL_USE,
    newest_first,
    pm_mid_turn,
    pm_prompt,
    stand_in_feedback,
)

from amoeba.operations.turn_decisions import (
    MAX_DECISIONS_PER_TURN,
    TurnDecisions,
    turn_decisions,
)

ASKED = pm_prompt("Implement the slice.", "p1")
FIRST = stand_in_feedback("Run the review.")
SECOND = stand_in_feedback("Fix both findings.")
WORK = (TOOL_USE, TOOL_RESULT, TEXT)


def test_the_decisions_of_the_turn_are_read_oldest_first() -> None:
    lines = newest_first(ASKED, *WORK, FIRST, *WORK, SECOND, *WORK)
    assert turn_decisions(lines) == TurnDecisions(
        ("Run the review.", "Fix both findings."), worked_since=True
    )


def test_work_before_the_last_decision_is_not_work_since_it() -> None:
    lines = newest_first(ASKED, *WORK, FIRST, *WORK, SECOND, TEXT)
    assert not turn_decisions(lines).worked_since


@pytest.mark.parametrize(
    "start",
    [ASKED, PEER_MESSAGE, TASK_NOTIFICATION],
    ids=["message", "peer", "task notification"],
)
def test_a_new_turn_starts_the_count_again(start: dict[str, object]) -> None:
    lines = newest_first(ASKED, *WORK, FIRST, *WORK, start, *WORK)
    assert turn_decisions(lines).texts == ()


def test_a_message_sent_while_the_agent_works_does_not_restart_the_count() -> None:
    lines = newest_first(ASKED, FIRST, TOOL_USE, pm_mid_turn("also B", "p2"), TEXT)
    assert turn_decisions(lines) == TurnDecisions(
        ("Run the review.",), worked_since=True
    )


def test_another_hooks_feedback_is_no_decision() -> None:
    assert turn_decisions(newest_first(ASKED, HOOK_FEEDBACK, *WORK)).texts == ()


@pytest.mark.parametrize(
    ("given", "worked", "continuing", "may"),
    [
        (0, True, False, True),
        (0, True, True, False),  # another hook, or a shape this cannot read
        (1, True, True, True),
        (1, False, True, False),  # the agent declined, or asked again
        (MAX_DECISIONS_PER_TURN - 1, True, True, True),
        (MAX_DECISIONS_PER_TURN, True, True, False),
    ],
)
def test_when_the_stand_in_may_decide(
    given: int, worked: bool, continuing: bool, may: bool
) -> None:
    decisions = TurnDecisions(("Do it.",) * given, worked_since=worked)
    assert decisions.may_decide(continuing=continuing) is may
