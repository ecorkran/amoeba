"""What a case that waits on the user says of itself, under its question (slice 324, UI
Specifications). Pure: no I/O."""

from __future__ import annotations

from typing import Final

from amoeba.cli.render.case import reason_text
from amoeba.cli.render.mandates import steps_left_words
from amoeba.operations.needs_you_models import LookedAtView, NeedsYouCase, Stalls
from amoeba.store.case_values import CaseReason

RECOMMENDS_LABEL: Final = "recommends"
WHY_LABEL: Final = "why it is yours"
LOOKED_AT_LABEL: Final = "looked at"
STALLED_LABEL: Final = "stalled"
#: After the name of a look-up that could not be told.
TOLD_NOTHING: Final = "told nothing"
STALLED_WORDS: Final = "that session waits"


def case_facts(
    case: NeedsYouCase, stalls: Stalls
) -> tuple[tuple[str, str | None], ...]:
    """Each fact as its label and its text; ``None`` for one there is none of."""
    looked_at = "; ".join(_look_up(each) for each in case.looked_at)
    return (
        (RECOMMENDS_LABEL, case.recommendation),
        (WHY_LABEL, _why(case)),
        (LOOKED_AT_LABEL, looked_at or None),
        (STALLED_LABEL, _stalled(case, stalls)),
    )


def _stalled(case: NeedsYouCase, stalls: Stalls) -> str | None:
    if case.mandate is not None:
        carrying = f"carrying on with {case.mandate.initiative}"
        left = case.mandate.steps_left
        if left is None:
            return carrying
        return f"{carrying}, {steps_left_words(left)}"
    return STALLED_WORDS if stalls is Stalls.SESSION else None


def _why(case: NeedsYouCase) -> str:
    """The judge's own words when it left the case, else the reason and what is known
    of it."""
    if case.why is None:
        return reason_text(case.reason)
    if case.reason is CaseReason.LEFT_TO_PM:
        return case.why
    return f"{reason_text(case.reason)}: {case.why}"


def _look_up(look_up: LookedAtView) -> str:
    name = look_up.name.value
    told = name if look_up.known else f"{name} {TOLD_NOTHING}"
    return f"{told}: {look_up.fact}" if look_up.fact else told
