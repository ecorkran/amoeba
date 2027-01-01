"""What an agent recorded of a mandate, held against what the user's words were read to
say (slice 325, D2, steps 4 and 5). Pure.

What stops more often, or ends sooner, than they said is kept. Anything that would have
the session do more than they said, or that leaves out a place to stop, is a
difference.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

from amoeba.operations.check_input import TypedWords
from amoeba.operations.grants import holds_words
from amoeba.operations.mandate_orders import OrderRead, StopRead
from amoeba.operations.mandate_parts import MandateParts, StopPart
from amoeba.operations.mandate_plan import PHASES, Step
from amoeba.operations.mandate_texts import order_words, stop_words, work_words
from amoeba.store.mandate_values import StepPhase

#: A recorded condition is the passage that was read when one holds the other, and it is
#: at least this much of it: two copies of one sentence can begin and end elsewhere.
_SAME_PASSAGE_SHARE: Final = 0.5


class DifferenceKind(StrEnum):
    #: They do not tell the session to carry on with it.
    NOT_ORDERED = "not_ordered"
    ORDER = "order"
    #: The mandate would do more than they said.
    EXTENT = "extent"
    STOP = "stop"
    CONDITION = "condition"


@dataclass(frozen=True)
class Difference:
    """One thing in which the record is not what they said."""

    kind: DifferenceKind
    #: What their words say, for whoever made the record.
    says: str
    #: Their words that say it, or all of them when none do.
    words: str


def order_matters(left: Sequence[Step], through: StepPhase) -> bool:
    """Whether the two orders differ for the steps that are left."""
    return through is not StepPhase.DESIGN and len({step.slice for step in left}) > 1


def differences(
    read: OrderRead,
    parts: MandateParts,
    left: Sequence[Step],
    typed: Iterable[TypedWords],
) -> tuple[Difference, ...]:
    """Where ``parts``, which have the steps ``left``, are not what ``read`` found."""
    if not read.orders_it:
        words = "\n".join(one.text for one in typed)
        says = f"they do not order that initiative {parts.initiative} is carried on"
        return (Difference(DifferenceKind.NOT_ORDERED, says, words),)
    return (
        *_order(read, parts, left),
        *_extent(read, parts, left),
        *(_missing_stop(stop) for stop in read.stops if not _is_recorded(stop, parts)),
    )


def _order(
    read: OrderRead, parts: MandateParts, left: Sequence[Step]
) -> list[Difference]:
    if read.order in (None, parts.order) or not order_matters(left, parts.through):
        return []
    says = f"the order is {order_words(read.order, parts.through)}"
    return [Difference(DifferenceKind.ORDER, says, read.order_words)]


def _extent(
    read: OrderRead, parts: MandateParts, left: Sequence[Step]
) -> list[Difference]:
    further = _index(parts.through) > _index(read.through)
    longer = read.last_slice is not None and (
        parts.last_slice is None or parts.last_slice > read.last_slice
    )
    first = read.first_slice
    before = {step.slice for step in left if first is not None and step.slice < first}
    says: list[str] = []
    if further or longer:
        theirs = parts.model_copy(
            update={"through": read.through, "last_slice": read.last_slice}
        )
        says.append(f"it goes as far as this: {work_words(theirs)}")
    if before:
        numbers = ", ".join(map(str, sorted(before)))
        says.append(f"it begins at {first}, and {numbers} would be done before that")
    return [Difference(DifferenceKind.EXTENT, one, read.extent_words) for one in says]


def _is_recorded(stop: StopRead, parts: MandateParts) -> bool:
    if stop.slice is None:
        return any(_same_passage(one, stop.words) for one in parts.conditions)
    phase = stop.phase or StepPhase.DESIGN
    never_reached = _index(phase) > _index(parts.through) or (
        parts.last_slice is not None and stop.slice > parts.last_slice
    )
    return never_reached or any(
        (one.slice, one.phase) == (stop.slice, phase) for one in parts.stops
    )


def _missing_stop(stop: StopRead) -> Difference:
    if stop.slice is None:
        return Difference(
            DifferenceKind.CONDITION, "they name something to stop at", stop.words
        )
    part = StopPart(slice=stop.slice, phase=stop.phase or StepPhase.DESIGN)
    return Difference(
        DifferenceKind.STOP, f"it stops before {stop_words([part])}", stop.words
    )


def _same_passage(condition: str, passage: str) -> bool:
    if holds_words(condition, passage):
        return True
    long_enough = len(condition) >= len(passage) * _SAME_PASSAGE_SHARE
    return long_enough and holds_words(passage, condition)


def _index(phase: StepPhase) -> int:
    return PHASES.index(phase)
