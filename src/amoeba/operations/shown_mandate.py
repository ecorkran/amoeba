"""The mandate of a session as the judge and the check are shown it, and what it allows
(slice 325, D10). Pure.

It allows the one step it is on: that step's work, and the merge that ends a build. The
instructions on it are ``mandate_instructions.md``, shipped beside this module, which is
in a prompt only when there is a mandate.
"""

from __future__ import annotations

import re
from enum import StrEnum
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict

from amoeba.operations.guarded_actions import GrantKind, GuardedAction
from amoeba.operations.mandate_models import MandateView
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_plan import Step
from amoeba.operations.mandate_texts import parts_words, step_words
from amoeba.store.mandate_values import MandateState, StepPhase, StepState

MANDATE_INSTRUCTIONS_FILE_NAME: Final = "mandate_instructions.md"
#: How its section begins in both prompts.
MANDATE_SECTION: Final = "=== What the user told this session to carry on with ==="
#: A number in an order that may be a slice's: not one of an issue or a pull request,
#: nor a part of a word, a version, a date or a run's id.
_NUMBER: Final = re.compile(
    r"(?<![\w.#])(?<!PR )(?<!request )(?<!issue )(\d{1,5})(?!\w|\.\d)", re.IGNORECASE
)


class Reader(StrEnum):
    """Who is told of the mandate. Each has a part of the instructions of its own, which
    begins with its mark and ends at the next."""

    JUDGE = "{{JUDGE}}"
    CHECK = "{{CHECK}}"


class ShownMandate(BaseModel):
    """A mandate that stands, with the step it is on."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    number: int
    parts: MandateParts
    #: The user's own.
    words: str
    #: The step that is claimed and not ended; null between two steps.
    step: Step | None

    def covers(self, action: GuardedAction, on: str) -> bool:
        """Whether an order of ``action`` on this thing is for the step it is on. One
        that names another slice is not, and a merge only ends a build."""
        if self.step is None:
            return False
        if action is GuardedAction.MERGE and self.step.phase is not StepPhase.BUILD:
            return False
        digits = len(str(self.parts.initiative))
        its_own = {self.parts.initiative, self.step.slice}
        return all(
            int(found) in its_own
            for found in _NUMBER.findall(on)
            if len(found) >= digits
        )


def shown_mandate(view: MandateView | None) -> ShownMandate | None:
    """The mandate as it is shown; ``None`` for one that is held or has ended, since
    that allows nothing and no step follows."""
    if view is None or view.state is not MandateState.STANDING:
        return None
    last = view.step
    step = (
        Step(last.slice, last.phase)
        if last is not None and last.state is StepState.CLAIMED
        else None
    )
    return ShownMandate(
        number=view.mandate,
        parts=view.parts,
        words=view.words,
        step=step,
    )


def mandate_name(number: int) -> str:
    return f"{GrantKind.MANDATE} {number}"


def mandate_part(mandate: ShownMandate | None, reader: Reader) -> str:
    """What follows a prompt's instructions when there is a mandate: what it means to
    ``reader``, and the mandate. Empty when there is none."""
    if mandate is None:
        return ""
    path = Path(__file__).with_name(MANDATE_INSTRUCTIONS_FILE_NAME)
    both, *own = re.split(r"(\{\{[A-Z]+\}\}\n)", path.read_text(encoding="utf-8"))
    parts = dict(zip(own[::2], own[1::2], strict=True))
    its_step = "no step now" if mandate.step is None else step_words(mandate.step)
    return (
        f"\n{both}{parts[f'{reader}\n']}\n"
        f"{MANDATE_SECTION}\n"
        f"[{mandate_name(mandate.number)}] initiative {mandate.parts.initiative}: "
        f"{parts_words(mandate.parts)}\n"
        f"The step it is on: {its_step}\n"
        f"The user:\n{mandate.words}\n\n"
    )
