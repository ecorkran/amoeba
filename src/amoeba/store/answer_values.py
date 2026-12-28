"""The stored vocabulary of an answer: who answered, why not, what evidence, which
passages (slice 320, D1).

The store's own types, beside ``vocabulary``. ``answering`` and everything above the
store import them from here; this module imports nothing of ours.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Final


class AnsweredBy(StrEnum):
    """Who answered a question."""

    ANSWERER = "answerer"
    PM = "pm"


class DeclineReason(StrEnum):
    """Why a question was not answered by the answerer."""

    NODE_ALREADY_BLOCKED = "node_already_blocked"
    QUESTION_MISSING = "question_missing"
    ANSWERER_NOT_CONFIGURED = "answerer_not_configured"
    NO_ANSWER_ON_FILE = "no_answer_on_file"
    ANSWER_LIMIT_REACHED = "answer_limit_reached"
    RESERVED_TERM = "reserved_term"
    # Slice 144, D8. ``NO_ANSWER_ON_FILE`` stays above: records written before
    # 144 hold it.
    SOURCES_TOO_LARGE = "sources_too_large"
    SOURCES_MISSING = "sources_missing"
    SOURCES_UNREADABLE = "sources_unreadable"
    ANSWERING_LAUNCH_FAILED = "answering_launch_failed"
    ANSWERING_RUN_FAILED = "answering_run_failed"
    ANSWERING_RUN_STALLED = "answering_run_stalled"
    ANSWERING_COST_CAP = "answering_cost_cap"
    ANSWERING_RUN_ORPHANED = "answering_run_orphaned"
    ANSWER_DISCARDED = "answer_discarded"
    ARTIFACT_MISSING = "artifact_missing"
    ARTIFACT_MALFORMED = "artifact_malformed"
    ANSWERER_DECLINED = "answerer_declined"
    UNCITED = "uncited"
    UNKNOWN_CITATION = "unknown_citation"
    CHECK_SAID_NO = "check_said_no"
    # Slice 242, D4: a held question whose request ended without a result, or whose
    # marker named no request this project sent.
    REQUEST_DECLINED = "request_declined"
    REQUEST_CANCELLED = "request_cancelled"
    REQUEST_EXPIRED = "request_expired"
    REQUEST_UNKNOWN = "request_unknown"
    # Slice 262, D10: a question that has had its automatic starts and still did not
    # settle.
    STARTS_EXHAUSTED = "starts_exhausted"


#: The reasons a question waits on the PM because of its request (242 D4, D9).
REQUEST_DECLINE_REASONS: Final = frozenset(
    {
        DeclineReason.REQUEST_DECLINED,
        DeclineReason.REQUEST_CANCELLED,
        DeclineReason.REQUEST_EXPIRED,
        DeclineReason.REQUEST_UNKNOWN,
    }
)


@dataclass(frozen=True)
class PassageRef:
    """Where one passage offered to the answerer came from; never its text."""

    id: str
    #: A path at the source commit, or a PM answer's record id.
    source: str
    #: Set only for a PM passage: the question record it was answered on.
    question_id: str | None
    date: datetime


@dataclass(frozen=True)
class AnsweringEvidence:
    """What the answer and check steps produced, as far as the run got (D9)."""

    proposed_answer: str | None = None
    cited: tuple[str, ...] | None = None
    verdict: str | None = None
    reason: str | None = None


@dataclass(frozen=True)
class GateRefusal:
    """Why the answer gate refused an answer."""

    reason: DeclineReason
    #: The term as configured; set only when ``reason`` is ``RESERVED_TERM``.
    reserved_term: str | None


class PassageKind(StrEnum):
    """The ``kind:`` words of 140's ``passages.md`` format."""

    RULE = "rule"
    PLAN = "plan"
    PM_ANSWER = "pm_answer"
    PROGRAM_CONCEPT = "program_concept"
    PROGRAM_MEMBERS = "program_members"
    #: The reply another project gave to a request this one sent (242 D5).
    REQUEST_RESULT = "request_result"
    #: A ruling the PM gave ahead of time, for every case it describes (230 D5).
    STANDING_ANSWER = "standing_answer"


#: A standing answer passage's ``source`` is this and the row's id. ``decisions``
#: names a cited passage's kind from it, because the passage record keeps no kind.
STANDING_SOURCE_PREFIX: Final = "standing:"
#: The whole of such a source: the prefix and a positive id, nothing else.
_STANDING_SOURCE: Final = re.compile(rf"{re.escape(STANDING_SOURCE_PREFIX)}[1-9]\d*")


def is_standing_source(source: str) -> bool:
    """Whether ``source`` is exactly a standing answer passage's ``standing:<id>``."""
    return _STANDING_SOURCE.fullmatch(source) is not None


def normalized_citations(cited: Sequence[str]) -> list[str]:
    """Cited ids as ``check_citations`` reads them: trimmed, upper-cased, blanks
    dropped. The one definition of what a stored citation means."""
    return [item.strip().upper() for item in cited if item.strip()]
