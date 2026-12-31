"""What a mandate tells a session to do, as the doors and the models are given it
(slice 325, D1): the parts of its terms that are not where it is carried."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from amoeba.store.mandate_rows import MandateTerms
from amoeba.store.mandate_values import StepPhase, WorkOrder


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class StopPart(_Frozen):
    """A place to stop before."""

    slice: int
    phase: StepPhase = StepPhase.DESIGN
    #: Whether the user had it go on there.
    passed: bool = False


class MandateParts(_Frozen):
    """The order, the extent, the stops and the conditions."""

    initiative: int
    order: WorkOrder
    through: StepPhase = StepPhase.BUILD
    last_slice: int | None = None
    stops: tuple[StopPart, ...] = ()
    #: The user's words on anything else to stop at.
    conditions: tuple[str, ...] = ()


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
