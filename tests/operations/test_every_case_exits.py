"""Every state of a case and every reason has an end nobody edits a file for (320).

Each walk brings a case to its state, or to the user for its reason, with the steps
alone. It then ends by their next message, an answer, a dismissal, or time. A member of
an enum with no walk fails the first test.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Final

import pytest

from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_ends import close_answered, close_dismissed
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.case_steps_support import (
    CONFIG,
    JUDGED_FOR,
    KEEP_DAYS,
    OPEN_DAYS,
    CaseRig,
    check_document,
    order_document,
)
from operations.message_support import open_message_store

type Walk = Callable[[CaseRig], int]


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def _judging(rig: CaseRig) -> int:
    return rig.open_judged()[0]


def _settled(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case)
    return case


def _left(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case, verdict="for_pm")
    return case


def _declined(rig: CaseRig) -> int:
    case = _settled(rig)
    rig.decline(case)
    return case


def _failed(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case, verdict="failed")
    return case


def _no_grant(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case, check=check_document(order_document("destroy")))
    return case


def _unclear(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case, verdict="unclear", detail="It does not say which review.")
    return case


def _check_failed(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.settle(case, verdict="unchecked", detail="the model took too long")
    return case


def _no_reply(rig: CaseRig) -> int:
    case = _judging(rig)
    rig.later(JUDGED_FOR)
    return case


def _unknown(rig: CaseRig) -> int:
    return rig.open(unjudged="member_unknown", here=None).case


def _stopped(rig: CaseRig) -> int:
    rig.configure(stand_in_decides=False)
    return rig.open().case


def _closed(rig: CaseRig) -> int:
    case = _left(rig)
    rig.say("entry-closing")
    return case


TO_STATE: Final[dict[CaseState, Walk]] = {
    CaseState.JUDGING: _judging,
    CaseState.SETTLED: _settled,
    CaseState.FOR_PM: _left,
    CaseState.CLOSED: _closed,
}
TO_REASON: Final[dict[CaseReason, Walk]] = {
    CaseReason.LEFT_TO_PM: _left,
    CaseReason.DECLINED: _declined,
    CaseReason.MODEL_FAILED: _failed,
    CaseReason.NO_REPLY: _no_reply,
    CaseReason.TURN_LIMIT: lambda rig: rig.open(unjudged="turn_limit").case,
    CaseReason.OTHER_HOOK: lambda rig: rig.open(unjudged="other_hook").case,
    CaseReason.MEMBER_UNKNOWN: _unknown,
    CaseReason.DECISIONS_STOPPED: _stopped,
    CaseReason.NO_GRANT: _no_grant,
    CaseReason.UNCLEAR: _unclear,
    CaseReason.CHECK_FAILED: _check_failed,
}


def _answer(rig: CaseRig, case: int) -> None:
    with rig.store.write() as transaction:
        sweep_cases(transaction, rig.now, sweep_times(CONFIG))  # as every caller has
        assert close_answered(
            transaction,
            case,
            "Leave it.",
            said=None,
            door=Door.CLI,
            took=False,
            now=rig.now,
        )


def _dismiss(rig: CaseRig, case: int) -> None:
    with rig.store.write() as transaction:
        sweep_cases(transaction, rig.now, sweep_times(CONFIG))
        assert close_dismissed(transaction, case, None, door=Door.CLI, now=rig.now)


ENDINGS: Final[dict[CaseClosedReason, Callable[[CaseRig, int], object]]] = {
    CaseClosedReason.HE_WROTE: lambda rig, _: rig.say("entry-next"),
    CaseClosedReason.AGED: lambda rig, _: rig.later(OPEN_DAYS),
    CaseClosedReason.ANSWERED: _answer,
    CaseClosedReason.DISMISSED: _dismiss,
}


#: What only a mandate brings a case to: pending until its walks are here (325).
PENDING_REASONS: Final = {CaseReason.MANDATE_HELD, CaseReason.MANDATE_ENDED}
PENDING_ENDINGS: Final = {CaseClosedReason.MOVED_ON}


def test_every_state_and_reason_has_a_walk() -> None:
    assert set(TO_STATE) == set(CaseState)
    assert set(TO_REASON) == set(CaseReason) - PENDING_REASONS
    assert set(ENDINGS) == set(CaseClosedReason) - PENDING_ENDINGS


@pytest.mark.parametrize("state", CaseState)
def test_a_case_in_each_state_ends_by_time_and_is_deleted(
    rig: CaseRig, state: CaseState
) -> None:
    case = TO_STATE[state](rig)
    assert rig.case(case).status.state is state

    rig.later(JUDGED_FOR + OPEN_DAYS)
    ended = rig.case(case).status.state
    assert ended is (
        CaseState.SETTLED if state is CaseState.SETTLED else CaseState.CLOSED
    )

    rig.later(KEEP_DAYS)
    rig.say("entry-anywhere", conversation="conversation-9")
    assert rig.count() == 0


@pytest.mark.parametrize("reason", TO_REASON)
@pytest.mark.parametrize("ending", ENDINGS)
def test_a_case_that_is_his_for_each_reason_ends_each_way(
    rig: CaseRig, reason: CaseReason, ending: CaseClosedReason
) -> None:
    case = TO_REASON[reason](rig)
    status = rig.case(case).status
    assert (status.state, status.reason) == (CaseState.FOR_PM, reason)

    ENDINGS[ending](rig, case)

    status = rig.case(case).status
    assert (status.state, status.closed_reason) == (CaseState.CLOSED, ending)
    assert status.reason is reason
