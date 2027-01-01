"""How a mandate is held, goes on and ends, and its case with it (slice 325, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import mandate_ends
from amoeba.store.case_ends import CaseEnding
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseEntryPoint,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import Case, get_case
from amoeba.store.mandate_ends import MOVED_ON, Hold, end, hold_case_of, lift
from amoeba.store.mandate_steps import (
    claim_step,
    claimed_step,
    end_claimed_step,
    last_step,
)
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
)
from amoeba.store.mandate_waits import cases_waited_for, mandate_waiting_for
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door
from store.case_support import (
    CLOSE_AT,
    CONVERSATION,
    KEEP_UNTIL,
    OPENED_AT,
    for_pm_case,
    judging_case,
    stored_cases,
)
from store.mandate_support import STOPPED, TERMS, another, given, held, read_back
from store.message_support import seed_members

SOON = OPENED_AT + timedelta(minutes=5)
LATER = CLOSE_AT + timedelta(days=1)
HE_WROTE = CaseEnding(CaseClosedReason.HE_WROTE, 14, "go on with it")
DO_THIS = CaseEnding(
    CaseClosedReason.ANSWERED, 15, "Go on with the design of 102", Door.PAGE, True
)
SECOND = another(conversation_id="conversation-2", said_ids=(20,))


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, "consumer")
        yield opened


def _case(transaction: Transaction, number: int) -> Case:
    case = get_case(transaction, number, SOON)
    assert case is not None
    return case


def _claim(transaction: Transaction, mandate_id: int) -> str:
    step = claim_step(transaction, mandate_id, 100, StepPhase.DESIGN, OPENED_AT)
    assert step is not None
    return step.run_id


# --- holding ------------------------------------------------------------------


def test_a_hold_opens_the_users_case(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        number = held(transaction, mandate, now=SOON, closes_at=LATER)
        after = read_back(transaction, mandate.mandate_id)
        case = _case(transaction, number)

        assert hold_case_of(transaction, mandate.mandate_id) == number

    assert (after.state, after.hold_reason) == (MandateState.HELD, HoldReason.STOP)
    assert (after.hold_detail, after.hold_run) == ("102:design", None)
    assert (after.state_changed_at, after.closes_at) == (SOON, LATER)
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.MANDATE_HELD,
    )
    assert (case.mandate_id, case.needs) == (mandate.mandate_id, CaseNeeds.DECISION)
    assert case.opening.entry_point is CaseEntryPoint.MANDATE
    assert (case.question, case.opening.asked) == (STOPPED.question,) * 2
    assert case.recommendation == STOPPED.recommendation
    # The machine of the mandate, not the one whose call held it.
    assert (case.machine, case.opening.directory) == (TERMS.machine, TERMS.directory)
    assert (case.closes_at, case.expires_at) == (LATER, KEEP_UNTIL)
    assert (case.opening.message, case.opening.message_cut) == ("", False)
    assert (case.opening.requests, case.opening.seen_entries) == ((), ())
    assert (case.judge_by, case.model, case.based_on) == (None, None, ())


def test_a_session_that_is_gone_is_for_his_hands(store: Store) -> None:
    gone = Hold(HoldReason.SESSION_ENDED, "It is not running. Start it?", None)
    with store.write() as transaction:
        number = held(transaction, given(transaction), gone)

        assert _case(transaction, number).needs is CaseNeeds.BY_HAND


def test_only_a_mandate_that_stands_is_held(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        held(transaction, mandate)

        with pytest.raises(ValueError, match="does not stand"):
            held(transaction, mandate)

    assert len(stored_cases(store)) == 1


def test_a_hold_and_its_case_are_both_there_or_neither(
    store: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    with store.write() as transaction:
        mandate = given(transaction)

    def fail(*_: object, **__: object) -> int:
        raise RuntimeError("the write failed")

    monkeypatch.setattr(mandate_ends, "open_mandate_case", fail)
    with pytest.raises(RuntimeError), store.write() as transaction:
        held(transaction, mandate)

    with store.read() as transaction:
        assert read_back(transaction, mandate.mandate_id) == mandate
    assert stored_cases(store) == []


# --- lifting ------------------------------------------------------------------


@pytest.mark.parametrize("how", [MOVED_ON, HE_WROTE, DO_THIS])
def test_a_lift_closes_the_case_and_the_mandate_stands(
    store: Store, how: CaseEnding
) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        number = held(transaction, mandate)
        waiting = read_back(transaction, mandate.mandate_id)

        lift(transaction, waiting, how, now=SOON, closes_at=LATER)

        after = read_back(transaction, mandate.mandate_id)
        case = _case(transaction, number)
        assert hold_case_of(transaction, mandate.mandate_id) is None

    assert (after.state, after.hold_reason, after.hold_detail) == (
        MandateState.STANDING,
        None,
        None,
    )
    assert (after.state_changed_at, after.closes_at) == (SOON, LATER)
    assert (case.status.state, case.status.closed_reason) == (
        CaseState.CLOSED,
        how.reason,
    )
    assert (case.closed_said, case.closed_words) == (how.said, how.words)
    assert (case.closed_via, case.took_recommendation) == (how.door, how.took)
    # Only a word of theirs passes the stop.
    passed = [stop.passed_at for stop in after.terms.stops]
    assert passed == [None if how is MOVED_ON else SOON]


def test_a_mandate_that_stands_cannot_be_lifted(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        with pytest.raises(ValueError, match="is not held"):
            lift(transaction, mandate, MOVED_ON, now=SOON, closes_at=LATER)


@pytest.mark.parametrize(
    ("reason", "own_run", "how", "state"),
    [
        (HoldReason.RUN_PAUSED, True, HE_WROTE, StepState.FAILED),
        (HoldReason.REVIEW_FAILED, True, DO_THIS, StepState.FAILED),
        (HoldReason.NOT_STARTED, False, HE_WROTE, StepState.FAILED),
        # It goes on by itself, in the same attempt.
        (HoldReason.RUN_PAUSED, True, MOVED_ON, StepState.CLAIMED),
        # The hold was about something else.
        (HoldReason.RUN_PAUSED, False, HE_WROTE, StepState.CLAIMED),
        (HoldReason.HE_WROTE, False, HE_WROTE, StepState.CLAIMED),
    ],
)
def test_his_word_gives_up_an_attempt_that_did_not_go_on(
    store: Store,
    reason: HoldReason,
    own_run: bool,
    how: CaseEnding,
    state: StepState,
) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        run = _claim(transaction, mandate.mandate_id)
        why = Hold(reason, "What now?", None, run=run if own_run else None)
        held(transaction, mandate, why)
        waiting = read_back(transaction, mandate.mandate_id)

        lift(transaction, waiting, how, now=SOON, closes_at=LATER)

        step = last_step(transaction, mandate.mandate_id)
        # The run stays named, so that its pause does not hold the mandate again.
        assert read_back(transaction, mandate.mandate_id).hold_run == why.run

    assert step is not None
    assert step.state is state


def test_a_hold_about_no_run_keeps_the_run_of_the_one_before(store: Store) -> None:
    """Or a pause that the user dealt with would hold the mandate again once their
    session is back, or their "wait" is lifted."""
    paused = Hold(
        HoldReason.RUN_PAUSED, "Paused. How?", None, run="run-1", also=("run-2",)
    )
    with store.write() as transaction:
        mandate = given(transaction)
        held(transaction, mandate, paused)
        waiting = read_back(transaction, mandate.mandate_id)
        lift(transaction, waiting, DO_THIS, now=SOON, closes_at=LATER)

        held(transaction, read_back(transaction, mandate.mandate_id), STOPPED)

        after = read_back(transaction, mandate.mandate_id)
        assert (after.hold_run, after.hold_also) == ("run-1", ("run-2",))

        end(transaction, after, MandateEnd.REPLACED, SOON)

        ended = read_back(transaction, mandate.mandate_id)
        assert (ended.hold_run, ended.hold_also) == (None, ())


def test_a_hold_about_another_run_keeps_those_he_was_asked_about(
    store: Store,
) -> None:
    """A step that did not move names its own run alone."""
    paused = Hold(
        HoldReason.RUN_PAUSED, "Paused. How?", None, run="run-1", also=("run-2",)
    )
    not_moved = Hold(HoldReason.NOT_MOVED, "Not done. How?", None, run="run-3")
    with store.write() as transaction:
        mandate = given(transaction)
        for why in (paused, not_moved, paused):
            held(transaction, read_back(transaction, mandate.mandate_id), why)
            after = read_back(transaction, mandate.mandate_id)
            lift(transaction, after, DO_THIS, now=SOON, closes_at=LATER)

            named = {after.hold_run, *after.hold_also}
            assert after.hold_run == why.run
            assert named >= {"run-1", "run-2"}
            assert len(after.hold_also) == len(named) - 1


# --- ending -------------------------------------------------------------------


@pytest.mark.parametrize("reason", MandateEnd)
@pytest.mark.parametrize("was_held", [False, True])
def test_an_end_closes_the_case_and_leaves_the_step(
    store: Store, reason: MandateEnd, was_held: bool
) -> None:
    door = Door.CLI if reason is MandateEnd.WITHDRAWN else None
    with store.write() as transaction:
        mandate = given(transaction)
        _claim(transaction, mandate.mandate_id)
        number = held(transaction, mandate) if was_held else None

        now_stored = read_back(transaction, mandate.mandate_id)
        end(transaction, now_stored, reason, SOON, door=door)

        after = read_back(transaction, mandate.mandate_id)
        step = last_step(transaction, mandate.mandate_id)
        case = None if number is None else _case(transaction, number)

    assert (after.state, after.end_reason) == (MandateState.ENDED, reason)
    assert (after.ended_via, after.state_changed_at) == (door, SOON)
    assert (after.hold_reason, after.hold_detail, after.hold_run) == (None,) * 3
    assert step is not None
    assert (step.state, step.ended_at) == (StepState.LEFT, SOON)
    if case is not None:
        assert case.status.closed_reason is (
            CaseClosedReason.AGED
            if reason is MandateEnd.AGED
            else CaseClosedReason.MOVED_ON
        )


def test_an_ended_mandate_does_not_end_again(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        end(transaction, mandate, MandateEnd.FINISHED, SOON)
        ended = read_back(transaction, mandate.mandate_id)

        with pytest.raises(ValueError, match="has ended"):
            end(transaction, ended, MandateEnd.REPLACED, LATER)


def test_a_second_mandate_replaces_the_first_while_its_run_goes(store: Store) -> None:
    with store.write() as transaction:
        first = given(transaction)
        _claim(transaction, first.mandate_id)

        second = given(transaction, SECOND, now=SOON)

        replaced = read_back(transaction, first.mandate_id)
        step = last_step(transaction, first.mandate_id)
        assert claimed_step(transaction, second.mandate_id) is None

    assert (replaced.end_reason, replaced.state_changed_at) == (
        MandateEnd.REPLACED,
        SOON,
    )
    assert step is not None
    assert step.state is StepState.LEFT
    assert second.state is MandateState.STANDING


def test_a_second_mandate_closes_the_case_of_the_first(store: Store) -> None:
    with store.write() as transaction:
        first = given(transaction)
        number = held(transaction, first)

        # From the same session too: it carries the new one now.
        given(transaction, replace(TERMS, said_ids=(20,)), now=SOON)

        case = _case(transaction, number)

    assert case.status.closed_reason is CaseClosedReason.MOVED_ON
    assert (case.closed_said, case.closed_words, case.closed_via) == (None,) * 3


# --- what it waits for ----------------------------------------------------------


def test_a_mandate_waits_for_the_case_of_its_hold(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        number = held(transaction, mandate)
        waiting = read_back(transaction, mandate.mandate_id)

        assert mandate_waiting_for(transaction, _case(transaction, number)) == waiting
        # Row 2 is about its session's own questions.
        assert cases_waited_for(transaction, waiting, SOON) == ()

        lift(transaction, waiting, HE_WROTE, now=SOON, closes_at=LATER)
        assert mandate_waiting_for(transaction, _case(transaction, number)) is None


def test_a_mandate_waits_for_what_came_after_its_last_step(store: Store) -> None:
    earlier = OPENED_AT - timedelta(minutes=1)
    with store.write() as transaction:
        before = given(transaction, now=earlier)
        since_given = for_pm_case(transaction)
        judged = judging_case(transaction)
        for_pm_case(transaction, "conversation-2")

        found = cases_waited_for(transaction, before, OPENED_AT)
        assert [case.case_id for case in found] == [
            since_given.case_id,
            judged.case_id,
        ]
        for case in found:
            assert mandate_waiting_for(transaction, case) == before

        # Once a later step is claimed, what was open does not hold the plan up.
        claim_step(transaction, before.mandate_id, 100, StepPhase.DESIGN, SOON)
        end_claimed_step(transaction, before.mandate_id, StepState.DONE, SOON)
        assert cases_waited_for(transaction, before, SOON) == ()
        assert mandate_waiting_for(transaction, found[0]) is None


def test_nothing_waits_for_a_case_that_asks_nothing_or_is_over(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        name = for_pm_case(transaction)
        transaction.execute("UPDATE cases SET needs = 'nothing'")
        assert cases_waited_for(transaction, mandate, SOON) == ()
        assert (
            mandate_waiting_for(transaction, _case(transaction, name.case_id)) is None
        )

        transaction.execute("UPDATE cases SET needs = NULL")
        assert len(cases_waited_for(transaction, mandate, SOON)) == 1
        # It aged, though no sweep has recorded it.
        assert cases_waited_for(transaction, mandate, LATER) == ()
        aged = get_case(transaction, name.case_id, LATER)
        assert aged is not None
        assert mandate_waiting_for(transaction, aged) is None

        end(transaction, mandate, MandateEnd.WITHDRAWN, SOON, door=Door.PAGE)
        assert (
            mandate_waiting_for(transaction, _case(transaction, name.case_id)) is None
        )
    assert CONVERSATION == TERMS.conversation_id
