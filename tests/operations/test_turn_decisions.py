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
    step_feedback,
)

from amoeba.operations.mandate_texts import STEP_PREFIX
from amoeba.operations.stand_in import REASON_PREFIX
from amoeba.operations.turn_decisions import (
    MAX_DECISIONS_PER_TURN,
    TurnDecisions,
    TurnStanding,
    turn_decisions,
    was_given_a_step,
)

ASKED = pm_prompt("Implement the slice.", "p1")
FIRST = stand_in_feedback("Run the review.")
STEP = step_feedback()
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


# --- after a step (slice 325, D6) ----------------------------------------------------


def _standing(*entries: dict[str, object]) -> TurnStanding:
    return turn_decisions(newest_first(*entries)).standing(continuing=True)


def test_what_is_handed_over_after_a_step_is_judged_as_the_first_of_its_turn() -> None:
    earlier = (ASKED, *(FIRST, *WORK) * MAX_DECISIONS_PER_TURN)
    assert _standing(*earlier) is TurnStanding.TURN_LIMIT
    assert _standing(*earlier, STEP, *WORK) is TurnStanding.JUDGE
    assert _standing(*earlier, STEP, TEXT) is TurnStanding.JUDGE
    decisions = turn_decisions(newest_first(*earlier, STEP, *WORK, SECOND, *WORK))
    assert decisions.texts == ("Fix both findings.",)


def test_a_turn_that_another_hook_sent_back_is_still_not_judged() -> None:
    assert _standing(ASKED, *WORK, HOOK_FEEDBACK, *WORK) is TurnStanding.OTHER_HOOK
    # The step was of a turn before the one that ends.
    later = (ASKED, STEP, *WORK, ASKED, HOOK_FEEDBACK, *WORK)
    assert _standing(*later) is TurnStanding.OTHER_HOOK


def test_the_decisions_after_a_step_have_the_limits_of_a_turn() -> None:
    decided = (FIRST, *WORK) * MAX_DECISIONS_PER_TURN
    assert _standing(ASKED, STEP, *WORK, *decided) is TurnStanding.TURN_LIMIT
    assert _standing(ASKED, STEP, *WORK, FIRST, TEXT) is TurnStanding.DECLINED


def test_a_step_and_a_decision_may_quote_each_other() -> None:
    step = step_feedback(f'The user said "{REASON_PREFIX}Run it."')
    decision = stand_in_feedback(f"It said: {STEP_PREFIX}Start 326.")
    assert turn_decisions(newest_first(ASKED, step, TEXT)).texts == ()
    [text] = turn_decisions(newest_first(ASKED, decision, TEXT)).texts
    assert text.startswith("It said:")
    assert not was_given_a_step(newest_first(ASKED, decision, TEXT))


def test_an_earlier_step_is_found_however_old_and_only_when_the_hook_gave_it() -> None:
    assert was_given_a_step(newest_first(STEP, *WORK, ASKED, *WORK))
    typed = pm_prompt(f"What is this? {STEP_PREFIX}", "p2")
    assert not was_given_a_step(newest_first(typed, HOOK_FEEDBACK, *WORK))
