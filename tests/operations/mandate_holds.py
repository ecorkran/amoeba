"""One hold for each reason, worded as Amoeba words it (slice 325, D7)."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

from amoeba.operations.mandate_outcomes import Held
from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    Step,
    Unread,
    UnreadPart,
)
from amoeba.operations.mandate_questions import hold_of
from amoeba.store.mandate_ends import Hold
from amoeba.store.mandate_values import HoldReason, StepPhase
from operations.case_steps_support import CONFIG
from operations.mandate_looks import paused, run
from operations.mandate_rig import MandateRig
from operations.mandate_walks import hold_the_mandate, sweep

_STEP: Final = Step(100, StepPhase.DESIGN)
_ENDED: Final = run("ended", "completed")

#: Every hold that the end of a turn makes, by its reason.
HOLDS: Final[dict[HoldReason, Hold]] = {
    held.reason: hold_of(held, 100)
    for held in (
        Held(HoldReason.STOP, step=_STEP),
        Held(HoldReason.HE_WROTE, step=_STEP, words="wait"),
        Held(
            HoldReason.OPEN_DECISIONS,
            step=_STEP,
            run=_ENDED,
            missing=(Missing(kind=MissingKind.OPEN_DECISIONS, names=("D3",)),),
        ),
        Held(
            HoldReason.REVIEW_FAILED,
            step=_STEP,
            run=_ENDED,
            missing=(Missing(kind=MissingKind.GATE_REFUSED, names=("CONCERNS",)),),
        ),
        Held(HoldReason.RUN_PAUSED, step=_STEP, run=paused("stuck")),
        Held(HoldReason.NOT_MOVED, step=_STEP, run=_ENDED),
        Held(HoldReason.NOT_STARTED, step=_STEP),
        Held(HoldReason.NOT_IN_PLAN, names=("340",)),
        Held(HoldReason.UNNUMBERED, names=("Tidy up",)),
        Held(
            HoldReason.UNREADABLE,
            unread=(Unread(part=UnreadPart.PLAN, detail="cf: exit 1"),),
        ),
    )
}
#: The reasons with something to press, and those that only the user's words answer.
TO_PRESS: Final = [why for why, hold in HOLDS.items() if hold.recommendation]
TO_WORD: Final = [why for why in HoldReason if why not in TO_PRESS]


def hold_it(rig: MandateRig, reason: HoldReason = HoldReason.STOP) -> int:
    """The rig's mandate is held for ``reason``; the number of the case that says so.
    For ``session_ended`` its session is gone first."""
    if reason is not HoldReason.SESSION_ENDED:
        return hold_the_mandate(rig, HOLDS[reason])
    session_goes(rig)
    held = rig.mandate()
    assert held.hold_reason is HoldReason.SESSION_ENDED
    with rig.store.read() as transaction:
        row = transaction.execute("SELECT MAX(case_id) FROM cases").fetchone()
    return int(row[0])


def session_goes(rig: MandateRig) -> None:
    """The session is heard of no more, for as long as the sweep waits for it."""
    rig.later(timedelta(seconds=CONFIG.session_stale_seconds + 1))
    sweep(rig)
    rig.later(timedelta(seconds=CONFIG.session_silent_seconds))
    sweep(rig)
