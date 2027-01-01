"""What ``carry_on`` and ``carry_stop`` are asked and answer, and a mandate as every
view shows it (slice 325, API Contracts).

No error of a request quotes what it was given: it may be the user's words.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Final, Self

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from amoeba.operations.mandate_parts import (
    CONDITIONS_MAX,
    STOPS_MAX,
    Condition,
    MandateParts,
    PlanNumber,
    StopPart,
)
from amoeba.operations.member_name import MemberName
from amoeba.operations.said_models import SaidNumber
from amoeba.store.activity_position import MAX_ROW_NUMBER
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
    WorkOrder,
)
from amoeba.store.vocabulary import Door

#: The most of the user's records one mandate is given with.
SAID_MAX: Final = 3
#: What the agent does once the mandate is given.
END_YOUR_TURN: Final = "End your turn now: Amoeba gives the first step then."

#: The records a mandate is given with.
SaidNumbers = Annotated[
    tuple[SaidNumber, ...], Field(min_length=1, max_length=SAID_MAX)
]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


# --- A mandate as it is shown ------------------------------------------------------


class MandateStepView(_Model):
    """The step of a mandate that was claimed last."""

    slice: int
    phase: StepPhase
    #: Which step of the mandate it is, and which try at it, from 1.
    number: int
    attempt: int
    run_id: str
    state: StepState
    claimed_at: datetime
    #: Null while it is claimed.
    ended_at: datetime | None


class MandateHoldView(_Model):
    """Why a mandate is held. ``question`` may quote what an agent or the user wrote."""

    reason: HoldReason
    detail: str | None
    #: The run that the last hold was about.
    run: str | None
    #: The case that asks the user, and its question.
    case: int
    question: str


class MandateView(_Model):
    """One time the user told a session to carry on."""

    mandate: int
    member: MemberName
    machine: str
    #: The checkout there, in which the plan is read and the runs are started.
    directory: str
    conversation: str
    parts: MandateParts
    #: The user's records, and their words.
    said: tuple[int, ...]
    words: str
    given_via: Door
    given_at: datetime
    state: MandateState
    #: Set exactly while it is held.
    hold: MandateHoldView | None
    #: Set exactly when it has ended; ``ended_via`` with ``withdrawn`` alone.
    end_reason: MandateEnd | None
    ended_via: Door | None
    state_changed_at: datetime
    #: When it ends by age if nothing goes on with it.
    closes_at: datetime
    #: As of the last look at the plan; null before the first.
    steps_left: int | None
    step: MandateStepView | None
    #: Whether the session that carries it runs; null once it has ended.
    session_lives: bool | None


# --- carry_on ----------------------------------------------------------------------


class StopNamed(_Model):
    """A place to stop before, as the user named it."""

    slice: PlanNumber
    phase: StepPhase = StepPhase.DESIGN


class CarryOnRequest(_Model):
    """What an agent records of what the user said."""

    initiative: PlanNumber
    said: SaidNumbers
    #: Null when the user named none.
    order: WorkOrder | None = None
    stops: tuple[StopNamed, ...] = Field(default=(), max_length=STOPS_MAX)
    through: StepPhase = StepPhase.BUILD
    last_slice: PlanNumber | None = None
    conditions: tuple[Condition, ...] = Field(default=(), max_length=CONDITIONS_MAX)

    def parts(self, order: WorkOrder) -> MandateParts:
        return MandateParts(
            initiative=self.initiative,
            order=order,
            through=self.through,
            last_slice=self.last_slice,
            stops=tuple(StopPart(slice=s.slice, phase=s.phase) for s in self.stops),
            conditions=self.conditions,
        )


class CarryOnOutcome(StrEnum):
    GIVEN = "given"
    #: The same call gave it before.
    UNCHANGED = "unchanged"
    REJECTED = "rejected"


class CarryOnRejection(StrEnum):
    MALFORMED = "malformed"
    NOT_A_MEMBER = "not_a_member"
    NO_SUCH_INITIATIVE = "no_such_initiative"
    NO_SLICE_PLAN = "no_slice_plan"
    UNNUMBERED_SLICES = "unnumbered_slices"
    NO_SUCH_SLICE = "no_such_slice"
    NOTHING_LEFT = "nothing_left"
    PLAN_UNREADABLE = "plan_unreadable"
    NO_SUCH_RECORD = "no_such_record"
    #: The user's words have given a mandate already.
    RECORD_USED = "record_used"
    #: They named no order, and it matters.
    ORDER_MISSING = "order_missing"
    NOT_WHAT_WAS_SAID = "not_what_was_said"
    #: The session carries another initiative.
    SESSION_BUSY = "session_busy"
    #: The reading of their words failed. Nothing is recorded.
    CHECK_FAILED = "check_failed"


class CarryOnResult(_Model):
    """What ``carry_on`` returns. Only ``not_what_was_said`` quotes the user."""

    outcome: CarryOnOutcome
    rejection: CarryOnRejection | None = None
    problems: tuple[str, ...] = ()
    mandate: MandateView | None = None
    #: What the agent does next; set with ``given``.
    next: str | None = None

    @classmethod
    def rejected(cls, rejection: CarryOnRejection, *problems: str) -> Self:
        return cls(
            outcome=CarryOnOutcome.REJECTED, rejection=rejection, problems=problems
        )


# --- carry_stop --------------------------------------------------------------------


class CarryStopRequest(_Model):
    mandate: Annotated[StrictInt, Field(ge=1, le=MAX_ROW_NUMBER)]


class CarryStopOutcome(StrEnum):
    STOPPED = "stopped"
    #: It had ended already.
    UNCHANGED = "unchanged"
    REJECTED = "rejected"


class CarryStopRejection(StrEnum):
    MALFORMED = "malformed"
    NO_SUCH_MANDATE = "no_such_mandate"


class CarryStopResult(_Model):
    """What ``carry_stop`` returns."""

    outcome: CarryStopOutcome
    rejection: CarryStopRejection | None = None
    problems: tuple[str, ...] = ()
    #: As it is now; null when it was rejected.
    mandate: MandateView | None = None
    #: The run of the step it was on when it ended, which goes on by itself; null when
    #: it was on none.
    run: str | None = None

    @classmethod
    def rejected(cls, rejection: CarryStopRejection, *problems: str) -> Self:
        return cls(
            outcome=CarryStopOutcome.REJECTED, rejection=rejection, problems=problems
        )


# --- list mandates -----------------------------------------------------------------


class MandatesView(_Model):
    """``list mandates``: those that go on in the order they were given, then with
    ``all`` the ended ones, the newest first."""

    #: Whether steps are given at all: ``stand_in_decides`` in the hub's config.
    decides: bool
    #: Set when a hold's question is shown, which can quote an agent.
    notice: str | None
    mandates: tuple[MandateView, ...]
