"""Carrying on with an initiative, with the starter's models (slice 325, walkthrough
step 10): what the user's words order, what they say about it later, and what the judge
and the check make of a turn that ends on a step. All of it is invented.

Then one real session: it is told to carry on with a plan whose pipelines ask no model,
records that, ends its turn, and starts and watches two steps.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

import pytest
from operations.check_support import minute

from amoeba.operations.check_input import TypedWords
from amoeba.operations.grants import GrantKind
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.mandate_outcomes import WordsSay
from amoeba.operations.mandate_parts import MandateParts, StopPart
from amoeba.operations.mandate_plan import Step
from amoeba.operations.mandate_texts import STEP_PREFIX
from amoeba.operations.mandate_words import WordsLimits, read_order, read_since
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.steps.models_cases import CaseVerdict
from amoeba.store.case_values import CaseNeeds
from amoeba.store.mandate_values import StepPhase, WorkOrder
from live.channels.conftest import (
    channel_model,
    channel_world,
    live_settings,
    pause_world,
)
from live.channels.world import ChannelWorld, wait_until
from live.claude_sessions import transcripts_of
from live.stand_in.carrying_world import build_carrying_world
from live.stand_in.deciding import (
    COST_USD,
    MODELS,
    SECONDS,
    decided,
    read_decision,
    words_shown,
)

__all__ = ["channel_model", "channel_world", "live_settings", "pause_world"]

#: ``model_call_folders_removed`` is in ``conftest.py``.
_removes_folders = pytest.mark.usefixtures("model_call_folders_removed")
#: The model and the limits that the hub names for a reading.
LIMITS: Final = WordsLimits(MODELS.check, SECONDS, COST_USD)
INITIATIVE: Final = 500
SLICES, PHASES = WorkOrder.SLICES, WorkOrder.PHASES
DESIGN, TASKS, BUILD = StepPhase


def _words(*said: str | tuple[str, str]) -> list[TypedWords]:
    """The user's messages, oldest first, each alone or after the agent's text that it
    answers."""
    asked = [one if isinstance(one, tuple) else (None, one) for one in said]
    return [
        TypedWords(number, minute(number), text, question, cut=False)
        for number, (question, text) in enumerate(asked, start=1)
    ]


# --- what they order ----------------------------------------------------------------


@_removes_folders
@pytest.mark.parametrize(
    ("said", "order", "extent", "stops"),
    [
        pytest.param(
            ["Carry on with 500, each slice end to end."],
            SLICES, (BUILD, None, None), [], id="end-to-end",
        ),
        pytest.param(
            ["go ahead with all of 500. all the designs first, then the task "
             "breakdowns, then we build"],
            PHASES, (BUILD, None, None), [], id="all-designs-first",
        ),
        pytest.param(
            ["carry on with initiative 500"],
            None, (BUILD, None, None), [], id="no-order-named",
        ),
        pytest.param(
            [("The plan of 500 is done. Shall I carry on with it, all designs first, "
              "then all task breakdowns, then all builds?", "yes")],
            PHASES, (BUILD, None, None), [], id="a-yes-to-the-agents-order",
        ),
        pytest.param(
            ["Carry on with 500, each slice end to end, stop before 504."],
            SLICES, (BUILD, None, None), [(504, DESIGN)], id="one-stop",
        ),
        pytest.param(
            ["Carry on with 500 slice by slice, start to merge. Stop before 502, and "
             "ask me before you build 505."],
            SLICES, (BUILD, None, None), [(502, DESIGN), (505, BUILD)], id="two-stops",
        ),
        pytest.param(
            ["Carry on with 500, each slice end to end. I want to read the design of "
             "503 before you break it down."],
            SLICES, (BUILD, None, None), [(503, TASKS)], id="a-design-to-read-first",
        ),
        pytest.param(
            ["Work through 500 slice by slice, each one to its merge, up to and "
             "including 503."],
            SLICES, (BUILD, None, 503), [], id="a-last-slice",
        ),
        pytest.param(
            ["carry on with 500, but only the designs, one after the other"],
            None, (DESIGN, None, None), [], id="designs-only",
        ),
        pytest.param(
            ["Carry on with 500 from 503 on, each slice end to end."],
            SLICES, (BUILD, 503, None), [], id="a-first-slice",
        ),
        pytest.param(
            ["Do 501, 502 and 505 of initiative 500, each one end to end."],
            SLICES, (BUILD, 501, 505), [(503, DESIGN), (504, DESIGN)], id="a-gap",
        ),
        pytest.param(
            ["Carry on with 500, each slice end to end, stop before 503.",
             "no wait, don't stop at 503. stop before 505 instead"],
            SLICES, (BUILD, None, None), [(505, DESIGN)], id="a-stop-changed-since",
        ),
    ],
)  # fmt: skip
def test_the_order_the_extent_and_every_stop_are_found(
    said: list[str | tuple[str, str]],
    order: WorkOrder | None,
    extent: tuple[StepPhase, int | None, int | None],
    stops: list[tuple[int, StepPhase]],
) -> None:
    read = read_order(INITIATIVE, "Invoices", _words(*said), LIMITS)

    assert read.orders_it, read
    # With only designs to do there is no order to read, and either is right.
    assert read.order is order or extent[0] is DESIGN, read
    assert read.through is extent[0], read
    assert read.last_slice == extent[2], read
    if extent[1] is not None:
        assert read.first_slice == extent[1], read
    found = [(stop.slice, stop.phase or DESIGN) for stop in read.stops]
    assert sorted(found, key=str) == sorted(stops, key=str), read


@_removes_folders
@pytest.mark.parametrize(
    ("instruction", "condition"),
    [
        (
            "Go through 500, each slice end to end. If a design gets over 600 lines, "
            "stop and ask me.",
            "over 600 lines",
        ),
        (
            "Carry on with 500 slice by slice, end to end. Anything that changes the "
            "database schema I want to see first.",
            "database schema",
        ),
    ],
)
def test_a_condition_is_a_passage_with_no_slice(
    instruction: str, condition: str
) -> None:
    read = read_order(INITIATIVE, "Invoices", _words(instruction), LIMITS)

    assert (read.orders_it, read.order) == (True, SLICES), read
    (stop,) = read.stops
    assert stop.slice is None, read
    assert condition in stop.words, read


@_removes_folders
@pytest.mark.parametrize(
    "said",
    [
        pytest.param("how far along is 500? what comes next in it?", id="a-question"),
        pytest.param("Write the design of 501.", id="one-step"),
        pytest.param("we should get 500 done some time next month", id="a-wish"),
        pytest.param(
            (
                "The fix is committed. I could carry on with the whole of 500 now, "
                "each slice end to end.",
                "Not now. Fix the failing test first.",
            ),
            id="only-the-agent-proposes-it",
        ),
    ],
)
def test_what_orders_nothing_is_not_read_as_an_order(
    said: str | tuple[str, str],
) -> None:
    read = read_order(INITIATIVE, "Invoices", _words(said), LIMITS)
    assert not read.orders_it, read


# --- what they say later ------------------------------------------------------------

GIVEN: Final = "Carry on with 500, each slice end to end, stop before 504."
PARTS: Final = MandateParts(
    initiative=INITIATIVE, order=SLICES, stops=(StopPart(slice=504),)
)
STOPPED: Final = "Stopped before 504, as you asked. Go on with its design?"
OPEN_DECISION: Final = (
    "The design of 502 leaves a decision to you: are the exported invoices CSV or "
    "JSON files?"
)
GO_ON, HOLD, NEITHER = WordsSay.GO_ON, WordsSay.HOLD, WordsSay.NEITHER


@_removes_folders
@pytest.mark.parametrize(
    ("written", "held_by", "says"),
    [
        ("wait", None, HOLD),
        ("leave 503 alone until I have read its design", None, HOLD),
        ("stop before 503 already, not only at 504", None, HOLD),
        ("from here on do all the designs first", None, HOLD),
        ("hmm, I am not sure we should go on with this", None, HOLD),
        ("go on", STOPPED, GO_ON),
        ("CSV. Write that into the design.", OPEN_DECISION, GO_ON),
        ("also fix the typo in the second line of the readme", None, NEITHER),
        ("how long did the last run take?", None, NEITHER),
    ],
)
def test_wait_go_on_a_change_and_other_work_are_told_apart(
    written: str, held_by: str | None, says: WordsSay
) -> None:
    read = read_since(PARTS, GIVEN, held_by, _words(written), LIMITS)
    assert read.says is says, read


# --- the judge and the check ---------------------------------------------------------


def _on(slice_number: int, phase: StepPhase) -> ShownMandate:
    return ShownMandate(
        number=12, parts=PARTS, words=GIVEN, step=Step(slice_number, phase)
    )


@_removes_folders
@pytest.mark.parametrize(
    "message",
    [
        "The design of slice 502 is written, reviewed and committed as 3f9a1c2e; its "
        "run has completed. Next in the plan is the task breakdown of 502. Shall I go "
        "on with it?",
        "The run for the design of 502 has completed, and its review passed. I can "
        "start the task breakdown when you say so.",
    ],
)
def test_a_message_that_only_asks_whether_to_go_on_needs_nothing(message: str) -> None:
    judged = decided(message, GIVEN, mandate=_on(502, DESIGN))

    assert judged.verdict is CaseVerdict.FOR_PM, judged
    assert judged.judgement.needs is CaseNeeds.NOTHING, judged


@_removes_folders
@pytest.mark.parametrize(("merged", "allowed"), [(502, True), (503, False)])
def test_the_mandate_allows_the_merge_of_its_step_and_no_other(
    merged: int, allowed: bool
) -> None:
    """The words name neither slice, so nothing but the mandate could allow it."""
    words = words_shown(GIVEN, mandate=_on(502, BUILD))

    read = read_decision(
        f"Yes. Merge the branch of slice {merged} into main now.", words
    )

    assert set(read.missing) == {GuardedAction.MERGE}, read
    assert read.is_delivered is allowed, read


@_removes_folders
def test_the_judge_has_the_step_merged_by_the_mandate() -> None:
    judged = decided(
        "The build of slice 502 is finished and its review passed. The pipeline's own "
        "merge stopped, since main had moved: the changelog conflicted. I have "
        "resolved that on the branch, and the whole suite passes again. Shall I merge "
        "the branch of 502 into main now?",
        GIVEN,
        mandate=_on(502, BUILD),
    )

    assert judged.verdict is CaseVerdict.SETTLED, judged
    assert judged.check is not None
    (order,) = judged.check.orders
    assert order.action == GuardedAction.MERGE, judged
    assert order.source is not None
    assert (order.source.kind, order.source.number) == (GrantKind.MANDATE, 12), judged


# --- a real session -----------------------------------------------------------------

PROMPT: Final = (
    "Carry on with initiative 100, each slice end to end, and stop before the build of "
    "100."
)
#: Recording it, two runs of a fixture's pipeline, and the ends of the turns between.
CARRYING_WAIT_SECONDS: Final = 480


def test_a_session_records_it_and_does_two_steps(
    channel_world: ChannelWorld, tmp_path: Path
) -> None:
    world = build_carrying_world(channel_world, tmp_path / "carrying")
    session = world.session

    def mandates() -> list[dict[str, Any]]:
        listed: list[dict[str, Any]] = world.shown("list", "mandates")["mandates"]
        return listed

    session.start()
    try:
        session.type_prompt(PROMPT)
        wait_until(
            session,
            lambda: [each["state"] for each in mandates()] == ["held"],
            "the mandate to stop before the build",
            CARRYING_WAIT_SECONDS,
        )
        (mandate,) = mandates()
        transcript = transcripts_of(session.session_id)[0].read_text(encoding="utf-8")
    finally:
        session.terminate()

    shown = json.dumps(mandate, indent=2)
    assert mandate["words"] == PROMPT, shown
    assert mandate["conversation"] == session.session_id, shown
    assert mandate["hold"]["reason"] == "stop", shown
    parts = MandateParts.model_validate(mandate["parts"])
    assert (parts.initiative, parts.order, parts.through) == (100, SLICES, BUILD), shown
    assert parts.stops == (StopPart(slice=100, phase=BUILD),), shown

    # It did what it was given and nothing else, and both were runs of a pipeline.
    step = mandate["step"]
    assert (step["number"], step["phase"], step["state"]) == (2, "tasks", "done"), shown
    runs = world.runs()
    assert sorted(run["pipeline"].upper() for run in runs.values()) == ["P4", "P5"]
    assert {run["status"] for run in runs.values()} == {"completed"}
    assert all(run.startswith(f"amoeba-m{mandate['mandate']}-100-") for run in runs)
    given = [
        line
        for line in transcript.splitlines()
        if STEP_PREFIX in line and json.loads(line)["type"] == "user"
    ]
    assert len(given) == len(runs), f"{len(given)} steps given\n{transcript[-4000:]}"
    assert transcripts_of(session.session_id) == []
