"""Writing out a decision that the check could not read by itself (slice 323, D3). Pure:
``stand_in_decide`` makes the call."""

from __future__ import annotations

from pathlib import Path
from typing import Final

from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.stand_in import VerdictError, reply_object
from amoeba.operations.stand_in_prompt import (
    filled_instructions,
    message_text,
    requests_text,
)
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS

#: The model's instructions, a file shipped beside this module.
REWRITE_INSTRUCTIONS_FILE_NAME: Final = "rewrite_instructions.md"
#: How those begin, and no other prompt: a stand-in for the model knows the call by it.
REWRITE_OPENING: Final = "You write out a decision so that it can be read alone."


def rewrite_prompt(known: JudgeInput, decision: str, why: str) -> str:
    """The prompt for a ``decision`` on ``known`` of which the check said ``why`` it
    could not tell what it orders."""
    instructions = Path(__file__).with_name(REWRITE_INSTRUCTIONS_FILE_NAME)
    return (
        f"{filled_instructions(instructions)}\n"
        "=== The user's last messages, oldest first ===\n"
        f"{requests_text(known.requests, known.said_numbers)}\n\n"
        "=== The agent's closing message ===\n"
        f"{message_text(known.message)}\n\n"
        "=== The decision ===\n"
        f"{decision}\n\n"
        "=== What cannot be told from it ===\n"
        f"{why}\n"
    )


def read_rewrite(reply: str) -> str:
    """The decision written out, cut to a case's bound. Nothing else is read.

    Raises:
        VerdictError: There is none. The error holds nothing of the reply.
    """
    text = reply_object(reply).get("text")
    if not isinstance(text, str) or not text.strip():
        raise VerdictError("the reply has no text")
    return text.strip()[:CASE_TEXT_MAX_CHARS]
