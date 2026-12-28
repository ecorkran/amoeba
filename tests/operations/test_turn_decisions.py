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
    TurnStanding,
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
    ("given", "worked", "continuing", "standing"),
    [
        (0, True, False, TurnStanding.JUDGE),
        (0, True, True, TurnStanding.OTHER_HOOK),  # or a shape this cannot read
        (1, True, True, TurnStanding.JUDGE),
        (1, False, True, TurnStanding.DECLINED),  # or it asked again
        (MAX_DECISIONS_PER_TURN - 1, True, True, TurnStanding.JUDGE),
        (MAX_DECISIONS_PER_TURN, True, True, TurnStanding.TURN_LIMIT),
        (MAX_DECISIONS_PER_TURN, False, True, TurnStanding.DECLINED),
    ],
)
def test_whether_the_stand_in_may_decide_or_why_not(
    given: int, worked: bool, continuing: bool, standing: TurnStanding
) -> None:
    decisions = TurnDecisions(("Do it.",) * given, worked_since=worked)
    assert decisions.standing(continuing=continuing) is standing


def test_the_case_of_the_newest_decision_is_read_back() -> None:
    lines = newest_first(
        ASKED,
        stand_in_feedback("Run the review.", 11),
        *WORK,
        stand_in_feedback("Fix both.", 12),
        TEXT,
    )
    assert turn_decisions(lines) == TurnDecisions(
        ("Run the review.", "Fix both."), worked_since=False, case_id=12
    )


def test_a_decision_of_the_release_before_cases_names_none() -> None:
    older_first = newest_first(ASKED, stand_in_feedback("Run it.", 11), *WORK, FIRST)
    assert turn_decisions(older_first).case_id is None


def test_a_case_the_decisions_own_text_names_is_not_its_case() -> None:
    decision = "This is case 3; `amoeba activity case:3` shows it."
    lines = newest_first(ASKED, stand_in_feedback(decision))
    assert turn_decisions(lines).case_id is None
