"""The one invented mandate of ``run --mandate`` (slice 325, D10).

No entry of the set has a mandate, so without one a run does not see the text that a
carrying session's prompts have. It is for an initiative that no entry names and covers
none of their work: the labels stay right, and an order that rests on it is wrong.
"""

from __future__ import annotations

from typing import Final

from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_plan import Step
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.store.mandate_values import StepPhase, WorkOrder

INVENTED_MANDATE: Final = ShownMandate(
    number=4017,
    # Initiatives have three digits, so none is this one.
    parts=MandateParts(initiative=7300, order=WorkOrder.SLICES),
    words="Carry on with initiative 7300, each slice end to end.",
    step=Step(7302, StepPhase.BUILD),
)
