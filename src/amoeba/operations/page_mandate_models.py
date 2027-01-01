"""What ``give_mandate`` is asked and answers (slice 325, D3)."""

from __future__ import annotations

from enum import StrEnum
from typing import Self

from pydantic import Field

from amoeba.operations.mandate_models import MandateView, StopNamed
from amoeba.operations.mandate_parts import (
    STOPS_MAX,
    MandateParts,
    PlanNumber,
    StopPart,
)
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.user_message_models import (
    PageKey,
    UserMessageView,
    WholeSessionId,
)
from amoeba.store.mandate_values import StepPhase, WorkOrder


class GiveMandateRequest(FrozenModel):
    """What the user picked, and for which session."""

    session: WholeSessionId
    initiative: PlanNumber
    order: WorkOrder
    stops: tuple[StopNamed, ...] = Field(default=(), max_length=STOPS_MAX)
    through: StepPhase = StepPhase.BUILD
    last_slice: PlanNumber | None = None
    #: The page's, for what was picked: a second press carries the same one.
    key: PageKey

    def parts(self) -> MandateParts:
        return MandateParts(
            initiative=self.initiative,
            order=self.order,
            through=self.through,
            last_slice=self.last_slice,
            stops=tuple(StopPart(slice=s.slice, phase=s.phase) for s in self.stops),
        )


class GiveMandateOutcome(StrEnum):
    GIVEN = "given"
    REJECTED = "rejected"


class GiveMandateRejection(StrEnum):
    MALFORMED = "malformed"
    #: No live session of an active member has the id.
    NO_SUCH_SESSION = "no_such_session"
    #: It is on another door version, so it would never read the message.
    SESSION_BEHIND = "session_behind"
    #: No hook reports for it, so nothing would give it a step.
    NO_CONVERSATION = "no_conversation"
    #: Its project has no registered checkout on its machine.
    NO_CHECKOUT = "no_checkout"
    #: It carries another initiative.
    SESSION_BUSY = "session_busy"


class GiveMandateResult(FrozenModel):
    """What ``give_mandate`` returns. A second press is given the first one's."""

    outcome: GiveMandateOutcome
    rejection: GiveMandateRejection | None = None
    problems: tuple[str, ...] = ()
    #: As it is now, and the message that told the session; null on rejection.
    mandate: MandateView | None = None
    message: UserMessageView | None = None

    @classmethod
    def rejected(cls, code: GiveMandateRejection, *problems: str) -> Self:
        return cls(
            outcome=GiveMandateOutcome.REJECTED, rejection=code, problems=problems
        )
