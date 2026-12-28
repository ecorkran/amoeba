"""His next words in the session close its cases (slice 320, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.steps.models_cases import CaseSettleOutcome
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.cases import CaseStatus
from amoeba.store.store import Store
from operations.case_steps_support import OPEN_DAYS, SEEN_ENTRY, CaseRig
from operations.message_support import open_message_store

SOON = timedelta(seconds=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def test_his_next_message_closes_both_cases_of_the_session(rig: CaseRig) -> None:
    first = rig.open(unjudged="turn_limit").case
    second, _ = rig.open_judged()
    rig.settle(second, verdict="for_pm", text="It is his.")
    elsewhere = rig.open(unjudged="turn_limit", conversation="conversation-2").case
    rig.later(SOON)

    number = rig.say("entry-next", "Take the first.")

    for case, reason in (
        (first, CaseReason.TURN_LIMIT),
        (second, CaseReason.LEFT_TO_PM),
    ):
        assert rig.case(case).status == CaseStatus(
            CaseState.CLOSED, reason, CaseClosedReason.HE_WROTE, rig.now
        )
        assert rig.case(case).closed_said == number
        assert rig.case(case).closed_words == "Take the first."
    assert rig.case(elsewhere).status.state is CaseState.FOR_PM


def test_a_declined_case_is_closed_by_his_words_too(rig: CaseRig) -> None:
    case, _ = rig.open_judged()
    rig.settle(case)
    rig.decline(case)

    rig.say("entry-next")

    assert rig.case(case).status.state is CaseState.CLOSED


@pytest.mark.parametrize("late", [SEEN_ENTRY, "entry-dialog"])
def test_an_entry_from_before_the_turns_end_recorded_late_leaves_it_open(
    rig: CaseRig, late: str
) -> None:
    """The message that began the turn, and a dialog answer given during it."""
    case = rig.open(
        unjudged="turn_limit", seen_entries=[SEEN_ENTRY, "entry-dialog"]
    ).case
    rig.later(SOON)

    rig.say(late)
    assert rig.case(case).status.state is CaseState.FOR_PM

    rig.say("entry-next")
    assert rig.case(case).status.state is CaseState.CLOSED


def test_an_entry_recorded_again_closes_no_case_opened_since(rig: CaseRig) -> None:
    rig.say("entry-old")
    rig.later(SOON)
    case = rig.open(unjudged="turn_limit").case
    rig.later(SOON)

    rig.say("entry-old")

    assert rig.case(case).status.state is CaseState.FOR_PM


@pytest.mark.parametrize(
    ("verdict", "reason"),
    [("for_pm", CaseReason.LEFT_TO_PM), ("failed", CaseReason.MODEL_FAILED)],
)
def test_words_written_while_the_judge_works_close_a_case_left_to_him(
    rig: CaseRig, verdict: str, reason: CaseReason
) -> None:
    case, _ = rig.open_judged()
    waiting = rig.open(unjudged="turn_limit", seen_entries=["entry-1"]).case
    rig.later(SOON)
    rig.say(SEEN_ENTRY)
    first = rig.say("entry-1", "Never mind.")
    rig.later(SOON)
    rig.say("entry-2", "Go on.")
    assert rig.case(case).status.state is CaseState.JUDGING
    late = rig.open(unjudged="turn_limit").case

    assert rig.settle(case, verdict=verdict) is CaseSettleOutcome.FOR_PM

    assert rig.case(case).status == CaseStatus(
        CaseState.CLOSED, reason, CaseClosedReason.HE_WROTE, rig.now
    )
    assert (rig.case(case).closed_said, rig.case(case).closed_words) == (
        first,
        "Never mind.",
    )
    # Closing it touched no other case of the session.
    assert rig.case(waiting).closed_words == "No, leave it."
    assert rig.case(late).status.state is CaseState.FOR_PM


def test_words_written_while_the_switch_went_off_close_the_case(rig: CaseRig) -> None:
    case, _ = rig.open_judged()
    rig.say("entry-1")
    rig.configure(stand_in_decides=False)

    assert rig.settle(case) is CaseSettleOutcome.FOR_PM
    assert rig.case(case).status.state is CaseState.CLOSED


def test_words_written_while_the_judge_works_leave_a_decision_standing(
    rig: CaseRig,
) -> None:
    case, _ = rig.open_judged()
    rig.say("entry-1")

    assert rig.settle(case) is CaseSettleOutcome.SETTLED
    rig.say("entry-2")

    assert rig.case(case).status.state is CaseState.SETTLED
    assert rig.case(case).closed_words is None


def test_a_case_that_aged_unseen_is_not_closed_by_his_words(rig: CaseRig) -> None:
    case = rig.open(unjudged="turn_limit").case
    due = rig.now + OPEN_DAYS
    rig.later(OPEN_DAYS + timedelta(hours=2))

    rig.say("entry-next")

    closed = rig.case(case)
    assert closed.status == CaseStatus(
        CaseState.CLOSED, CaseReason.TURN_LIMIT, CaseClosedReason.AGED, due
    )
    assert (closed.closed_said, closed.closed_words) == (None, None)


def test_a_lowered_wait_moves_new_cases_only(rig: CaseRig) -> None:
    old = rig.open(unjudged="turn_limit").case
    rig.configure(case_open_days=1)
    new = rig.open(unjudged="turn_limit").case

    rig.later(timedelta(days=2))

    assert rig.case(old).status.state is CaseState.FOR_PM
    assert rig.case(new).status.state is CaseState.CLOSED
