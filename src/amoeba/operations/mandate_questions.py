"""What the user is asked when a mandate is held (slice 325, D7), but for the one hold
that the store's sweep makes and words itself (``session_ended``).

Pure. A question can quote what the user wrote, and is only ever stored in its case.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Final

from amoeba.operations.mandate_outcomes import Held
from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    NoPlan,
    PlanRun,
    Step,
    UnreadPart,
)
from amoeba.operations.mandate_texts import joined, phase_words, quoted, step_words
from amoeba.operations.runs_document import COMPLETED_STATUS, PAUSED_STATUS
from amoeba.store.mandate_ends import Hold
from amoeba.store.mandate_rows import step_name
from amoeba.store.mandate_values import HoldReason, StepPhase

#: How much of what they, or the session, wrote a question quotes.
_WROTE_MAX_CHARS: Final = 300

type _Asked = tuple[str, str | None]


def hold_of(held: Held, initiative: int) -> Hold:
    """The hold as it is stored, with its question and what Amoeba recommends."""
    question, recommendation = _QUESTIONS[held.reason](held, initiative)
    return Hold(
        held.reason,
        question,
        recommendation,
        detail=None if held.step is None else _name(held.step),
        run=None if held.run is None else held.run.run_id,
        also=tuple(run.run_id for run in held.also),
    )


def _stop(held: Held, initiative: int) -> _Asked:
    step = _step(held)
    go_on = f"Go on with the {step_words(step)}"
    if step.phase is StepPhase.DESIGN:
        return (
            f"Stopped before {step.slice}, as you asked. Go on with its design?",
            go_on,
        )
    return f"Stopped before the {step_words(step)}, as you asked. Go on with it?", go_on


def _he_wrote(held: Held, initiative: int) -> _Asked:
    wrote = "" if held.words is None else f" {quoted(held.words, _WROTE_MAX_CHARS)}"
    what = f"initiative {initiative}" if held.step is None else str(held.step.slice)
    opening = f"You wrote{wrote}." if wrote else "You wrote something that may stop it."
    return f"{opening} Carry on with {what} as recorded?", "Carry on as recorded"


def _open_decisions(held: Held, initiative: int) -> _Asked:
    names = [
        name
        for one in held.missing
        if one.kind is MissingKind.OPEN_DECISIONS
        for name in one.names
    ]
    return f"The {step_words(_step(held))} leaves you: {', '.join(names)}.", None


def _review_failed(held: Held, initiative: int) -> _Asked:
    messages = [
        message
        for one in held.missing
        if one.kind is MissingKind.GATE_REFUSED
        for message in one.names
    ]
    run = held.run
    if not messages and run is not None and run.pause is not None:
        messages = [run.pause]
    whose = _run_words(held, initiative) if held.step is None else _whose(held.step)
    then = (
        "try the step once more"
        if run is not None and run.status == COMPLETED_STATUS
        else "resume the run"
    )
    return (
        f"The review of {whose} did not clear{_after(messages)}.{_also(held)}",
        f"Fix what is right in the review, then {then}",
    )


def _run_paused(held: Held, initiative: int) -> _Asked:
    run = held.run
    if run is None:
        raise ValueError("a run that is paused is not named")
    words = _run_words(held, initiative)
    if run.status == PAUSED_STATUS:
        state = f"is paused{_after([run.pause] if run.pause else [])}"
    else:
        state = f"has lost its process{_after([run.liveness] if run.liveness else [])}"
    return f"{_upper(words)} {state}. How should it go on?{_also(held)}", None


def _not_moved(held: Held, initiative: int) -> _Asked:
    step = _step(held)
    lacks = [_lacks(one, step) for one in held.missing]
    if not lacks:
        lacks = [f"{step.slice} is not in the plan any more"]
    return (
        f"The run of {_whose(step)} ended, and the plan has not moved: "
        f"{'; '.join(lacks)}.",
        "Find out why, then try the step once more",
    )


def _not_started(held: Held, initiative: int) -> _Asked:
    said = held.agent_said
    ended = "" if said is None else f" It ended with {quoted(said, _WROTE_MAX_CHARS)}."
    return (
        f"The session did not start {_whose(_step(held))}: it was given the step "
        f"twice, and there is no run of it.{ended}",
        "Start it",
    )


def _not_in_plan(held: Held, initiative: int) -> _Asked:
    if held.no_plan is NoPlan.NO_SUCH_INITIATIVE:
        return f"The project has no initiative {initiative}.", None
    if held.no_plan is NoPlan.NO_SLICE_PLAN:
        return f"Initiative {initiative} has no slice plan.", None
    noun = "slice" if len(held.names) == 1 else "slices"
    return f"Initiative {initiative} has no {noun} {joined(held.names)}.", None


def _unnumbered(held: Held, initiative: int) -> _Asked:
    names = joined([f'"{name}"' for name in held.names])
    one = len(held.names) == 1
    return (
        f"{names} in the plan of {initiative} {'has' if one else 'have'} no number.",
        "Number it" if one else "Number them",
    )


def _unreadable(held: Held, initiative: int) -> _Asked:
    if not held.unread:
        return "What you wrote could not be read.", "Try again"
    what = {
        UnreadPart.PLAN: f"The plan of {initiative}",
        UnreadPart.RUNS: "The list of runs",
    }
    said = [f"{what[one.part]} could not be read: {one.detail}." for one in held.unread]
    return " ".join(said), "Try again"


def _worded_by_the_store(held: Held, initiative: int) -> _Asked:
    raise ValueError("the sweep words a hold for a session that ended")


_QUESTIONS: Final[Mapping[HoldReason, Callable[[Held, int], _Asked]]] = {
    HoldReason.STOP: _stop,
    HoldReason.HE_WROTE: _he_wrote,
    HoldReason.OPEN_DECISIONS: _open_decisions,
    HoldReason.REVIEW_FAILED: _review_failed,
    HoldReason.RUN_PAUSED: _run_paused,
    HoldReason.NOT_MOVED: _not_moved,
    HoldReason.NOT_STARTED: _not_started,
    HoldReason.NOT_IN_PLAN: _not_in_plan,
    HoldReason.UNNUMBERED: _unnumbered,
    HoldReason.UNREADABLE: _unreadable,
    HoldReason.SESSION_ENDED: _worded_by_the_store,
}


# --- Parts of a question -----------------------------------------------------------


def _step(held: Held) -> Step:
    if held.step is None:
        raise ValueError(f"a hold for {held.reason.value} names no step")
    return held.step


def _name(step: Step) -> str:
    return step_name(step.slice, step.phase)


def _whose(step: Step) -> str:
    """``326's design``."""
    return f"{step.slice}'s {phase_words(step.phase)}"


def _run_words(held: Held, initiative: int) -> str:
    """The run a hold is about: by its step, or by its id when it is none of the
    mandate's."""
    if held.step is not None:
        return f"the run of {_whose(held.step)}"
    if held.run is None:
        raise ValueError(f"a hold for {held.reason.value} names no run")
    return f"the run {_named(held.run, initiative)}"


def _named(run: PlanRun, initiative: int) -> str:
    return f"{run.run_id} of {initiative if run.slice is None else run.slice}"


def _also(held: Held) -> str:
    """The other runs that a lift passes over too, or that are resumed after it."""
    if not held.also:
        return ""
    return f" Not going either: {joined([run.run_id for run in held.also])}."


def _after(words: list[str]) -> str:
    return f": {'; '.join(words)}" if words else ""


def _upper(words: str) -> str:
    return words[:1].upper() + words[1:]


def _lacks(missing: Missing, step: Step) -> str:
    names = ", ".join(missing.names)
    match missing.kind:
        case MissingKind.NOTHING_WRITTEN if step.phase is StepPhase.DESIGN:
            return "there is no design"
        case MissingKind.NOTHING_WRITTEN:
            return "there is no task file with tasks"
        case MissingKind.TASKS_OPEN:
            return f"the slice is not complete, {names} tasks are done"
        case MissingKind.NOT_MERGED:
            return f"not merged: {names}"
        case MissingKind.GATE_REFUSED | MissingKind.OPEN_DECISIONS:
            return names
