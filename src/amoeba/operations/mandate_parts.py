"""What a mandate tells a session to do, as the doors and the models are given it
(slice 325, D1): the parts of its terms that are not where it is carried."""

from __future__ import annotations

from typing import Annotated, Final

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints

from amoeba.store.mandate_rows import MandateTerms
from amoeba.store.mandate_values import StepPhase, WorkOrder

#: How much one mandate can be given with. More is refused, and nothing is cut.
STOPS_MAX: Final = 50
CONDITIONS_MAX: Final = 10
CONDITION_MAX_CHARS: Final = 500
#: The number of an initiative or a slice; Context Forge's have three digits.
PlanNumber = Annotated[StrictInt, Field(ge=1, le=999_999)]
Condition = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=CONDITION_MAX_CHARS
    ),
]


class _Frozen(BaseModel):
    """An error quotes no input, which may be the user's words."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class StopPart(_Frozen):
    """A place to stop before."""

    slice: PlanNumber
    phase: StepPhase = StepPhase.DESIGN
    #: Whether the user had it go on there.
    passed: bool = False


class MandateParts(_Frozen):
    """The order, the extent, the stops and the conditions."""

    initiative: PlanNumber
    order: WorkOrder
    through: StepPhase = StepPhase.BUILD
    last_slice: PlanNumber | None = None
    stops: tuple[StopPart, ...] = Field(default=(), max_length=STOPS_MAX)
    #: The user's words on anything else to stop at.
    conditions: tuple[Condition, ...] = Field(default=(), max_length=CONDITIONS_MAX)

    def same_as(self, other: MandateParts) -> bool:
        """Whether both tell the session to do the same, whatever was passed since."""
        return self._told() == other._told()

    def _told(self) -> tuple[object, ...]:
        stops = frozenset((stop.slice, stop.phase) for stop in self.stops)
        conditions = frozenset(self.conditions)
        extent = (self.through, self.last_slice)
        return (self.initiative, self.order, extent, stops, conditions)


def parts_of(terms: MandateTerms) -> MandateParts:
    return MandateParts(
        initiative=terms.initiative,
        order=terms.order,
        through=terms.through,
        last_slice=terms.last_slice,
        stops=tuple(
            StopPart(
                slice=stop.slice, phase=stop.phase, passed=stop.passed_at is not None
            )
            for stop in terms.stops
        ),
        conditions=terms.conditions,
    )
