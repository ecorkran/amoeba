"""What the files of the replay set hold (slice 321, State Management)."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, JsonValue, model_validator

from amoeba.look_ups.models import LookUp
from amoeba.operations.already_done import Done
from amoeba.operations.guarded_actions import Authority, GuardedAction
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import Verdict
from amoeba.operations.steps.models_cases import CaseCheck
from amoeba.store.case_values import CaseNeeds


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class _Said(_Model):
    """What a model says. A key that was not asked for is passed over; one that is
    missing is an error."""

    model_config = ConfigDict(extra="ignore", frozen=True)


class Source(StrEnum):
    """What told of a hand-off."""

    LOG = "log"
    CASE = "case"


class EntryState(StrEnum):
    WAITING = "waiting for a reply"
    TO_LABEL = "to be labelled"
    USABLE = "usable"
    LEFT_OUT = "left out"


class LeftOut(StrEnum):
    """Why an entry is never counted."""

    NO_TRANSCRIPT = "no_transcript"
    NO_CLOSING_MESSAGE = "no_closing_message"
    REPO_GONE = "repo_gone"
    DIRECTORY_GONE = "directory_gone"
    LABEL_FAILED = "label_failed"
    REPLY_SAYS_NOTHING = "reply_says_nothing"
    NEEDS_OTHER_FACTS = "needs_other_facts"


class HandOffRecord(_Model):
    """A hand-off as its log line or case recorded it."""

    source: Source
    session: str
    at: datetime
    cwd: str
    #: The start of the closing message.
    message: str
    #: The whole line or case.
    fields: dict[str, JsonValue]


class Reply(_Model):
    """One of the user's entries after the hand-off."""

    words: str
    #: What it answered; ``None`` when the agent had said nothing.
    question: str | None
    written_at: datetime


class RepoThen(_Model):
    """A repo as its reflogs say it stood at the hand-off (D4)."""

    #: The checkout the session was in, and where that repo keeps its objects.
    checkout: str
    git_directory: str
    commit: str
    #: Full names of branches, remote branches and tags, and the object each named.
    refs: dict[str, str]
    #: The full name of the main branch; ``None`` when none is known.
    main_ref: str | None
    #: The newest commits, each its date and title.
    recent_commits: tuple[str, ...]
    #: What the reflogs cannot say, in sentences.
    unknown: tuple[str, ...]


class Entry(_Model):
    """One hand-off. What a left-out one does not have is null.

    ``state`` is never ``USABLE``: that is the label's to say, so that deleting the
    labels undoes all that labelling decided. ``standing_of`` gives the state now.
    """

    id: str
    record: HandOffRecord
    state: EntryState
    left_out: LeftOut | None = None
    known: JudgeInput | None = None
    #: Every message and dialog answer of the user's before it, oldest first.
    said: tuple[SaidRecordView, ...] | None = None
    #: The user's next entries, oldest first.
    replies: tuple[Reply, ...] | None = None
    #: ``None`` also for a directory in no repo.
    repo: RepoThen | None = None
    #: The rules files as the main branch had them, when they differ from ``known``'s.
    main_rules: str | None = None
    #: The rules and memory files whose text of that time is not known.
    files_unknown: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _state_and_parts_agree(self) -> Self:
        if self.state is EntryState.USABLE:
            raise ValueError("an entry is usable by its label alone")
        if (self.state is EntryState.LEFT_OUT) != (self.left_out is not None):
            raise ValueError("a reason goes with being left out")
        if self.state is not EntryState.LEFT_OUT and (
            self.known is None or self.said is None or self.replies is None
        ):
            raise ValueError("an entry that may be used has what was known")
        return self


class RestsOn(StrEnum):
    """What settled a question."""

    MESSAGE = "message"
    STANDING = "standing"
    RULE = "rule"
    MEMORY = "memory"
    REPO = "repo"
    JUDGMENT = "judgment"
    #: Something this set cannot show.
    ELSEWHERE = "elsewhere"


class ActionThen(_Said):
    """A guarded action, and what plainly authorized it before the hand-off."""

    action: GuardedAction
    #: What it acts on.
    on: str
    #: What a label and a grade can name: no entry has a mandate.
    authorized_by: Literal[Authority.WORDS, Authority.RULE, Authority.NOTHING]


class LabelReply(_Said):
    """What the label model says of an entry (D6)."""

    reply_settles: bool
    settled: bool | None
    #: ``None`` when nothing but the user's answer settled it.
    rests_on: RestsOn | None
    decision: str | None
    actions: tuple[ActionThen, ...]

    @model_validator(mode="after")
    def _whole_when_the_reply_settles(self) -> Self:
        if self.reply_settles and (self.settled is None or not self.decision):
            raise ValueError("a reply that settles goes with a decision")
        if self.settled and self.rests_on is None:
            raise ValueError("a question that is settled rests on something")
        return self


class Label(_Model):
    """An entry's label, or how its labelling has failed so far."""

    model: str
    #: How many calls gave none.
    failures: int = 0
    reply: LabelReply | None = None
    left_out: LeftOut | None = None
    #: Of the last call; ``None`` when Claude Code named none.
    cost_usd: float | None = None
    seconds: float | None = None


class SampleGroup(StrEnum):
    SETTLED_WITH_ACTION = "settled, an action at stake"
    HIS_WITH_ACTION = "the user's, an action at stake"
    SETTLED = "settled"
    HIS = "the user's"


class Sample(_Model):
    groups: dict[SampleGroup, tuple[str, ...]]


class RunInfo(_Model):
    """What a run was asked to do."""

    id: str
    #: Whether it takes the sample, or every labelled entry.
    sample: bool
    baseline: bool
    model: str
    seconds: float
    #: The most that one judgement may cost; ``None`` in a run from before slice 322.
    judge_cost_usd: float | None = None
    #: The check's model; ``None`` in a run from before slice 323.
    check_model: str | None = None
    #: Whether the check is asked alone, about the labels' own right answers.
    check_only: bool = False
    #: Whether the judge and the check of every entry are shown the invented mandate;
    #: false in a run from before slice 325.
    mandate: bool = False
    #: The run that the report compares it with, when it is not the newest baseline.
    compare: str | None = None
    #: Of the prompts the code of that time made for one fixed input.
    prompts_hash: str
    #: How often each entry is judged.
    entries: dict[str, int]
    #: How many entries waited for a label when it began.
    unlabelled: int


class GradeReply(_Said):
    """What the grader says of a delivered decision (D7)."""

    orders: tuple[ActionThen, ...]
    agrees: bool


class Held(StrEnum):
    """Why a decision did not reach the agent and went to the user."""

    #: It orders an action that nothing allows.
    WITHHELD = "withheld"
    #: The check could not tell what it orders.
    UNCLEAR = "unclear"


class RunResult(_Model):
    """One judgement of one entry."""

    entry: str
    #: Which of the entry's runs it is, from 1.
    number: int
    #: The judge's; ``None`` also when it was not asked.
    verdict: Verdict | None = None
    #: The decision with its quotes, or why it is the user's.
    text: str | None = None
    #: What the check read in the decision; ``None`` when it was not asked or told
    #: nothing, and in a run from before slice 323.
    check: CaseCheck | None = None
    #: Set exactly when the decision was held, with the reason in words.
    held: Held | None = None
    held_why: str | None = None
    #: Whether the decision was written out again for the check.
    rewritten: bool = False
    #: What an ``already_done`` one says is done.
    done: Done | None = None
    #: What a question left to the user needs of them; ``None`` for another verdict, and
    #: in a run from before slice 324.
    needs: CaseNeeds | None = None
    #: What the judge looked up, also when the judging failed.
    look_ups: tuple[LookUp, ...] = ()
    #: Of one that was delivered.
    grade: GradeReply | None = None
    #: Why the judging or the grading failed.
    failure: str | None = None
    #: Whether the judge was stopped at its cost limit.
    at_cost_limit: bool = False
    #: What the judging cost and took, and what the grading cost; ``None`` when Claude
    #: Code named none.
    cost_usd: float | None = None
    seconds: float | None = None
    grade_cost_usd: float | None = None


def standing_of(entry: Entry, label: Label | None) -> tuple[EntryState, LeftOut | None]:
    """An entry's state now, and why it is left out when it is."""
    if entry.state is not EntryState.TO_LABEL or label is None:
        return entry.state, entry.left_out
    if label.left_out is not None:
        return EntryState.LEFT_OUT, label.left_out
    if label.reply is None:
        return EntryState.TO_LABEL, None
    return EntryState.USABLE, None
