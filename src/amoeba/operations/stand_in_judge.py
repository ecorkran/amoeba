"""Asking the model about one hand-off (slice 321, D7): the hook and the replay both
judge through ``judge_hand_off``, so what the replay measures is what the hook does.
"""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from amoeba.operations.claude_call import NO_TOOLS, call_claude
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.stand_in import (
    StandInError,
    VerdictError,
    build_prompt,
    standing_lines,
    standing_quote,
    standing_shown,
)
from amoeba.operations.stand_in_reply import ModelReply, cost_in, read_reply
from amoeba.operations.stand_in_said import choose_quote
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS

#: Asks a model: the prompt, the model's name and the seconds it may take.
type AskModel = Callable[[str, str, float], ModelReply]


def ask_model(
    prompt: str,
    model: str,
    seconds: float,
    *,
    cwd: Path | None = None,
    max_cost_usd: float | None = None,
) -> ModelReply:
    """One tool-less call to ``model``, for at most ``seconds``. With no ``cwd`` it
    runs in an empty directory that is removed after it.

    Raises:
        StandInError: The call failed, timed out, or gave no readable verdict.
    """
    if cwd is None:
        with tempfile.TemporaryDirectory() as empty:
            return ask_model(
                prompt, model, seconds, cwd=Path(empty), max_cost_usd=max_cost_usd
            )
    output = call_claude(
        prompt,
        model,
        seconds,
        cwd=cwd,
        tools=NO_TOOLS,
        max_cost_usd=max_cost_usd,
        isolated=False,
    )
    try:
        return read_reply(output)
    except VerdictError as error:
        raise StandInError(str(error), cost_in(output)) from error


def prompt_of(known: JudgeInput) -> str:
    """The prompt the judge is given for ``known``."""
    return build_prompt(
        requests=list(known.requests),
        answered=known.answered,
        message=known.message,
        rules=known.rules,
        memory=known.memory,
        standing=standing_lines(known.standing),
        cwd=known.cwd,
        said_numbers=known.said_numbers,
        dialogs=known.dialogs,
        decided=known.decided,
    )


def judge_hand_off(
    known: JudgeInput, model: str, seconds: float, ask: AskModel
) -> ModelReply:
    """The judgement on a hand-off as an agent and a case get it: its text cut to a
    case's bound, the user's words it rests on quoted, and only numbers that were
    shown.

    Raises:
        StandInError: The model call failed, or gave no readable verdict.
    """
    reply = ask(prompt_of(known), model, seconds)
    judgement = reply.judgement
    answer = standing_shown(known.standing).get(judgement.standing or 0)
    quote = choose_quote(judgement, known.said)
    # Quoted by the code, word for word, so the agent can check it (not the model's
    # paraphrase of it).
    quotes = ("" if answer is None else standing_quote(answer)) + quote.text
    return replace(
        reply,
        judgement=replace(
            judgement,
            text=judgement.text[:CASE_TEXT_MAX_CHARS],
            standing=None if answer is None else answer.number,
            said=quote.number,
            quotes=quotes,
        ),
    )
