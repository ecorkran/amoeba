"""What the user is asked for each hold (slice 325, D7)."""

from __future__ import annotations

import pytest

from amoeba.operations.mandate_next import LIFTS_BY_ITSELF
from amoeba.operations.mandate_outcomes import Held
from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    NoPlan,
    Step,
    Unread,
    UnreadPart,
)
from amoeba.operations.mandate_questions import hold_of
from amoeba.store.mandate_values import HoldReason, StepPhase
from operations.mandate_looks import paused, run

DESIGN, TASKS, BUILD = StepPhase
OF_DESIGN, OF_TASKS, OF_BUILD = (Step(326, phase) for phase in StepPhase)
ENDED = run("own", "completed")


def _missing(kind: MissingKind, *names: str) -> tuple[Missing, ...]:
    return (Missing(kind=kind, names=names),)


REFUSED = _missing(MissingKind.GATE_REFUSED, "Review: CONCERNS")
BOTH_UNREAD = (
    Unread(part=UnreadPart.PLAN, detail="cf: exit 1"),
    Unread(part=UnreadPart.RUNS, detail="sq: not found"),
)

ASKED: list[tuple[Held, str, str | None]] = [
    (
        Held(HoldReason.STOP, step=OF_DESIGN),
        "Stopped before 326, as you asked. Go on with its design?",
        "Go on with the design of 326",
    ),
    (
        Held(HoldReason.STOP, step=OF_BUILD),
        "Stopped before the build of 326, as you asked. Go on with it?",
        "Go on with the build of 326",
    ),
    (
        Held(HoldReason.HE_WROTE, step=OF_TASKS, words="wait\nwith that"),
        'You wrote "wait with that". Carry on with 326 as recorded?',
        "Carry on as recorded",
    ),
    (
        Held(HoldReason.HE_WROTE, words="wait"),
        'You wrote "wait". Carry on with initiative 320 as recorded?',
        "Carry on as recorded",
    ),
    (
        Held(HoldReason.HE_WROTE),
        "You wrote something that may stop it. Carry on with initiative 320 as "
        "recorded?",
        "Carry on as recorded",
    ),
    (
        Held(
            HoldReason.OPEN_DECISIONS,
            step=OF_DESIGN,
            run=ENDED,
            missing=(*REFUSED, *_missing(MissingKind.OPEN_DECISIONS, "D3", "D5")),
        ),
        "The design of 326 leaves you: D3, D5.",
        None,
    ),
    (
        Held(HoldReason.REVIEW_FAILED, step=OF_DESIGN, run=ENDED, missing=REFUSED),
        "The review of 326's design did not clear: Review: CONCERNS.",
        "Fix what is right in the review, then try the step once more",
    ),
    (
        Held(
            HoldReason.REVIEW_FAILED,
            step=OF_DESIGN,
            run=paused(pause="loop_exhausted"),
            also=(paused("other"),),
        ),
        "The review of 326's design did not clear: loop_exhausted. Not going either: "
        "other.",
        "Fix what is right in the review, then resume the run",
    ),
    (
        Held(HoldReason.REVIEW_FAILED, run=paused("other", "not_converging")),
        "The review of the run other of 100 did not clear: not_converging.",
        "Fix what is right in the review, then resume the run",
    ),
    (
        Held(HoldReason.RUN_PAUSED, step=OF_BUILD, run=paused()),
        "The run of 326's build is paused: awaits_human. How should it go on?",
        None,
    ),
    (
        Held(
            HoldReason.RUN_PAUSED,
            run=run("other", liveness="orphaned").model_copy(update={"slice": None}),
        ),
        "The run other of 320 has lost its process: orphaned. How should it go on?",
        None,
    ),
    (
        Held(
            HoldReason.NOT_MOVED,
            step=OF_BUILD,
            run=ENDED,
            missing=(
                *_missing(MissingKind.TASKS_OPEN, "3 of 4"),
                *_missing(MissingKind.NOT_MERGED, "326-slice.wake"),
            ),
        ),
        "The run of 326's build ended, and the plan has not moved: the slice is not "
        "complete, 3 of 4 tasks are done; not merged: 326-slice.wake.",
        "Find out why, then try the step once more",
    ),
    (
        Held(
            HoldReason.NOT_MOVED,
            step=OF_DESIGN,
            missing=_missing(MissingKind.NOTHING_WRITTEN),
        ),
        "The run of 326's design ended, and the plan has not moved: there is no "
        "design.",
        "Find out why, then try the step once more",
    ),
    (
        Held(
            HoldReason.NOT_MOVED,
            step=OF_TASKS,
            missing=_missing(MissingKind.NOTHING_WRITTEN),
        ),
        "The run of 326's task breakdown ended, and the plan has not moved: there is "
        "no task file with tasks.",
        "Find out why, then try the step once more",
    ),
    (
        Held(HoldReason.NOT_MOVED, step=OF_TASKS),
        "The run of 326's task breakdown ended, and the plan has not moved: 326 is not "
        "in the plan any more.",
        "Find out why, then try the step once more",
    ),
    (
        Held(HoldReason.NOT_STARTED, step=OF_DESIGN),
        "The session did not start 326's design: it was given the step twice, and "
        "there is no run of it.",
        "Start it",
    ),
    (
        Held(HoldReason.NOT_IN_PLAN, names=("340",)),
        "Initiative 320 has no slice 340.",
        None,
    ),
    (
        Held(HoldReason.NOT_IN_PLAN, names=("340", "350")),
        "Initiative 320 has no slices 340 and 350.",
        None,
    ),
    (
        Held(HoldReason.NOT_IN_PLAN, no_plan=NoPlan.NO_SUCH_INITIATIVE),
        "The project has no initiative 320.",
        None,
    ),
    (
        Held(HoldReason.NOT_IN_PLAN, no_plan=NoPlan.NO_SLICE_PLAN),
        "Initiative 320 has no slice plan.",
        None,
    ),
    (
        Held(HoldReason.UNNUMBERED, names=("Tidy up",)),
        '"Tidy up" in the plan of 320 has no number.',
        "Number it",
    ),
    (
        Held(HoldReason.UNNUMBERED, names=("Tidy up", "Docs")),
        '"Tidy up" and "Docs" in the plan of 320 have no number.',
        "Number them",
    ),
    (
        Held(HoldReason.UNREADABLE, unread=BOTH_UNREAD),
        "The plan of 320 could not be read: cf: exit 1. The list of runs could not be "
        "read: sq: not found.",
        "Try again",
    ),
    (Held(HoldReason.UNREADABLE), "What you wrote could not be read.", "Try again"),
]


@pytest.mark.parametrize(("held", "question", "recommendation"), ASKED)
def test_the_question_of_each_hold(
    held: Held, question: str, recommendation: str | None
) -> None:
    hold = hold_of(held, 320)

    assert (hold.reason, hold.question) == (held.reason, question)
    assert hold.recommendation == recommendation
    assert hold.run == (None if held.run is None else held.run.run_id)


def test_each_reason_but_the_sweeps_has_a_question_here() -> None:
    asked = {held.reason for held, _, _ in ASKED}

    assert asked == set(LIFTS_BY_ITSELF) - {HoldReason.SESSION_ENDED}
    with pytest.raises(ValueError, match="the sweep words"):
        hold_of(Held(HoldReason.SESSION_ENDED), 320)


def test_a_stop_names_the_step_that_a_lift_passes() -> None:
    assert hold_of(Held(HoldReason.STOP, step=OF_BUILD), 320).detail == "326:build"


def test_a_long_message_is_cut_in_the_question() -> None:
    held = Held(HoldReason.HE_WROTE, words="wait " * 1000)

    assert len(hold_of(held, 320).question) < 400
