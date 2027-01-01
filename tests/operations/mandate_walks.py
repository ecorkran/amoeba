"""Mandates of the rig's session, moved as Amoeba moves them, for the walks of every
state (slice 325)."""

from __future__ import annotations

from store.mandate_support import READ, STOPPED, TERMS, another

from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_ends import CaseEnding
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.mandate_ends import Hold, give_mandate, hold, lift
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import claim_step
from amoeba.store.mandate_values import StepPhase
from amoeba.store.mandates import all_mandates, mandate_for
from operations.case_steps_support import (
    CONFIG,
    CONVERSATION,
    KEEP_DAYS,
    OPEN_DAYS,
    CaseRig,
)
from operations.message_support import RECIPIENT


def give_a_mandate(rig: CaseRig) -> int:
    """The user tells the rig's session to carry on, in words not used before."""
    with rig.store.write() as transaction:
        said = 1 + len(all_mandates(transaction))
        terms = another(
            member_id=RECIPIENT, conversation_id=CONVERSATION, said_ids=(said,)
        )
        return give_mandate(
            transaction,
            terms,
            READ,
            first_said=said,
            steps_left=9,
            now=rig.now,
            closes_at=rig.now + OPEN_DAYS,
        )


def claim_a_step(rig: CaseRig) -> str:
    """The mandate's next step is claimed; its run."""
    number = the_mandate(rig).mandate_id
    with rig.store.write() as transaction:
        step = claim_step(transaction, number, 100, StepPhase.DESIGN, rig.now)
    assert step is not None
    return step.run_id


def hold_the_mandate(rig: CaseRig, why: Hold = STOPPED) -> int:
    """The number of the case that says why."""
    mandate = the_mandate(rig)
    with rig.store.write() as transaction:
        return hold(
            transaction,
            mandate,
            why,
            now=rig.now,
            closes_at=rig.now + OPEN_DAYS,
            expires_at=rig.now + KEEP_DAYS,
        )


def hold_a_mandate(rig: CaseRig) -> int:
    give_a_mandate(rig)
    return hold_the_mandate(rig)


def lift_the_mandate(rig: CaseRig, how: CaseEnding) -> None:
    mandate = the_mandate(rig)
    with rig.store.write() as transaction:
        lift(transaction, mandate, how, now=rig.now, closes_at=rig.now + OPEN_DAYS)


def age_a_mandate(rig: CaseRig) -> int:
    """Nothing goes on with a mandate until its time is over; the number of the case
    that says so."""
    give_a_mandate(rig)
    rig.later(OPEN_DAYS)
    sweep(rig)
    with rig.store.read() as transaction:
        row = transaction.execute("SELECT MAX(case_id) FROM cases").fetchone()
    return int(row[0])


def sweep(rig: CaseRig) -> None:
    with rig.store.write() as transaction:
        sweep_cases(transaction, rig.now, sweep_times(CONFIG))


def the_mandate(rig: CaseRig) -> Mandate:
    """The one that has not ended."""
    with rig.store.read() as transaction:
        found = mandate_for(transaction, RECIPIENT, TERMS.initiative)
    assert found is not None
    return found
