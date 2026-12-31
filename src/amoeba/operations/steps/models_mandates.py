"""The models of ``mandate_terms``, ``mandate_give``, ``mandate_look`` and
``mandate_next`` (slice 325, API Contracts).

No request holds a time or a machine, as in ``models_cases``. An error quotes no input:
nearly every field is what an agent or the user wrote.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Final, Self

from pydantic import ConfigDict, Field, StrictBool, StrictInt, model_validator

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.mandate_models import (
    CarryOnRejection,
    MandateView,
    SaidNumbers,
)
from amoeba.operations.mandate_outcomes import Reading, Rest
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_plan import PlanReport
from amoeba.operations.said_models import EntryId, SaidNumber, SaidRecordView
from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.mandate_values import StepPhase
from amoeba.store.vocabulary import Door

#: How much of the session's last message a hold can quote. The hook cuts to it.
AGENT_SAID_MAX_CHARS: Final = 500


class _MandateRequest(StepModel):
    """The base of the four requests."""

    model_config = ConfigDict(hide_input_in_errors=True)


class ReadingLimits(StepModel):
    """The model that reads the user's words, and what one reading may take."""

    model: str
    seconds: int
    max_cost_usd: float


class MandateRefused(StepModel):
    """Why the hub gives no mandate."""

    rejection: CarryOnRejection
    problem: str


# --- Giving (D2) -------------------------------------------------------------------


class MandateTermsRequest(_MandateRequest):
    here: HereCaller | HereNotAProject
    parts: MandateParts
    said: SaidNumbers


class MandateTerms(StepModel):
    """What the reading of the user's words needs."""

    #: The records, oldest first.
    records: tuple[SaidRecordView, ...]
    #: The conversation they are of, which will carry the mandate.
    conversation: str
    limits: ReadingLimits


class MandateTermsReply(StepModel):
    """Exactly one of the three is set."""

    refused: MandateRefused | None = None
    #: These records gave this mandate already, with the same parts.
    given: MandateView | None = None
    terms: MandateTerms | None = None


class MandateGiveRequest(MandateTermsRequest):
    #: How many steps the plan has left within the extent.
    steps_left: Annotated[StrictInt, Field(ge=1)]
    via: Door


class MandateGiveReply(StepModel):
    """Either is set."""

    refused: MandateRefused | None = None
    mandate: MandateView | None = None
    #: Whether it was given before.
    unchanged: StrictBool = False


# --- Carrying on (D5) --------------------------------------------------------------


class WordsSeen(StepModel):
    """The last of the user's words that a look has read."""

    #: The transcript's entry.
    entry: EntryId | None
    #: Every record from the page up to this number.
    page_said: SaidNumber | None


class MandateLookRequest(_MandateRequest):
    conversation: EntryId


class CarriedMandate(StepModel):
    """The mandate of a conversation, with what the next look at it needs."""

    mandate: MandateView
    read: WordsSeen
    #: What the user wrote on the page to the conversation since, newest first, and
    #: whether some of it is left out.
    page_words: tuple[PageWordsView, ...]
    page_words_left_out: bool
    limits: ReadingLimits


class MandateLookReply(StepModel):
    #: Null when the conversation carries none, and with decisions stopped.
    carried: CarriedMandate | None


class MandateNextRequest(_MandateRequest):
    conversation: EntryId
    #: The mandate that the look gave. Another one that the conversation carries by now
    #: has a plan of its own.
    mandate: SaidNumber
    plan: PlanReport
    #: Null when the user wrote nothing since the last look.
    reading: Reading | None
    #: The newest words that ``reading`` knows of.
    read: WordsSeen
    #: Whether the transcript shows that they typed after that.
    wrote_after: StrictBool
    #: How the session's last message begins.
    agent_said: Annotated[
        str | None, Field(min_length=1, max_length=AGENT_SAID_MAX_CHARS)
    ]


class NextOutcome(StrEnum):
    #: Nothing to do now; ``rest`` says why.
    NOTHING = "nothing"
    #: The session is to do ``step``.
    STEP = "step"
    #: It is held, and the user is asked.
    HELD = "held"
    #: No step was left, and it has ended.
    FINISHED = "finished"


class StepToDo(StepModel):
    slice: int
    phase: StepPhase
    #: Which step of the mandate it is.
    number: int
    run_id: str
    #: Whether the run is there and is resumed, not started.
    resumes: bool


class MandateNextReply(StepModel):
    outcome: NextOutcome
    rest: Rest | None = None
    #: As it is now; null when the conversation carries it no more.
    mandate: MandateView | None = None
    step: StepToDo | None = None

    @model_validator(mode="after")
    def _each_outcome_has_its_own(self) -> Self:
        if (self.rest is not None) != (self.outcome is NextOutcome.NOTHING):
            raise ValueError("rest is set exactly with nothing")
        if (self.step is not None) != (self.outcome is NextOutcome.STEP):
            raise ValueError("step is set exactly with step")
        return self


MANDATE_TERMS: Final = Step(
    "mandate_terms",
    MandateTermsRequest,
    MandateTermsReply,
    writes=False,
    keeps_result=False,
    needs_config=True,
)
MANDATE_GIVE: Final = Step(
    "mandate_give",
    MandateGiveRequest,
    MandateGiveReply,
    writes=True,
    keeps_result=True,
    needs_config=True,
)
MANDATE_LOOK: Final = Step(
    "mandate_look",
    MandateLookRequest,
    MandateLookReply,
    writes=False,
    keeps_result=False,
    needs_config=True,
)
# The hook makes this call once and never repeats it. When its reply is lost, the next
# end of a turn finds the step claimed and gives it again.
MANDATE_NEXT: Final = Step(
    "mandate_next",
    MandateNextRequest,
    MandateNextReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
