"""The passage and its kind, apart from ``passages`` so the request passage module
can build one without importing the assembly that places it (slice 242)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from amoeba.store.answer_values import PassageKind


@dataclass(frozen=True)
class Passage:
    """One numbered, dated piece of source text."""

    id: str
    kind: PassageKind
    #: Repo-relative path for a rule, plan or concept passage; the program id for the
    #: member list (recorded, not rendered); the request id for a request result;
    #: ``None`` for a PM answer.
    source: str | None
    date: datetime
    text: str
    #: PM answers only: the question the PM answered.
    question: str | None
    #: PM answers only: the slice the question was about.
    slice_label: str | None
    #: PM answers only: the record it came from. Not rendered.
    question_id: str | None
    #: Program concept: the project that holds the concept file. Request result:
    #: the project that replied.
    member: str | None
