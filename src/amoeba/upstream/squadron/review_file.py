"""The one reader of ``sq review show --json FILE`` (slice 322, D2): what kind of review
a saved file is, and its verdict.

An expected failure is a :class:`ReviewProblem`, never an exception. Its text quotes no
path and nothing that ``sq`` printed, because the judge is shown it.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, StrictStr, ValidationError

from amoeba.upstream.squadron.run_outcome import SQ_EXECUTABLE

REVIEW_SHOW_ARGUMENTS: Final = ("review", "show", "--json")


class ReviewProblem(Enum):
    """Why a review could not be read."""

    NO_PROGRAM = "`sq` could not be started"
    TOO_SLOW = "`sq` did not answer in time"
    FAILED = "`sq` could not read the review"
    NOT_UNDERSTOOD = "`sq` gave an answer that cannot be read"


class _Document(BaseModel):
    """What is read of the document; the rest, its findings among it, is not."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    review_type: StrictStr
    verdict: StrictStr | None


@dataclass(frozen=True)
class Review:
    #: ``code``, ``slice`` and so on, as Squadron names them.
    kind: str
    #: As Squadron words it; ``None`` when the review came to none.
    verdict: str | None


def read_review(file: Path, *, timeout_seconds: float) -> Review | ReviewProblem:
    """The review saved in ``file``, which must be an absolute path."""
    try:
        completed = subprocess.run(
            [SQ_EXECUTABLE, *REVIEW_SHOW_ARGUMENTS, str(file)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        # Expected: subprocess.run has killed and reaped `sq`.
        return ReviewProblem.TOO_SLOW
    except OSError:
        # Expected: `sq` is not on PATH or cannot be started.
        return ReviewProblem.NO_PROGRAM
    if completed.returncode != 0:
        return ReviewProblem.FAILED
    try:
        document = _Document.model_validate_json(completed.stdout)
    except ValidationError:
        # Expected: not JSON, not UTF-8, or without the fields read.
        return ReviewProblem.NOT_UNDERSTOOD
    return Review(document.review_type, document.verdict)
