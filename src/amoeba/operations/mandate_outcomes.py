"""What ``mandate_next`` is asked and what it answers (slice 325, D5): plain values.

A lift, a finished step and a run that went on are put into the store and the question
is asked again with what the store then holds, so that each has one definition, there.
Every other outcome is the answer.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from amoeba.operations.mandate_plan import (
    Missing,
    NoPlan,
    PlanReport,
    PlanRun,
    Step,
    Unread,
)
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import MandateStep
from amoeba.store.mandate_values import HoldReason, StepState


class WordsSay(StrEnum):
    """What the user's words since the last look say about the mandate (D8)."""

    #: Go on, or what to do about the step that is held.
    GO_ON = "go_on"
    #: Stop or wait, or another order, stop or extent; also when in doubt.
    HOLD = "hold"
    #: Other work, a question, a remark.
    NEITHER = "neither"
    #: They could not be read.
    FAILED = "failed"


class Reading(BaseModel):
    """What one reading of their words found."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    says: WordsSay
    #: The words it rests on, copied; ``None`` when it failed or found none.
    words: str | None = Field(default=None, max_length=SAID_TEXT_MAX_CHARS)


@dataclass(frozen=True)
class Look:
    """All that decides what happens next."""

    #: The one that this conversation carries, not ended; ``None`` when it has none.
    mandate: Mandate | None
    #: Every step claimed for it, oldest first.
    steps: tuple[MandateStep, ...]
    plan: PlanReport
    #: ``None`` when they wrote nothing since the last look.
    reading: Reading | None
    #: Whether ``stand_in_decides`` is on.
    decides: bool
    #: Whether they wrote after ``reading`` was made.
    wrote_after: bool
    #: Whether a case that the mandate waits for is open, its own hold's not counted.
    case_waits: bool
    #: How the session's last message begins; ``None`` when it wrote none.
    agent_said: str | None = None

    @property
    def last(self) -> MandateStep | None:
        """The step claimed last, whatever became of it."""
        return self.steps[-1] if self.steps else None

    @property
    def claimed(self) -> MandateStep | None:
        last = self.last
        return last if last is not None and last.state is StepState.CLAIMED else None


@dataclass(frozen=True)
class StepDone:
    """The plan shows the claimed step done. Close it, and ask again."""


@dataclass(frozen=True)
class RunWentOn:
    """The run of the last hold was seen in another state, so it may hold the mandate
    again. Forget it, and ask again."""


@dataclass(frozen=True)
class OthersWentOn:
    """Other runs that the user was asked about were seen in another state, so
    each may hold the mandate again. Keep only ``still``, and ask again."""

    still: tuple[str, ...]


@dataclass(frozen=True)
class Lifted:
    """The hold is over. Lift it, and ask again."""

    #: The user's words that lift it; ``None`` when what held it is over by itself.
    words: str | None = None
    #: Whether the other runs the question named are forgotten with it, because the user
    #: never answered it.
    forgets_others: bool = False


class Rest(StrEnum):
    """Why nothing happens."""

    #: No mandate, ``stand_in_decides`` is off, or they wrote after the look (row 1).
    NOT_NOW = "not_now"
    #: A case waits (row 2).
    CASE_WAITS = "case_waits"
    #: Nothing lifts the hold (row 4).
    STILL_HELD = "still_held"
    #: A run goes, or waits for an answer (row 6).
    RUN_GOES = "run_goes"


@dataclass(frozen=True)
class Held:
    """Hold it. What is set beside ``reason`` is what the question has to name."""

    reason: HoldReason
    #: The step it is about, or the one that would be next; ``None`` when that is not
    #: known.
    step: Step | None = None
    run: PlanRun | None = None
    #: The other runs that are paused or have lost their process.
    also: tuple[PlanRun, ...] = ()
    missing: tuple[Missing, ...] = ()
    unread: tuple[Unread, ...] = ()
    #: Slices that the plan does not have, or its entries without a number.
    names: tuple[str, ...] = ()
    #: Set when there is no plan at all.
    no_plan: NoPlan | None = None
    #: What they wrote, for ``he_wrote``.
    words: str | None = None
    #: How the session's last message begins, for ``not_started``.
    agent_said: str | None = None
    #: Whether the claimed step's run has ended, and the step with it.
    step_failed: bool = False


@dataclass(frozen=True)
class Finished:
    """No step is left: end it."""


@dataclass(frozen=True)
class GiveAgain:
    """The claimed step's run was never started: give its command once more."""

    step: MandateStep


@dataclass(frozen=True)
class Claim:
    """Claim this step."""

    step: Step
    #: The run of an earlier attempt to use again; ``None`` for a new one.
    run_id: str | None = None
    #: Whether that run is there and is resumed, not started.
    resumes: bool = False


#: What is put into the store before the question is asked again.
type Before = StepDone | RunWentOn | OthersWentOn | Lifted
type Answer = Rest | Held | Finished | GiveAgain | Claim


def counts_as_read(look: Look, answer: Answer) -> bool:
    """Whether the user's words need not be read again: they could be, and row 3 or a
    later one decided."""
    failed = look.reading is not None and look.reading.says is WordsSay.FAILED
    return not failed and answer not in (Rest.NOT_NOW, Rest.CASE_WAITS)
