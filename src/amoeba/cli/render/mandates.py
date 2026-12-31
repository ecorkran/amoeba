"""The text of ``carry-on``, ``carry-stop`` and ``list mandates`` (slice 325, UI
Specifications). Pure: no I/O.

The user's words and the question of a hold can hold control characters, which are
written out. A rejection is whole: it says what to ask the user, or quotes them.
"""

from __future__ import annotations

from datetime import datetime
from typing import Final

from amoeba.cli.render.printable import printable_model
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    SEPARATOR,
    command_line,
    how_long,
    indented,
    prose_line,
    wrapped,
)
from amoeba.operations.mandate_models import (
    CarryOnResult,
    CarryStopResult,
    MandateStepView,
    MandatesView,
    MandateView,
)
from amoeba.operations.mandate_plan import Step
from amoeba.operations.mandate_texts import parts_words, said_words, step_words
from amoeba.operations.shown_commands import carry_stop_command
from amoeba.store.mandate_values import MandateEnd, StepState
from amoeba.store.vocabulary import Door

CARRYING_ON: Final = "Carrying on"
NOTHING_CARRIED: Final = "No session is carrying on with an initiative."
DECISIONS_OFF: Final = (
    "No step is given now: `stand_in_decides` is off in Amoeba's config."
)
NOT_RUNNING: Final = "its session is not running"
NO_STEP: Final = "no step yet"
GIVEN_WORDS: Final = {
    Door.CLI: "recorded from a terminal",
    Door.MCP: "recorded by an agent",
    Door.PAGE: "given on Amoeba's page",
}
STEP_WORDS: Final = {
    StepState.CLAIMED: "given",
    StepState.DONE: "done",
    StepState.FAILED: "given up",
    StepState.LEFT: "left to its run",
}
END_WORDS: Final = {
    MandateEnd.FINISHED: "nothing was left to do",
    MandateEnd.WITHDRAWN: "stopped",
    MandateEnd.REPLACED: "another took its place",
    MandateEnd.AGED: "nothing went on with it",
    MandateEnd.MEMBER_REMOVED: "its member was removed",
}
STOPPED_FROM: Final = {
    Door.CLI: "from a terminal",
    Door.MCP: "by an agent",
    Door.PAGE: "on Amoeba's page",
}


def render_carry_on(result: CarryOnResult) -> str:
    result = printable_model(result)
    if result.mandate is None:
        return _rejected(result.rejection, result.problems)
    lines = [f"{result.outcome.value}: {_heading(result.mandate)}"]
    lines += [indented(line) for line in _about(result.mandate)]
    if result.next is not None:
        lines.append(result.next)
    return _text(lines)


def render_carry_stop(result: CarryStopResult) -> str:
    result = printable_model(result)
    if result.mandate is None:
        return _rejected(result.rejection, result.problems)
    lines = [f"{result.outcome.value}: {_heading(result.mandate)}"]
    if result.run is not None:
        lines.append(indented(f"its run goes on by itself: {result.run}"))
    return _text(lines)


def render_mandates(
    view: MandatesView, *, now: datetime, paint: Painter = PLAIN
) -> str:
    """``list mandates``."""
    lines = [] if view.notice is None else [view.notice, ""]
    if view.mandates:
        lines.append(paint(CARRYING_ON, Tone.HEADING))
    else:
        lines.append(NOTHING_CARRIED)
    if not view.decides:
        lines.append(DECISIONS_OFF)
    for each in view.mandates:
        lines += _mandate_lines(printable_model(each), now)
    return _text(lines)


def _mandate_lines(mandate: MandateView, now: datetime) -> list[str]:
    lines = [indented(_heading(mandate)), indented(_state(mandate, now), 2)]
    if mandate.hold is not None:
        asked = f"case {mandate.hold.case}: "
        lines.append(prose_line(indented(asked, 2), mandate.hold.question))
    if mandate.session_lives is False:
        lines.append(indented(NOT_RUNNING, 2))
    lines += [indented(line, 2) for line in _about(mandate)]
    if mandate.end_reason is None:
        lines.append(command_line(carry_stop_command(mandate.mandate), 2))
    return lines


def _heading(mandate: MandateView) -> str:
    return SEPARATOR.join(
        (
            str(mandate.parts.initiative),
            mandate.member.name,
            f"on {mandate.machine}",
            f"mandate {mandate.mandate}",
        )
    )


def _state(mandate: MandateView, now: datetime) -> str:
    """Whether it goes on, with its last step and how much is left."""
    since = how_long(mandate.state_changed_at, now)
    parts: list[str] = []
    if mandate.end_reason is not None:
        door = mandate.ended_via
        why = END_WORDS[mandate.end_reason]
        ended = why if door is None else f"{why} {STOPPED_FROM[door]}"
        parts.append(f"ended {since} ago: {ended}")
    elif mandate.hold is not None:
        parts.append(f"held {since} ago")
    parts.append(NO_STEP if mandate.step is None else _step(mandate.step, now))
    if mandate.steps_left is not None:
        parts.append(steps_left_words(mandate.steps_left))
    return SEPARATOR.join(parts)


def _step(step: MandateStepView, now: datetime) -> str:
    when = step.ended_at or step.claimed_at
    words = step_words(Step(step.slice, step.phase))
    return (
        f"{words} {STEP_WORDS[step.state]} {how_long(when, now)} ago, run {step.run_id}"
    )


def steps_left_words(steps: int) -> str:
    return "1 step left" if steps == 1 else f"{steps} steps left"


def _about(mandate: MandateView) -> list[str]:
    """What it was given as: the parts, the conditions and the user's words."""
    given = f"{said_words(mandate.said)}, {GIVEN_WORDS[mandate.given_via]}"
    return [
        parts_words(mandate.parts),
        *(prose_line("they also said: ", one) for one in mandate.parts.conditions),
        prose_line(f"{given}: ", mandate.words),
    ]


def _rejected(code: str | None, problems: tuple[str, ...]) -> str:
    lines = [f"rejected: {code or ''}".rstrip(": ")]
    for problem in problems:
        lines += wrapped(problem)
    return _text(lines)


def _text(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"
