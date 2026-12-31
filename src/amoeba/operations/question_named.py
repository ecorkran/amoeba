"""How a request of ``answer`` or ``dismiss`` names its question: a run, with or without
its pause, or a case (slice 324, D4)."""

from __future__ import annotations

from typing import Annotated

from pydantic import Field, StrictInt

from amoeba.store.activity_position import MAX_ROW_NUMBER

type CaseNumber = Annotated[StrictInt, Field(ge=1, le=MAX_ROW_NUMBER)]


def check_one_question(
    run_id: str | None, paused_at: str | None, case: int | None
) -> None:
    """Refuse a request that names no question, or two.

    Raises:
        ValueError: Not exactly one of a run and a case, or a pause with a case.
    """
    if (run_id is None) == (case is None):
        raise ValueError("give run_id or case: exactly one")
    if paused_at is not None and case is not None:
        raise ValueError("paused_at goes with run_id, not with case")
