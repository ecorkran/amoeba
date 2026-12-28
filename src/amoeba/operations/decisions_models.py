"""The values ``decisions`` returns (slice 224, D5): one record per recorded answer,
and the cases Amoeba decided (320 D6).

Pydantic models, so the CLI prints them with ``model_dump_json``. ``decisions``
re-exports the public ones, so the design's import path holds.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from amoeba.operations.case_models import DecidedCase
from amoeba.operations.member_name import MemberName
from amoeba.operations.reject_codes import RejectCode
from amoeba.store.answer_values import AnsweredBy, DeclineReason
from amoeba.store.vocabulary import Door, ResumeOutcome


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class CitedPassage(_Model):
    """A passage an automatic answer cited, as recorded when it was offered."""

    id: str
    #: ``pm_answer`` for a PM answer used as precedent, ``standing_answer`` for a
    #: standing answer (its ``source`` is ``standing:<id>``, 230). The store records no
    #: kind for other passages, so it is null for them rather than guessed.
    kind: str | None
    source: str
    date: datetime


class AnswererBasis(_Model):
    """What an automatic answer rested on: the passages it cited and the check."""

    cited: tuple[CitedPassage, ...]
    check_verdict: str | None
    check_reason: str | None


class PmBasis(_Model):
    """Why the question reached the PM, when it waited first."""

    waiting_reason: DeclineReason
    waiting_detail: str | None


class ResumeRecord(_Model):
    """What came of handing the answer back to the run."""

    outcome: ResumeOutcome | None
    detail: str | None
    at: datetime | None


class DecisionsRecord(_Model):
    """One recorded answer, with who gave it and from what."""

    seq: int
    recorded_at: datetime
    #: Every program the member's rows name, sorted (267 D7).
    programs: tuple[str, ...]
    member: MemberName
    run_id: str
    paused_at: str
    slice_label: str | None
    question: str
    answered_by: AnsweredBy
    #: The door that carried a PM answer (226 D11); null for an answer from before
    #: migration 004 and for the answerer's automatic answers.
    via: Door | None
    answer: str
    #: The newest earlier answer to the same question; a PM answer after an automatic
    #: one is an override.
    prior_answer_seq: int | None
    #: Null for a PM answer given before the question ever waited.
    based_on: AnswererBasis | PmBasis | None
    resume: ResumeRecord
    #: Set when the PM answer was retracted (228 D6): it stays delivered and listed
    #: but is no longer precedent.
    retracted_at: datetime | None
    retract_reason: str | None
    #: The request a held question waited on (242 D9); null for any other question.
    request_id: str | None = None


class DecisionsOutcome(StrEnum):
    LISTED = "listed"
    REJECTED = "rejected"


class DecisionsResult(_Model):
    """The result of ``decisions``. Fields that do not apply are null or empty."""

    outcome: DecisionsOutcome
    rejection: RejectCode | None = None
    #: The quoted-data notice when any record came from a request, whose result,
    #: reason and cited passage are another repo's text (240 D11, 242 D9). With a case,
    #: that and what the user's words in it are (320 D6). Else null.
    notice: str | None = None
    records: tuple[DecisionsRecord, ...] = ()
    #: The last listed ``seq``, only when the listing started at the marker, was not
    #: narrowed and is not empty: what ``mark_read`` may safely be given.
    read_through: int | None = None
    #: The marker when read; null when the request was rejected.
    marker: int | None = None
    #: Every case Amoeba settled, those the agent then declined too, by ``decision_no``.
    cases: tuple[DecidedCase, ...] = ()
    #: The last listed ``decision_no``, by the rule of ``read_through``: what
    #: ``mark_read`` may be given as ``cases_through``.
    cases_read_through: int | None = None
    #: The cases' marker when read; null when the request was rejected.
    cases_marker: int | None = None
    problems: tuple[str, ...] = ()
