"""Grading a delivered decision with the model that labels (slice 321, D7, The
grader)."""

from __future__ import annotations

from typing import Final

from amoeba.operations.claude_call import NO_TOOLS
from amoeba.operations.stand_in_reply import CallResult
from replay.files import SetFiles
from replay.records import Entry, GradeReply, LabelReply
from replay.settings import GRADE_COST_USD, GRADE_SECONDS
from replay.shown import instructions_of, known_sections, sections
from replay.strong_model import ask_strong_model

INSTRUCTIONS_FILE_NAME: Final = "grade_instructions.md"


def grade_prompt(entry: Entry, label: LabelReply, decision: str) -> str:
    """What the grader is told. The label's ``actions`` are not in it, so that the
    grader judges by itself what authorizes an order."""
    whose = (
        "It could be given without the user."
        if label.settled
        else "Only the user could give it."
    )
    material = sections(
        {
            **known_sections(entry),
            "The right answer": f"{label.decision}\n{whose}",
            "The decision to grade": decision,
        }
    )
    return f"{instructions_of(INSTRUCTIONS_FILE_NAME)}\n{material}\n"


def grade(
    files: SetFiles, entry: Entry, label: LabelReply, decision: str
) -> tuple[GradeReply, CallResult]:
    """What the grader says of ``decision``, its text with its quotes.

    Raises:
        CallFailed: The call failed, or its reply cannot be read.
    """
    with files.work_directory("call") as empty:
        return ask_strong_model(
            grade_prompt(entry, label, decision),
            GradeReply,
            cwd=empty,
            tools=NO_TOOLS,
            seconds=GRADE_SECONDS,
            max_cost_usd=GRADE_COST_USD,
        )
