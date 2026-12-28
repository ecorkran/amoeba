"""``mark_read``: move the PM's markers forward to the last records they saw
(slice 224, D7; slice 320, D6).

There is no "mark all": ``through`` must be a ``seq`` the caller was shown and
``cases_through`` a case's ``decision_no``, normally the ``read_through`` and the
``cases_read_through`` of a ``decisions`` call, so a record written afterwards has a
higher number and stays unread. A marker never moves backward.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    ValidationError,
    model_validator,
)

from amoeba.operations.reject_codes import RejectCode, validation_problems
from amoeba.store.decisions import MarkerMove, MarkerResult, advance_markers
from amoeba.store.store import Store


class MarkReadRequest(BaseModel):
    """What ``mark_read`` is asked: the last answer and the last case the caller saw,
    or one of them."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The ``read_through`` of a ``decisions`` or ``activity`` call.
    through: StrictInt | None = Field(default=None, ge=0)
    #: Its ``cases_read_through``.
    cases_through: StrictInt | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _at_least_one(self) -> Self:
        if self.through is None and self.cases_through is None:
            raise ValueError("give through, cases_through or both")
        return self


class MarkReadOutcome(StrEnum):
    #: Either marker moved.
    MOVED = "moved"
    UNCHANGED = "unchanged"
    #: Neither marker moved, whichever number was refused.
    REJECTED = "rejected"


class MarkReadResult(BaseModel):
    """The result of ``mark_read``. The two numbers of a marker are null when it was not
    asked for, and all four when the request was malformed and nothing was read."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    outcome: MarkReadOutcome
    rejection: RejectCode | None = None
    previous: int | None = None
    current: int | None = None
    cases_previous: int | None = None
    cases_current: int | None = None
    problems: tuple[str, ...] = ()


def mark_read(store: Store, document: object) -> MarkReadResult:
    """Advance the markers to the numbers of ``document``: both, or neither when one is
    above the last record.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = MarkReadRequest.model_validate(document)
    except ValidationError as error:
        return MarkReadResult(
            outcome=MarkReadOutcome.REJECTED,
            rejection=RejectCode.MALFORMED,
            problems=validation_problems(error),
        )
    result = advance_markers(
        store, through=request.through, cases_through=request.cases_through
    )
    answers, cases = result.answers, result.cases
    problems = (
        *(
            [
                f"through {request.through} is beyond the last recorded answer; "
                "give the read_through of a decisions call"
            ]
            if _went(answers, MarkerMove.BEYOND_LAST_RECORD)
            else []
        ),
        *(
            [
                f"cases_through {request.cases_through} is beyond the last decided "
                "case; give the cases_read_through of a decisions call"
            ]
            if _went(cases, MarkerMove.BEYOND_LAST_RECORD)
            else []
        ),
    )
    moved = _went(answers, MarkerMove.MOVED) or _went(cases, MarkerMove.MOVED)
    outcome = MarkReadOutcome.MOVED if moved else MarkReadOutcome.UNCHANGED
    return MarkReadResult(
        outcome=MarkReadOutcome.REJECTED if problems else outcome,
        rejection=RejectCode.BEYOND_LAST_RECORD if problems else None,
        previous=None if answers is None else answers.previous,
        current=None if answers is None else answers.current,
        cases_previous=None if cases is None else cases.previous,
        cases_current=None if cases is None else cases.current,
        problems=problems,
    )


def _went(result: MarkerResult | None, move: MarkerMove) -> bool:
    return result is not None and result.move is move
