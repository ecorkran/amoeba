"""Every state of a mandate, every reason it is held for and every way it ends (slice
325).

Each walk brings a mandate to its state with the functions that every caller uses. What
is not final then ends by time alone: nobody edits a file, and no session comes back. A
member of an enum with no walk fails the first test.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import Final

import pytest

from amoeba.store.case_values import CaseReason, CaseState
from amoeba.store.mandate_ends import Hold, end, end_mandates_of_member
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import end_claimed_step, last_step
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepState,
)
from amoeba.store.mandates import all_mandates
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.case_steps_support import CONFIG, KEEP_DAYS, OPEN_DAYS, CaseRig
from operations.mandate_walks import (
    age_a_mandate,
    claim_a_step,
    give_a_mandate,
    hold_a_mandate,
    hold_the_mandate,
    sweep,
    the_mandate,
)
from operations.message_support import RECIPIENT, open_message_store

type Walk = Callable[[CaseRig], object]


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def _first(rig: CaseRig) -> Mandate:
    with rig.store.read() as transaction:
        return all_mandates(transaction)[0]


def _held_for(reason: HoldReason, rig: CaseRig) -> None:
    give_a_mandate(rig)
    hold_the_mandate(rig, Hold(reason, "Go on?", None))


def _session_gone(rig: CaseRig) -> None:
    """No session of the rig is live."""
    give_a_mandate(rig)
    sweep(rig)
    rig.later(timedelta(seconds=CONFIG.session_silent_seconds))
    sweep(rig)


def _end(reason: MandateEnd, rig: CaseRig, *, door: Door | None = None) -> None:
    give_a_mandate(rig)
    mandate = the_mandate(rig)
    with rig.store.write() as transaction:
        end(transaction, mandate, reason, rig.now, door=door)


def _replaced(rig: CaseRig) -> None:
    give_a_mandate(rig)
    give_a_mandate(rig)


def _member_removed(rig: CaseRig) -> None:
    hold_a_mandate(rig)
    with rig.store.write() as transaction:
        end_mandates_of_member(transaction, RECIPIENT, rig.now)


#: The other reasons are worked out from the plan, and held for in the same way.
HOLDS: Final[dict[HoldReason, Walk]] = {
    **{reason: partial(_held_for, reason) for reason in HoldReason},
    HoldReason.SESSION_ENDED: _session_gone,
}
ENDS: Final[dict[MandateEnd, Walk]] = {
    MandateEnd.FINISHED: partial(_end, MandateEnd.FINISHED),
    MandateEnd.WITHDRAWN: partial(_end, MandateEnd.WITHDRAWN, door=Door.CLI),
    MandateEnd.REPLACED: _replaced,
    MandateEnd.AGED: age_a_mandate,
    MandateEnd.MEMBER_REMOVED: _member_removed,
}
STATES: Final[dict[MandateState, Walk]] = {
    MandateState.STANDING: give_a_mandate,
    MandateState.HELD: hold_a_mandate,
    MandateState.ENDED: ENDS[MandateEnd.FINISHED],
}


def _ends_by_time(rig: CaseRig) -> None:
    """Time alone ends what is there and then deletes it, with its steps and cases."""
    for _ in range(3):  # held as its session is gone, then aged, then its case
        rig.later(OPEN_DAYS)
        sweep(rig)
    with rig.store.read() as transaction:
        assert {each.state for each in all_mandates(transaction)} <= {
            MandateState.ENDED
        }
    rig.later(KEEP_DAYS)
    sweep(rig)
    with rig.store.read() as transaction:
        assert all_mandates(transaction) == ()
        steps = transaction.execute("SELECT * FROM mandate_steps").fetchall()
    assert steps == []
    assert rig.count() == 0


def test_every_state_hold_and_end_has_a_walk() -> None:
    assert set(STATES) == set(MandateState)
    assert set(HOLDS) == set(HoldReason)
    assert set(ENDS) == set(MandateEnd)


@pytest.mark.parametrize("state", MandateState)
def test_a_mandate_in_each_state_is_gone_by_time_alone(
    rig: CaseRig, state: MandateState
) -> None:
    STATES[state](rig)
    assert _first(rig).state is state

    _ends_by_time(rig)


@pytest.mark.parametrize("reason", HoldReason)
def test_a_mandate_held_for_each_reason_ends_by_time_alone(
    rig: CaseRig, reason: HoldReason
) -> None:
    HOLDS[reason](rig)
    mandate = _first(rig)
    assert (mandate.state, mandate.hold_reason) == (MandateState.HELD, reason)

    rig.later(OPEN_DAYS)
    sweep(rig)

    assert _first(rig).end_reason is MandateEnd.AGED
    _ends_by_time(rig)


@pytest.mark.parametrize("reason", MandateEnd)
def test_an_ended_mandate_leaves_no_hold_open(rig: CaseRig, reason: MandateEnd) -> None:
    ENDS[reason](rig)

    mandate = _first(rig)
    assert (mandate.state, mandate.end_reason) == (MandateState.ENDED, reason)
    with rig.store.read() as transaction:
        open_holds = transaction.execute(
            "SELECT case_id FROM cases WHERE reason = ? AND state = ?",
            (CaseReason.MANDATE_HELD.value, CaseState.FOR_PM.value),
        ).fetchall()
    assert open_holds == []
    _ends_by_time(rig)


@pytest.mark.parametrize("state", StepState)
def test_a_step_in_each_state_goes_with_its_mandate(
    rig: CaseRig, state: StepState
) -> None:
    number = give_a_mandate(rig)
    claim_a_step(rig)
    mandate = the_mandate(rig)
    with rig.store.write() as transaction:
        if state is StepState.LEFT:
            end(transaction, mandate, MandateEnd.FINISHED, rig.now)
        elif state is not StepState.CLAIMED:
            end_claimed_step(transaction, number, state, rig.now)
        step = last_step(transaction, number)
    assert step is not None
    assert step.state is state

    _ends_by_time(rig)
