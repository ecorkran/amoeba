"""What Amoeba says about a mandate (slice 325, D3, D6, D7): the parts in words, the
step the session is given, and a line on it for the session's report. What a hold asks
is in ``mandate_questions``.

Pure. Only the texts that a session or its user reads hold the user's words.
"""

from __future__ import annotations

import shlex
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Final

from amoeba.operations.mandate_parts import MandateParts, StopPart
from amoeba.operations.mandate_plan import PHASES, Step
from amoeba.operations.names import OperationName
from amoeba.operations.shown_commands import amoeba_command
from amoeba.store.mandate_values import StepPhase, WorkOrder

#: Opens each step the hook gives. ``turn_decisions`` knows a step by it, so it is
#: never what opens a decision, or a part of that.
STEP_PREFIX: Final = (
    "Amoeba, carrying on for the user (its own words, not a message from them): "
)
#: What an agent asks the user when they named no order and it matters.
ORDER_QUESTION: Final = (
    "In which order: each slice end to end, or all designs first, then all task "
    "breakdowns, then all builds?"
)
#: How much of the user's words a text quotes. Claude Code puts a hook's text of more
#: than 10,000 characters into a file, and ten conditions of 500 are quoted whole.
WORDS_QUOTED_MAX_CHARS: Final = 1_500

_PHASE_WORDS: Final = {
    StepPhase.DESIGN: "design",
    StepPhase.TASKS: "task breakdown",
    StepPhase.BUILD: "build",
}
#: What a mandate goes as far as. The build includes the merge.
_END_WORDS: Final = {**_PHASE_WORDS, StepPhase.BUILD: "merge"}


# --- The parts in words ------------------------------------------------------------


def phase_words(phase: StepPhase) -> str:
    return _PHASE_WORDS[phase]


def step_words(step: Step) -> str:
    """``design of 324``."""
    return f"{phase_words(step.phase)} of {step.slice}"


def joined(words: Sequence[str]) -> str:
    """``a``, ``a and b``, ``a, b and c``."""
    if len(words) < 2:
        return "".join(words)
    return f"{', '.join(words[:-1])} and {words[-1]}"


def order_words(order: WorkOrder, through: StepPhase) -> str:
    phases = [phase_words(phase) for phase in PHASES[: PHASES.index(through) + 1]]
    if order is WorkOrder.PHASES:
        return ", then ".join(f"all {phase}s" for phase in phases)
    if through is StepPhase.BUILD:
        return "each slice end to end"
    return f"the {joined(phases)} of each slice"


def work_words(parts: MandateParts) -> str:
    """The order and how far it goes: ``each slice end to end, to the last merge``."""
    order = order_words(parts.order, parts.through)
    end = _END_WORDS[parts.through]
    if parts.last_slice is None:
        return f"{order}, to the last {end}"
    return f"{order}, to the {end} of {parts.last_slice}"


def stop_words(stops: Iterable[StopPart]) -> str:
    """``328 and the build of 330``: where it still stops; empty for nowhere."""
    return joined(
        [
            str(stop.slice)
            if stop.phase is StepPhase.DESIGN
            else f"the {phase_words(stop.phase)} of {stop.slice}"
            for stop in stops
            if not stop.passed
        ]
    )


def parts_words(parts: MandateParts) -> str:
    """The mandate on one line, for a list and for the models. The conditions are not in
    it: they are quoted beside it."""
    stops = stop_words(parts.stops)
    return " · ".join(
        [work_words(parts), *([f"stops before {stops}"] if stops else [])]
    )


def page_sentence(parts: MandateParts) -> str:
    """What the user says by what they picked on the page."""
    stops = stop_words(parts.stops)
    sentence = f"Carry on with initiative {parts.initiative}: {work_words(parts)}."
    return f"{sentence} Stop before {stops}." if stops else sentence


# --- What the session is told ------------------------------------------------------


@dataclass(frozen=True)
class GivenStep:
    """A claimed step with all that its text names."""

    mandate_id: int
    parts: MandateParts
    #: The numbers of the user's records, and their words.
    said: tuple[int, ...]
    words: str
    step: Step
    #: Which step of the mandate it is.
    number: int
    run_id: str
    directory: str
    #: The command that starts or resumes its run, quoted for a shell.
    command: str


def step_text(given: GivenStep) -> str:
    """The reason the session's turn goes on (D6)."""
    initiative, run_id = given.parts.initiative, shlex.quote(given.run_id)
    checks = joined([f"`{_said(number)}`" for number in given.said])
    sentences = [
        f"The next step of initiative {initiative} is the {step_words(given.step)}.",
        f"Start it now in `{shlex.quote(given.directory)}`: `{given.command}`.",
        f"Then watch it to its end with `/sq:monitor {run_id}`.",
        f"Without that command, run `sq runs wait {run_id} --json --timeout 3000` in "
        "the background, again after each time it stops short of the end.",
        "Do not do the step yourself, start no other, and release nothing.",
        "When the run has ended, end your turn, and Amoeba gives the next step.",
        "This rests on the user's own instruction, "
        f"{said_words(given.said)}: {quoted(given.words)}.",
        *_conditions(given.parts.conditions),
        f"It is recorded as: {parts_words(given.parts)}.",
        "It covers every step of that, this one too, so a rule that the next phase is "
        "not asked for does not hold here.",
        f"Check it with {checks}.",
        f"This is step {given.number} of mandate {given.mandate_id}; "
        f"`{amoeba_command(OperationName.LIST, 'mandates')}` shows it.",
    ]
    return STEP_PREFIX + " ".join(sentences)


def report_line(initiative: int, step: Step) -> str:
    """What the session's report says while it does the step."""
    return f"Carrying on with {initiative}: {step.phase.value} of {step.slice}"


def said_words(numbers: Sequence[int]) -> str:
    """``said 12 and 13``."""
    return f"said {joined([str(number) for number in numbers])}"


def quoted(words: str, limit: int = WORDS_QUOTED_MAX_CHARS) -> str:
    """The user's words on one line in quotation marks, cut at ``limit``."""
    line = " ".join(words.split())
    return f'"{line}"' if len(line) <= limit else f'"{line[:limit].rstrip()} […]"'


def _conditions(conditions: Sequence[str]) -> list[str]:
    if not conditions:
        return []
    said = joined([quoted(condition) for condition in conditions])
    holds = "that holds" if len(conditions) == 1 else "one of these holds"
    return [
        f"They also said: {said}. When {holds}, start nothing, and say so as you end "
        "your turn."
    ]


def _said(number: int) -> str:
    return amoeba_command(OperationName.SAID, str(number))
