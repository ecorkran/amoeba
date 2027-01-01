"""Asking the model about one hand-off (slice 321, D7): the hook and the replay both
judge through ``judge_hand_off``, so what the replay measures is what the hook does.
"""

from __future__ import annotations

import tempfile
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import (
    LookUp,
    LookUpName,
    LookUpSources,
    standing_fact,
    tool_name,
)
from amoeba.operations.already_done import NOT_SHOWN, is_shown
from amoeba.operations.claude_call import NO_TOOLS, call_claude
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.stand_in import (
    Judgement,
    StandInError,
    StandingAnswer,
    Verdict,
    VerdictError,
)
from amoeba.operations.stand_in_files import rules_paths_in
from amoeba.operations.stand_in_prompt import (
    RULES_MAX_CHARS,
    build_prompt,
    standing_left_out,
    standing_lines,
    standing_shown,
)
from amoeba.operations.stand_in_quotes import look_up_quote, standing_quote
from amoeba.operations.stand_in_reply import (
    ModelReply,
    cost_in,
    look_ups_in,
    read_reply,
    tools_in,
)
from amoeba.operations.stand_in_said import choose_quote
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS
from amoeba.operations.steps.models_report import clean_line
from amoeba.store.case_values import CaseNeeds

#: Asks a model: the prompt, the model's name and the seconds it may take.
type AskModel = Callable[[str, str, float], ModelReply]

#: The part of a judgement's time in which a look-up may start; the rest is for the
#: reply.
_LOOKING_PART: Final = 0.75
#: The names of the judge's tools: the look-ups, and nothing else.
_JUDGES_TOOLS: Final = frozenset(tool_name(name) for name in LookUpName)


def ask_model(
    prompt: str,
    model: str,
    seconds: float,
    *,
    sources: LookUpSources,
    max_cost_usd: float,
    cwd: Path | None = None,
) -> ModelReply:
    """One call to ``model``, for at most ``seconds`` and ``max_cost_usd``, whose only
    tools are look-ups into ``sources``. With no ``cwd`` it runs in an empty directory
    that is removed after it.

    Raises:
        StandInError: The call failed, reached a limit, had other tools than the
            look-ups, or gave no readable verdict. It has what was looked up.
    """
    if cwd is None:
        with tempfile.TemporaryDirectory() as empty:
            return ask_model(
                prompt,
                model,
                seconds,
                sources=sources,
                max_cost_usd=max_cost_usd,
                cwd=Path(empty),
            )
    until = time.time() + seconds * _LOOKING_PART
    output = call_claude(
        prompt,
        model,
        seconds,
        cwd=cwd,
        tools=NO_TOOLS,
        max_cost_usd=max_cost_usd,
        look_ups=sources.model_copy(update={"until": until}),
    )
    wrong = _wrong_tools(tools_in(output) or frozenset())
    if wrong is not None:
        raise StandInError(wrong, cost_in(output), look_ups_in(output))
    try:
        return read_reply(output)
    except VerdictError as error:
        raise StandInError(str(error), cost_in(output), look_ups_in(output)) from error


def _wrong_tools(had: frozenset[str]) -> str | None:
    """Why a judge with these tools does not count; ``None`` when it does."""
    if had - _JUDGES_TOOLS:
        return "the judge had a tool that is no look-up"
    if had != _JUDGES_TOOLS:
        return "the look-ups did not start"
    return None


def prompt_of(known: JudgeInput) -> str:
    """The prompt the judge is given for ``known``."""
    return build_prompt(
        requests=list(known.requests),
        answered=known.answered,
        message=known.message,
        rules=known.rules,
        memory=known.memory,
        standing=standing_lines(known.standing),
        standing_left_out=len(standing_left_out(known.standing)),
        cwd=known.cwd,
        said_numbers=known.said_numbers,
        dialogs=known.dialogs,
        decided=known.decided,
        repos=known.repos,
        mandate=known.mandate,
    )


def standing_given(
    answers: Sequence[StandingAnswer], look_ups: Iterable[LookUp]
) -> dict[int, StandingAnswer]:
    """The standing answers, by number, that the judge had: those its prompt shows, and
    those that one of its ``look_ups`` gave it in full."""
    looked_up = tuple(look_ups)
    return standing_shown(tuple(answers)) | {
        answer.number: answer
        for answer in answers
        if any(_gives_in_full(look_up, answer.number) for look_up in looked_up)
    }


def judge_hand_off(
    known: JudgeInput, model: str, seconds: float, ask: AskModel
) -> ModelReply:
    """The judgement on a hand-off as an agent and a case get it: its texts cut to a
    case's bounds, the user's words and the look-ups it rests on quoted, and only
    numbers and a rules file that were shown. One that says something is done, which no
    look-up it cites can show, is the user's.

    Raises:
        StandInError: The model call failed, or gave no readable verdict.
    """
    reply = ask(prompt_of(known), model, seconds)
    judgement = reply.judgement
    given = standing_given(known.standing, reply.look_ups)
    answer = given.get(judgement.standing or 0)
    quote = choose_quote(judgement, known.said)
    cited = [
        look_up
        for look_up in reply.look_ups
        if look_up.known and look_up.number in judgement.look_ups
    ]
    judgement = _as_shown(judgement, cited)
    rules_shown = rules_paths_in(known.rules[:RULES_MAX_CHARS])
    # Quoted by the code, word for word, so the agent can check it (not the model's
    # paraphrase of it).
    quotes = "" if answer is None else standing_quote(answer)
    quotes += quote.text + "".join(map(look_up_quote, cited))
    return replace(
        reply,
        judgement=replace(
            judgement,
            text=judgement.text[:CASE_TEXT_MAX_CHARS],
            standing=None if answer is None else answer.number,
            said=quote.number,
            look_ups=tuple(look_up.number for look_up in cited),
            rule=judgement.rule if judgement.rule in rules_shown else None,
            quotes=quotes,
            question=None
            if judgement.question is None
            else clean_line(judgement.question),
            recommendation=None
            if judgement.recommendation is None
            else judgement.recommendation[:CASE_TEXT_MAX_CHARS],
        ),
    )


def _as_shown(judgement: Judgement, cited: list[LookUp]) -> Judgement:
    """The judgement, or the user's when it says that something is done and none of the
    ``cited`` look-ups can show it."""
    if judgement.verdict is not Verdict.ALREADY_DONE or is_shown(judgement.done, cited):
        return judgement
    return replace(
        judgement,
        verdict=Verdict.FOR_PM,
        text=NOT_SHOWN + judgement.text,
        done=None,
        needs=CaseNeeds.DECISION,
    )


def _gives_in_full(look_up: LookUp, standing: int) -> bool:
    """Whether the look-up showed the judge this standing answer whole."""
    return (
        look_up.name is LookUpName.AMOEBA_RECORD
        and look_up.fact == standing_fact(standing)
        and look_up.known
        and not look_up.cut
    )
