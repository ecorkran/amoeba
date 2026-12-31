"""The models of ``case_open``, ``case_settle`` and ``case_decline`` (320, D2, D3, D10;
322, D8; 323, D4, D7; 324, D3).

No request holds a time or a machine: the hub stamps a case with its own clock and
takes the machine from the caller. A refused document's error quotes no input, since
nearly every field is what an agent or the user wrote.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Final, Literal, Self

from pydantic import (
    AfterValidator,
    ConfigDict,
    Field,
    StrictBool,
    StrictFloat,
    StrictInt,
    model_validator,
)

from amoeba.config.setting_types import JudgeRuntime
from amoeba.look_ups.models import LOOK_UPS_MAX, LookUp
from amoeba.operations.grants import ORDERS_MAX, SOURCE_PATH_MAX_CHARS, Order
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said_models import (
    SAID_TEXT_MAX_CHARS,
    SaidNumber,
    SaidRecordView,
    is_entry_id,
)
from amoeba.operations.stand_in import (
    MESSAGE_MAX_CHARS,
    PM_REQUESTS_SHOWN,
    REQUEST_MAX_CHARS,
)
from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.operations.steps.models_report import clean_line
from amoeba.operations.steps.models_said import PageWordsView
from amoeba.store.case_values import CaseNeeds, CaseReason
from amoeba.store.vocabulary import StandingReach
from amoeba.wire.protocol import is_session_directory

#: The longest text of the judge's, and of an agent that declined: as long as a record
#: of the user's words. The hook cuts to it.
CASE_TEXT_MAX_CHARS: Final = SAID_TEXT_MAX_CHARS
#: The most entries of the user's one opening names. The hook sends the newest.
SEEN_ENTRIES_MAX: Final = 50


def _entry_id(value: str) -> str:
    if not is_entry_id(value):
        raise ValueError("not an id of a session or a transcript entry")
    return value


def _directory(value: str) -> str:
    if not is_session_directory(value):
        raise ValueError("directory is empty, too long or holds control characters")
    return value


def _line(value: str) -> str:
    line = clean_line(value)
    if line is None:
        raise ValueError("the line is empty")
    return line


EntryId = Annotated[str, AfterValidator(_entry_id)]
CaseText = Annotated[str, Field(min_length=1, max_length=CASE_TEXT_MAX_CHARS)]
#: The number of a case, a standing answer or a record.
Number = SaidNumber
#: What the model's reply gave; whole numbers are numbers too.
Measured = Annotated[
    StrictFloat | StrictInt, Field(ge=0, allow_inf_nan=False), AfterValidator(float)
]


class _CaseRequest(StepModel):
    """The base of the three requests."""

    model_config = ConfigDict(hide_input_in_errors=True)


class ShownRequest(StepModel):
    """One of the user's messages as the judge is shown it."""

    #: Null when the transcript's entry has none.
    entry_uuid: EntryId | None
    text: str = Field(max_length=REQUEST_MAX_CHARS)
    cut: StrictBool


class CaseOpenRequest(_CaseRequest):
    #: Claude Code's id of the session, as ``said_record`` has it.
    conversation: EntryId
    #: Null exactly when ``cf`` failed, so the member is not known.
    here: HereCaller | HereNotAProject | None
    directory: Annotated[str, AfterValidator(_directory)]
    #: The line of the message that hands something over.
    asked: Annotated[str, AfterValidator(_line)]
    message: str = Field(max_length=MESSAGE_MAX_CHARS)
    message_cut: StrictBool
    #: Oldest first.
    requests: tuple[ShownRequest, ...] = Field(max_length=PM_REQUESTS_SHOWN)
    #: The user's entries the transcript held already: recorded late, none of them
    #: closes this case (D5).
    seen_entries: tuple[EntryId, ...] = Field(max_length=SEEN_ENTRIES_MAX)
    #: Why the hook will ask no model; null when it would.
    unjudged: (
        Literal[CaseReason.TURN_LIMIT, CaseReason.OTHER_HOOK, CaseReason.MEMBER_UNKNOWN]
        | None
    )

    @model_validator(mode="after")
    def _a_place_is_known_or_said_to_be_unknown(self) -> Self:
        if (self.here is None) != (self.unjudged is CaseReason.MEMBER_UNKNOWN):
            raise ValueError("here is null exactly with unjudged member_unknown")
        return self


class ReachingStanding(StepModel):
    """One of the user's active standing answers that reaches the member."""

    number: int
    reach: StandingReach
    given_at: datetime
    text: str


class CaseRepo(StepModel):
    """A repo the judge may look at (322 D3)."""

    #: The member's name.
    member: str
    #: Context Forge's id and the path of its first checkout on the calling machine;
    #: both null when it has none there.
    project_id: str | None
    path: str | None


class CaseTerms(StepModel):
    """Everything the hub holds that the judge needs."""

    #: What runs the judge.
    runtime: JudgeRuntime
    model: str
    #: The model that checks what a decision orders.
    check_model: str
    #: The most the judgement may cost at API prices.
    max_cost_usd: float
    #: The longest the model may take.
    seconds: int
    #: In the order they were given.
    standing: tuple[ReachingStanding, ...]
    #: The session's newest records, newest first.
    said: tuple[SaidRecordView, ...]
    #: What the user wrote on Amoeba's page to this conversation, newest first, and
    #: whether some of it is left out (324, D6).
    page_words: tuple[PageWordsView, ...]
    page_words_left_out: bool
    #: The asking member's first, then the others of its programs; empty for none.
    repos: tuple[CaseRepo, ...]


class CaseOpenReply(StepModel):
    case: int
    #: Null when there is nothing to judge: the case is the user's already.
    terms: CaseTerms | None


class CaseVerdict(StrEnum):
    """How a judgement ended."""

    SETTLED = "settled"
    FOR_PM = "for_pm"
    #: No verdict: the call failed, ran out of time or could not be read.
    FAILED = "failed"
    #: A decision, but the check could not tell what it orders.
    UNCLEAR = "unclear"
    #: A decision, but the check itself failed.
    UNCHECKED = "unchecked"


#: The verdicts that hold a decision the check did not get through.
_NOT_CHECKED: Final = frozenset({CaseVerdict.UNCLEAR, CaseVerdict.UNCHECKED})


class CaseCheck(StepModel):
    """What the check read in a decision (323, D2)."""

    #: The user told the session to stop and has not lifted it.
    stopped: StrictBool
    #: Not all of the user's words could be shown to the check.
    words_left_out: StrictBool
    #: The guarded actions the decision orders, each with what allows it.
    orders: tuple[Order, ...] = Field(max_length=ORDERS_MAX)


class CaseSettleRequest(_CaseRequest):
    case: Number
    conversation: EntryId
    verdict: CaseVerdict
    #: The decision, why it is the user's, or what failed of the judge.
    text: CaseText
    #: The number the judge named and was shown.
    standing: Number | None
    said: Number | None
    cost_usd: Measured | None
    seconds: Measured | None
    #: What the judge looked up, in the order it asked; kept with every verdict.
    look_ups: tuple[LookUp, ...] = Field(max_length=LOOK_UPS_MAX)
    #: The numbers of those the verdict rests on. One that names none adds nothing.
    rests_on: tuple[StrictInt, ...] = Field(max_length=LOOK_UPS_MAX)

    #: Set exactly with ``settled``: no decision is given that was not checked.
    check: CaseCheck | None
    #: The rules file the judge named: from the repo's root, or in full for one outside.
    rule: Annotated[str, Field(min_length=1, max_length=SOURCE_PATH_MAX_CHARS)] | None
    #: Why the decision is not checked: set exactly with ``unclear`` and ``unchecked``.
    detail: CaseText | None
    #: What the question needs of the user, the question in one sentence, and what
    #: Amoeba would do; null unless the verdict is ``for_pm`` (324, D3).
    needs: CaseNeeds | None
    question: Annotated[str, AfterValidator(_line)] | None
    recommendation: CaseText | None

    @model_validator(mode="after")
    def _only_what_is_left_to_him_needs_something(self) -> Self:
        said = (self.needs, self.question, self.recommendation)
        if self.verdict is not CaseVerdict.FOR_PM and any(
            each is not None for each in said
        ):
            raise ValueError(
                "needs, question and recommendation are null but with for_pm"
            )
        return self

    @model_validator(mode="after")
    def _the_check_fits_the_verdict(self) -> Self:
        if (self.check is not None) != (self.verdict is CaseVerdict.SETTLED):
            raise ValueError("check is set exactly with settled")
        if (self.detail is not None) != (self.verdict in _NOT_CHECKED):
            raise ValueError("detail is set exactly with unclear and unchecked")
        return self

    @model_validator(mode="after")
    def _each_look_up_has_a_number_of_its_own(self) -> Self:
        numbers = [look_up.number for look_up in self.look_ups]
        if numbers != sorted(set(numbers)):
            raise ValueError("the numbers of look_ups are not different and rising")
        return self


class CaseSettleOutcome(StrEnum):
    #: On record as decided: only now may the decision be given.
    SETTLED = "settled"
    FOR_PM = "for_pm"
    #: No open judgement of this machine and conversation has the number. Nothing
    #: changed.
    LATE = "late"


class CaseSettleReply(StepModel):
    outcome: CaseSettleOutcome


class CaseDeclineRequest(_CaseRequest):
    case: Number
    conversation: EntryId
    #: The agent's message, which hands something over again.
    message: CaseText


class CaseDeclineOutcome(StrEnum):
    DECLINED = "declined"
    #: No settled case of this machine and conversation has the number.
    NOT_SETTLED = "not_settled"


class CaseDeclineReply(StepModel):
    outcome: CaseDeclineOutcome


# The hook makes each call once and never repeats it, so no result is kept (D3).
CASE_OPEN: Final = Step(
    "case_open",
    CaseOpenRequest,
    CaseOpenReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
CASE_SETTLE: Final = Step(
    "case_settle",
    CaseSettleRequest,
    CaseSettleReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
CASE_DECLINE: Final = Step(
    "case_decline",
    CaseDeclineRequest,
    CaseDeclineReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
