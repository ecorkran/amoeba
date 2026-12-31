"""The cases of a mandate, answered and dismissed through each door (slice 325, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.answer import AnswerOutcome, AnswerRejection
from amoeba.operations.answer_case import AnsweredCase
from amoeba.operations.carry_stop import carry_stop
from amoeba.operations.case_recommendation import TAKEN_OPENING
from amoeba.operations.dismiss import DismissOutcome, DismissRejection
from amoeba.operations.mandate_outcomes import Rest
from amoeba.operations.steps.models_mandates import NextOutcome
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_values import HoldReason, MandateState, StepPhase, StepState
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.answer_case_rig import answer, answered, count, dismissed
from operations.case_steps_support import OPEN_DAYS
from operations.mandate_holds import HOLDS, TO_PRESS, TO_WORD, hold_it, session_goes
from operations.mandate_looks import GO_ON, NEITHER
from operations.mandate_rig import HE_SAID, MandateRig
from operations.mandate_walks import age_a_mandate
from operations.message_support import open_message_store

MACHINE_DOORS = pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
EVERY_DOOR = pytest.mark.parametrize("door", list(Door))
STOPS_FIRST = {"stops": [{"slice": 100}]}
LATER = timedelta(minutes=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _take(rig: MandateRig, case: int) -> AnsweredCase:
    """ "Do this" on the page."""
    return answered(rig, case=case, text=None, recommended=True)


# --- "Do this" ---------------------------------------------------------------------


@pytest.mark.parametrize("reason", TO_PRESS)
def test_do_this_lifts_the_hold_and_closes_its_case_in_one_write(
    rig: MandateRig, reason: HoldReason
) -> None:
    rig.given()
    number = hold_it(rig, reason)
    rig.later(LATER)
    rig.beat()

    done = _take(rig, number)

    assert done.words == f"{TAKEN_OPENING}{HOLDS[reason].recommendation}"
    assert (done.writing, done.message, done.stays_open) == (
        Writing.WHEN_IT_CHECKS,
        f"user:{done.said}",
        False,
    )
    case, mandate = rig.case(number), rig.mandate()
    assert (case.status.closed_reason, case.closed_said, case.closed_via) == (
        CaseClosedReason.ANSWERED,
        done.said,
        Door.PAGE,
    )
    assert case.took_recommendation
    assert (mandate.state, mandate.hold_reason) == (MandateState.STANDING, None)
    assert mandate.closes_at == rig.now + OPEN_DAYS
    # Nobody has to read the press, so the next step comes at once.
    assert mandate.read.page_said == done.said


def test_a_stop_that_he_passes_does_not_hold_again(rig: MandateRig) -> None:
    rig.given(parts=STOPS_FIRST)
    held = rig.next().mandate
    assert held is not None and held.hold is not None

    _take(rig, held.hold.case)

    assert rig.mandate().terms.stops == (
        MandateStop(100, StepPhase.DESIGN, passed_at=rig.now),
    )
    looked = rig.look()
    assert looked is not None and looked.page_words == ()
    assert rig.step().slice == 100


def test_do_this_gives_up_the_attempt_that_was_never_started(rig: MandateRig) -> None:
    rig.given()
    rig.step()

    _take(rig, hold_it(rig, HoldReason.NOT_STARTED))

    assert rig.step().number == 2
    assert [step.state for step in rig.steps()] == [StepState.FAILED, StepState.CLAIMED]


def test_what_he_wrote_before_the_press_is_still_read(rig: MandateRig) -> None:
    """Else "stop before 101", written just before it, would be passed over."""
    rig.given()
    number, before = hold_it(rig), rig.mandate().read
    wrote = rig.write_on_page("stop before 101")

    done = _take(rig, number)

    assert rig.mandate().read == before
    looked = rig.look()
    assert looked is not None
    assert [(each.record.id, each.case) for each in looked.page_words] == [
        (done.said, number),
        (wrote, None),
    ]


def test_do_this_after_the_session_is_gone_asks_to_start_it_again(
    rig: MandateRig,
) -> None:
    rig.given()
    number = hold_it(rig)
    session_goes(rig)

    done = _take(rig, number)

    assert (done.writing, done.message, done.stays_open) == (
        Writing.ENDED,
        None,
        False,
    )
    assert rig.mandate().state is MandateState.STANDING
    session_goes(rig)
    assert rig.mandate().hold_reason is HoldReason.SESSION_ENDED


# --- his own words -----------------------------------------------------------------


@pytest.mark.parametrize("reason", list(HOLDS))
def test_his_own_words_are_sent_and_leave_the_case_open(
    rig: MandateRig, reason: HoldReason
) -> None:
    rig.given()
    number = hold_it(rig, reason)
    before = rig.mandate()

    done = answered(rig, case=number, text="Go on, but skip the docs.")

    assert (done.writing, done.message, done.stays_open) == (
        Writing.WHEN_IT_CHECKS,
        f"user:{done.said}",
        True,
    )
    assert rig.case(number).status.state is CaseState.FOR_PM
    assert rig.mandate() == before
    # They are his words to the session, told once and closing nothing by themselves.
    looked = rig.look()
    assert looked is not None
    assert [(each.record.id, each.case) for each in looked.page_words] == [
        (done.said, None)
    ]


def test_his_words_lift_it_once_the_end_of_the_turn_has_read_them(
    rig: MandateRig,
) -> None:
    rig.given()
    number = hold_it(rig)
    answered(rig, case=number, text="go on")

    reply = rig.next(reading=GO_ON)

    assert reply.outcome is NextOutcome.STEP
    case = rig.case(number)
    assert (case.status.closed_reason, case.closed_words) == (
        CaseClosedReason.HE_WROTE,
        GO_ON.words,
    )


def test_thanks_leaves_the_same_case_open(rig: MandateRig) -> None:
    rig.given()
    number = hold_it(rig)

    rig.say("entry-9", "thanks")
    reply = rig.next(reading=NEITHER, read={"entry": "entry-9", "page_said": None})

    assert reply.rest is Rest.STILL_HELD
    assert rig.case(number).status.state is CaseState.FOR_PM
    assert rig.count() == 1


@pytest.mark.parametrize("reason", TO_WORD)
def test_with_nothing_recommended_there_is_nothing_to_press(
    rig: MandateRig, reason: HoldReason
) -> None:
    rig.given()
    number = hold_it(rig, reason)

    result = answer(rig, case=number, text=None, recommended=True)

    assert result.rejection is AnswerRejection.NO_RECOMMENDATION
    assert rig.mandate().state is MandateState.HELD
    assert count(rig.store, "said_records") == 1


def test_words_to_a_session_that_is_not_running_reach_nobody(rig: MandateRig) -> None:
    rig.given()
    number = hold_it(rig, HoldReason.SESSION_ENDED)

    done = answered(rig, case=number, text="go on")

    assert (done.writing, done.message, done.stays_open) == (Writing.ENDED, None, True)
    assert rig.mandate().hold_reason is HoldReason.SESSION_ENDED
    assert count(rig.store, "messages") == 0


# --- the refusals ------------------------------------------------------------------


@MACHINE_DOORS
@pytest.mark.parametrize("take", [True, False])
def test_an_agent_cannot_answer_its_own_stop(
    rig: MandateRig, door: Door, *, take: bool
) -> None:
    rig.given()
    number = hold_it(rig)
    words = {"text": None, "recommended": True} if take else {"text": "go on"}

    result = answer(rig, door, case=number, **words)

    assert (result.outcome, result.rejection) == (
        AnswerOutcome.REJECTED,
        AnswerRejection.PAGE_ONLY,
    )
    said = "\n".join(result.problems)
    for way in ("amoeba view", "in its session", "amoeba carry-stop 1"):
        assert way in said
    assert rig.mandate().state is MandateState.HELD
    assert count(rig.store, "messages") == 0


def test_one_that_is_over_is_not_open_at_a_terminal_too(rig: MandateRig) -> None:
    rig.given()
    number = hold_it(rig)
    _take(rig, number)

    result = answer(rig, Door.CLI, case=number)

    assert result.rejection is AnswerRejection.NOT_OPEN


# --- a mandate that ended by age ---------------------------------------------------


def test_the_end_by_age_is_answered_on_the_page_as_any_case(rig: MandateRig) -> None:
    number = age_a_mandate(rig)
    rig.beat()

    refused = answer(rig, Door.MCP, case=number)
    assert refused.rejection is AnswerRejection.PAGE_ONLY
    assert f"amoeba dismiss case:{number}" in refused.problems[1]

    done = answered(rig, case=number, text="Yes, carry on again.")

    assert not done.stays_open
    assert rig.case(number).status.closed_reason is CaseClosedReason.ANSWERED


@EVERY_DOOR
def test_the_end_by_age_can_be_dismissed(rig: MandateRig, door: Door) -> None:
    number = age_a_mandate(rig)

    assert dismissed(rig, door, case=number).outcome is DismissOutcome.DISMISSED


# --- dismissing --------------------------------------------------------------------


def _asks_the_user(rig: MandateRig, **changed: object) -> int:
    """The carrying session hands a question over that nobody judged."""
    return rig.open(unjudged=CaseReason.TURN_LIMIT.value, **changed).case


@EVERY_DOOR
def test_a_case_that_a_mandate_waits_for_cannot_be_dismissed(
    rig: MandateRig, door: Door
) -> None:
    rig.given()
    rig.later(LATER)
    asked = _asks_the_user(rig)
    held = hold_it(rig)

    for number in (held, asked):
        result = dismissed(rig, door, case=number)

        assert (result.outcome, result.rejection) == (
            DismissOutcome.REJECTED,
            DismissRejection.MANDATE_WAITS,
        )
        said = "\n".join(result.problems)
        assert f"waits for case {number}, so it needs an answer" in said
        assert "amoeba carry-stop 1" in said
        assert rig.case(number).status.state is CaseState.FOR_PM

    carry_stop(rig.store, rig.config, {"mandate": 1}, now=rig.now, via=door)

    assert rig.case(held).status.closed_reason is CaseClosedReason.MOVED_ON
    assert dismissed(rig, door, case=asked).outcome is DismissOutcome.DISMISSED


def test_what_no_mandate_waits_for_is_dismissed_as_before(rig: MandateRig) -> None:
    """A question from before the mandate, and one of another conversation."""
    order = rig.say("order", HE_SAID)
    rig.later(LATER)
    before = _asks_the_user(rig)
    rig.later(LATER)
    rig.given(order)
    elsewhere = _asks_the_user(rig, conversation="conversation-2")

    for number in (before, elsewhere):
        assert dismissed(rig, case=number).outcome is DismissOutcome.DISMISSED
