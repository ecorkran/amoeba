"""What the user's words order, as a model read them (slice 325, D2). Plain values."""

from __future__ import annotations

from dataclasses import dataclass

from amoeba.store.mandate_values import StepPhase, WorkOrder


@dataclass(frozen=True)
class StopRead:
    """A passage that is a place or a condition to stop at."""

    words: str
    #: Null when the passage names none by its number, as every condition does.
    slice: int | None = None
    phase: StepPhase | None = None


@dataclass(frozen=True)
class OrderRead:
    """What their words order. Each ``words`` was copied from them."""

    orders_it: bool
    #: Null when they name none.
    order: WorkOrder | None = None
    order_words: str = ""
    through: StepPhase = StepPhase.BUILD
    first_slice: int | None = None
    last_slice: int | None = None
    extent_words: str = ""
    stops: tuple[StopRead, ...] = ()
