"""The check of a decision (slice 323, D1, D2): a second model lists the guarded actions
the decision orders and, for each, the words that allow it.

``ask_plain`` makes the call, with no tools, and ``check_prompt`` builds what the model
is shown. ``check_reply`` reads what it says.
"""

from __future__ import annotations

import tempfile
import threading
from collections.abc import Iterable, Mapping
from datetime import UTC
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import LookUp
from amoeba.operations.check_input import CheckInput, MainRules, TypedWords
from amoeba.operations.check_reply import record_name, rule_name, standing_name
from amoeba.operations.claude_call import NO_TOOLS, call_claude
from amoeba.operations.shown_mandate import Reader, mandate_part
from amoeba.operations.stand_in import (
    StandInError,
    StandingAnswer,
    VerdictError,
)
from amoeba.operations.stand_in_prompt import filled_instructions
from amoeba.operations.stand_in_reply import CallResult, cost_in, read_result
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS

#: The model's instructions, a file shipped beside this module.
CHECK_INSTRUCTIONS_FILE_NAME: Final = "check_instructions.md"
#: How those begin, and no other prompt: a stand-in for the model knows the call by it.
CHECK_OPENING: Final = "You check a decision before it reaches an agent."
#: Before each line of an agent's text.
_AGENTS: Final = "| "
_TIME_FORMAT: Final = "%Y-%m-%d %H:%M UTC"


# --- the call -----------------------------------------------------------------------


def ask_plain(
    prompt: str,
    model: str,
    seconds: float,
    *,
    max_cost_usd: float,
    cwd: Path | None = None,
    stopped: threading.Event | None = None,
) -> CallResult:
    """One call to ``model`` with no tools and no look-ups, for at most ``seconds`` and
    ``max_cost_usd``. With no ``cwd`` it runs in an empty directory that is removed
    after it. Setting ``stopped`` ends it, and it fails.

    Raises:
        StandInError: The call failed or reached a limit. It has the call's cost when
            Claude Code named one.
    """
    if cwd is None:
        with tempfile.TemporaryDirectory() as empty:
            return ask_plain(
                prompt,
                model,
                seconds,
                max_cost_usd=max_cost_usd,
                cwd=Path(empty),
                stopped=stopped,
            )
    output = call_claude(
        prompt,
        model,
        seconds,
        cwd=cwd,
        tools=NO_TOOLS,
        max_cost_usd=max_cost_usd,
        look_ups=None,
        stopped=stopped,
    )
    try:
        return read_result(output)
    except VerdictError as error:
        raise StandInError(str(error), cost_in(output)) from error


# --- what the model is shown --------------------------------------------------------


def check_prompt(
    shown: CheckInput,
    decision: str,
    standing: Mapping[int, StandingAnswer],
    look_ups: Iterable[LookUp],
) -> str:
    """The check's prompt. ``standing`` are the standing answers the judge had, by
    number, and ``look_ups`` what it looked up: of those only the line that code wrote
    is shown, since an answer may hold what others wrote."""
    facts = "\n".join(
        f"- {look_up.fact}" for look_up in look_ups if look_up.known and look_up.fact
    )
    answers = "\n\n".join(map(_standing_block, standing.values()))
    instructions = Path(__file__).with_name(CHECK_INSTRUCTIONS_FILE_NAME)
    return (
        f"{filled_instructions(instructions)}\n"
        f"{mandate_part(shown.mandate, Reader.CHECK)}"
        "=== Everything the user typed or chose in this session, oldest first ===\n"
        f"{words_text(shown.words, left_out=shown.words_left_out)}\n\n"
        "=== The user's standing answers, given ahead of time ===\n"
        f"{answers or '(none)'}\n\n"
        "=== The rules files on the repo's main branch ===\n"
        f"{_rules_text(shown.rules)}\n\n"
        "=== What Amoeba looked up ===\n"
        f"{facts or '(nothing)'}\n\n"
        "=== The decision to check ===\n"
        f"{decision[:CASE_TEXT_MAX_CHARS]}\n"
    )


def words_text(typed: Iterable[TypedWords], *, left_out: bool = False) -> str:
    """The user's words, each after the agent's text it answers, whose lines are marked
    as the agent's."""
    blocks: list[str] = []
    if left_out:
        blocks.append("(Not all of their words are here: some are left out.)")
    unnumbered = 0
    for words in typed:
        if words.number is None:
            unnumbered += 1
            name = f"message {unnumbered}"
        else:
            name = record_name(words.number)
        blocks.append(_words_block(name, words))
    return "\n\n".join(blocks) or "(nothing)"


def _words_block(name: str, words: TypedWords) -> str:
    when = f"{words.written_at.astimezone(UTC):{_TIME_FORMAT}}"
    asked = [
        f"{_AGENTS}{line}".rstrip() for line in (words.question or "").splitlines()
    ]
    before = ["The agent's text just before:", *asked] if asked else []
    return "\n".join([f"[{name}] {when}", *before, "The user:", words.text])


def _standing_block(answer: StandingAnswer) -> str:
    name = standing_name(answer.number)
    return f"[{name}] given {answer.given}, for {answer.reach}\n{answer.text}"


def _rules_text(rules: MainRules) -> str:
    if not rules.files:
        return f"(None: {rules.why_none}. So no rule can allow anything.)"
    return "\n\n".join(
        f"[{rule_name(file.path)}]\n"
        f"{file.shown.strip() or '(nothing that a file above does not say)'}"
        for file in rules.files
    )
