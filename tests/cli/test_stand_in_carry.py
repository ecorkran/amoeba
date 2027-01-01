"""What ``amoeba stand-in`` asks and does for the next step of a mandate at the end of a
turn (slice 325, D5, D6, D8)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, datetime
from pathlib import Path
from subprocess import CompletedProcess
from typing import Any

import pytest
from looking_claude import Script
from operations.case_steps_support import CONVERSATION
from operations.mandate_looks import PLAN
from operations.plan_rig import FailsFirst
from transcript_entries import pm_mid_turn

from amoeba.cli import stand_in_carry
from amoeba.cli.stand_in_carry import Carrying, NextStep
from amoeba.cli.stand_in_case import model_seconds
from amoeba.operations.mandate_outcomes import Reading, WordsSay
from amoeba.operations.mandate_plan import PlanReport
from amoeba.operations.stoppable_run import run_until
from amoeba.store.mandate_values import HoldReason, MandateState, StepPhase
from cli.carrying_hook import GO_ON, HOLD, NEITHER, CarryingHook, hook_at_home
from cli.stand_in_support import configure


@pytest.fixture
def hook(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Iterator[CarryingHook]:
    yield from hook_at_home(tmp_path, monkeypatch, capsys)


class _Asked:
    """The calls to the hub: each step's name and document."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        really = stand_in_carry.run_step

        def recorded(step: Any, document: Any) -> Any:
            self.calls.append((step.name, dict(document)))
            return really(step, document)

        monkeypatch.setattr(stand_in_carry, "run_step", recorded)

    @property
    def names(self) -> list[str]:
        return [name for name, _ in self.calls]

    @property
    def last(self) -> dict[str, Any]:
        return self.calls[-1][1]


@pytest.fixture
def to_hub(monkeypatch: pytest.MonkeyPatch) -> _Asked:
    return _Asked(monkeypatch)


# --- the look and the step -----------------------------------------------------------


def test_the_next_step_is_claimed_and_given(hook: CarryingHook, to_hub: _Asked) -> None:
    hook.carries()

    reason = hook.ends("I recorded it.").reason

    step = hook.claimed
    assert (step.slice, step.phase) == (100, StepPhase.DESIGN)
    assert reason.startswith("Amoeba, carrying on for the user")
    assert "is the design of 100" in reason
    given = ["run", "P4", "100", "--run-id", step.run_id, "--background"]
    assert hook.pasted(reason) == given
    assert hook.times_asked == 0
    assert to_hub.names == ["mandate_look", "mandate_next"]
    sent = to_hub.last
    assert sent["conversation"] == CONVERSATION
    assert [one.number for one in sent["plan"].slices] == [100, 101, 102]
    assert (sent["reading"], sent["wrote_after"]) == (None, False)
    assert sent["agent_said"] == "I recorded it."


def test_the_plan_is_read_where_the_mandate_was_given(hook: CarryingHook) -> None:
    """The hook's own directory is no repo."""
    hook.carries()
    hook.plan.branch("100-slice.slice-100")
    hook.plan.slice(100, status="complete", designed=True, tasks=(2, 2))

    assert "is the build of 100" in hook.ends().reason


@pytest.mark.parametrize(
    ("status", "kind", "words"),
    [("failed", None, ["--resume"]), ("completed", None, ["P4", "100", "--run-id"])],
)
def test_a_step_tried_again_goes_on_in_its_run_or_in_a_new_one(
    hook: CarryingHook, status: str, kind: str | None, words: list[str]
) -> None:
    hook.carries()
    hook.ends()
    first = hook.claimed.run_id
    hook.runs(status, kind=kind)
    hook.works()
    assert hook.ends().is_silent
    assert hook.mandate().hold_reason is HoldReason.NOT_MOVED

    hook.types("try it again")
    hook.reads_as(GO_ON)
    given = hook.pasted(hook.ends().reason)

    assert given[1 : 1 + len(words)] == words
    assert (first in given) == (status == "failed")
    assert hook.claimed.attempt == 2


def test_he_types_only_go_on_and_a_paused_run_is_resumed(hook: CarryingHook) -> None:
    hook.carries()
    hook.ends()
    hook.runs("paused", kind="loop_exhausted")
    hook.works()
    assert hook.ends().is_silent
    assert hook.mandate().hold_reason is HoldReason.REVIEW_FAILED

    hook.types("go on")
    hook.reads_as(GO_ON)
    run = hook.claimed.run_id
    assert hook.pasted(hook.ends().reason) == ["run", "--resume", run, "--background"]


def test_a_path_with_a_space_and_a_quote_can_be_pasted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    odd = tmp_path / "it's mine"
    odd.mkdir()
    for hook in hook_at_home(odd, monkeypatch, capsys):
        hook.carries()
        assert hook.pasted(hook.ends().reason)[1] == "P4"


# --- his words -----------------------------------------------------------------------


def test_what_he_wrote_since_is_read_once_with_what_it_answers(
    hook: CarryingHook, to_hub: _Asked
) -> None:
    hook.carries()
    hook.ends()
    hook.runs()
    hook.works("The design is under way.")
    typed = hook.types("How long will it take?")
    page = hook.write_on_page("Name the branch well.")
    hook.reads_as(NEITHER)

    hook.works()
    assert hook.ends().is_silent
    assert hook.times_asked == 1
    prompt = hook.read_prompt
    assert "each slice end to end, to the last merge" in prompt
    assert "The design is under way." in prompt
    assert "How long will it take?" in prompt
    assert "Name the branch well." in prompt
    assert "carry on with 100" not in prompt.partition("written since")[2]
    assert to_hub.last["reading"] == Reading(says=WordsSay.NEITHER)
    seen = to_hub.last["read"]
    assert (seen.entry, seen.page_said) == (typed, page)

    hook.works()
    assert hook.ends().is_silent
    assert hook.times_asked == 1
    assert to_hub.last["reading"] is None


def test_his_stop_holds_it_and_nothing_is_claimed(hook: CarryingHook) -> None:
    hook.carries()
    hook.types("Wait, not yet.")
    hook.reads_as(HOLD)

    assert hook.ends().is_silent
    mandate = hook.mandate()
    assert (mandate.state, mandate.hold_reason) == (
        MandateState.HELD,
        HoldReason.HE_WROTE,
    )
    assert "Wait, not yet." in str(hook.case(1).question)
    assert hook.steps() == ()


@pytest.mark.parametrize(
    "script", [Script(reads=None), Script(reads={"says": "perhaps", "words": None})]
)
def test_words_that_could_not_be_read_hold_it_and_are_read_again(
    hook: CarryingHook, script: Script
) -> None:
    hook.carries()
    hook.types("stop")
    hook.model_is(script)

    assert hook.ends().is_silent
    assert hook.mandate().hold_reason is HoldReason.UNREADABLE

    hook.reads_as(HOLD)
    assert hook.ends("I will stop.").is_silent
    assert hook.mandate().hold_reason is HoldReason.HE_WROTE
    assert hook.steps() == ()


def test_what_he_writes_while_the_hook_reads_starts_no_step(
    hook: CarryingHook, to_hub: _Asked
) -> None:
    hook.carries()

    def types_meanwhile(stopped: threading.Event) -> Callable[..., Any]:
        run = run_until(stopped)

        def meanwhile(argv: Sequence[str], **more: Any) -> CompletedProcess[str]:
            if argv[:3] == ["sq", "runs", "list"]:
                late = pm_mid_turn("Stop!", "typed-late", datetime.now(UTC))
                hook.write(late)
            return run(argv, **more)

        return meanwhile

    assert _next_step(hook, types_meanwhile) is None
    assert to_hub.last["wrote_after"] is True
    assert hook.steps() == ()
    assert hook.mandate().state is MandateState.STANDING

    hook.reads_as(HOLD)
    assert hook.ends().is_silent
    assert hook.mandate().hold_reason is HoldReason.HE_WROTE


def test_without_a_transcript_his_words_count_as_unread(hook: CarryingHook) -> None:
    hook.carries()
    unknown = {**hook.hook_input, "last_assistant_message": "Done."}
    del unknown["transcript_path"]

    with Carrying(unknown, time.monotonic_ns()) as carrying:
        assert carrying.next_step() is None
    assert hook.mandate().hold_reason is HoldReason.UNREADABLE


# --- the plan ------------------------------------------------------------------------


def _next_step(
    hook: CarryingHook, runs_until: Callable[[threading.Event], Any]
) -> NextStep | None:
    given = {**hook.hook_input, "last_assistant_message": "Done."}
    with Carrying(given, time.monotonic_ns(), runs_until) as carrying:
        return carrying.next_step()


@pytest.mark.parametrize("word", ["get", "slices", "tasks"])
def test_a_plan_that_cannot_be_read_once_is_read_again(
    hook: CarryingHook, word: str
) -> None:
    hook.carries()
    assert _next_step(hook, lambda _: FailsFirst(word, 1)) is not None


@pytest.mark.parametrize("word", ["get", "slices", "tasks"])
def test_a_plan_that_cannot_be_read_twice_holds_it_until_it_can(
    hook: CarryingHook, word: str
) -> None:
    hook.carries()

    assert _next_step(hook, lambda _: FailsFirst(word, 2)) is None
    assert hook.mandate().hold_reason is HoldReason.UNREADABLE
    assert "cf: out of order" in str(hook.case(1).question)

    assert "is the design of 100" in hook.ends().reason
    assert hook.mandate().state is MandateState.STANDING


def test_a_list_of_runs_that_cannot_be_read_holds_it(hook: CarryingHook) -> None:
    hook.carries()
    hook.plan.list_runs(exit_code=1)

    assert hook.ends().is_silent
    assert hook.mandate().hold_reason is HoldReason.UNREADABLE
    assert "sq runs list" in str(hook.case(1).question)
    assert hook.steps() == ()


# --- the time ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("elapsed", "calls", "seconds"),
    [(10, 1, 90), (10, 2, 82), (60, 1, 45), (60, 2, 32), (100, 2, 0)],
)
def test_the_readings_leave_room_for_each_call_still_to_make(
    hook: CarryingHook,
    monkeypatch: pytest.MonkeyPatch,
    elapsed: int,
    calls: int,
    seconds: float,
) -> None:
    configure(judge_turn_seconds=90)
    hook.configure(judge_turn_seconds=90)
    hook.carries()
    hook.types("How is it?")
    given: list[float] = []

    def plan(_mandate: object, allowed: float, _run: object) -> PlanReport:
        given.append(allowed)
        return PLAN

    def words(*texts: Any, **_more: object) -> Reading:
        given.append(texts[-1].seconds)
        return Reading(says=WordsSay.NEITHER)

    monkeypatch.setattr(stand_in_carry, "read_plan", plan)
    monkeypatch.setattr(stand_in_carry, "read_since", words)
    carried = hook.look()

    started = time.monotonic_ns() - elapsed * 10**9
    with Carrying(hook.hook_input, started) as carrying:
        carrying.begin(carried, calls)
        assert carrying.next_step() is not None

    assert given == [pytest.approx(seconds, abs=1)] * 2
    assert model_seconds(90, elapsed, calls) == seconds
