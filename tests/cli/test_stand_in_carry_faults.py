"""A session that carries on when something goes another way than planned (slice 325):
from the ``stand-in`` hook to what the store has after it."""

from __future__ import annotations

import subprocess
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any, Final

import pytest
from fake_sq import LIST_ARGV_RECORD_FILE
from looking_claude import Script

from amoeba.cli import stand_in_carry, stand_in_case
from amoeba.cli.stand_in_case import NothingDecidedError
from amoeba.client.errors import HubUnreachableError
from amoeba.operations.carry_stop import carry_stop
from amoeba.operations.steps.models_mandates import MANDATE_LOOK, MANDATE_NEXT
from amoeba.store.case_values import CaseReason, CaseState
from amoeba.store.mandate_values import HoldReason, MandateState, StepState
from amoeba.store.vocabulary import Door
from cli.carrying_hook import DONE, NEITHER, CarryingHook, hook_at_home
from cli.stand_in_support import configure

#: What the judge says, and what it orders.
DECIDES: Final = {"verdict": "settled", "text": "Take the plain list."}
LEAVES_IT: Final = {"verdict": "for_pm", "text": "A release is theirs to order."}


@pytest.fixture
def hook(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Iterator[CarryingHook]:
    yield from hook_at_home(tmp_path, monkeypatch, capsys)


def _holds(hook: CarryingHook) -> HoldReason | None:
    return hook.mandate().hold_reason


# --- the session does something else ------------------------------------------------


def test_after_other_work_in_between_the_same_step_is_given_again(
    hook: CarryingHook,
) -> None:
    hook.carries()
    first = hook.ends()
    run = hook.claimed.run_id
    # He interrupts, so that no hook runs, and types.
    hook.types("Fix the typo in the README first.")
    hook.reads_as(NEITHER)
    hook.works("Fixed.")

    again = hook.ends("The typo is fixed.")

    assert again.reason == first.reason
    [step] = hook.steps()
    assert (step.run_id, step.given, step.state) == (run, 2, StepState.CLAIMED)


@pytest.mark.parametrize(
    ("conditions", "answer"),
    [
        ((), "I would rather wait."),
        (
            ("not if a design gets over 600 lines",),
            "The design has 640 lines, so I start nothing.",
        ),
    ],
    ids=["it only talks", "a condition holds"],
)
def test_a_step_that_is_not_started_twice_holds_it_with_what_was_said(
    hook: CarryingHook, conditions: tuple[str, ...], answer: str
) -> None:
    hook.carries(parts={"conditions": list(conditions)})
    first = hook.ends().reason
    assert all(condition in first for condition in conditions)
    hook.works(answer)

    assert hook.ends(answer).reason == first
    hook.works(answer)
    assert hook.ends(answer).is_silent

    assert _holds(hook) is HoldReason.NOT_STARTED
    assert answer in str(hook.case(1).question)
    assert len(hook.steps()) == 1
    assert hook.ends(answer).is_silent
    assert hook.count() == 1


# --- the hub ------------------------------------------------------------------------


def _hub_is_down(monkeypatch: pytest.MonkeyPatch) -> None:
    def no_steps(*_args: object, **_kw: object) -> AbstractContextManager[None]:
        raise HubUnreachableError("no reply")

    monkeypatch.setattr(stand_in_case, "steps_for", no_steps)


def test_a_hub_that_is_down_is_said_only_in_a_session_that_had_a_step(
    hook: CarryingHook, monkeypatch: pytest.MonkeyPatch
) -> None:
    hook.types("Implement the slice.")
    hook.works()
    with monkeypatch.context() as down:
        _hub_is_down(down)
        assert hook.ends().is_silent

    hook.carries()
    hook.ends()
    hook.types("What is the time?")
    with monkeypatch.context() as down:
        _hub_is_down(down)
        ended = hook.ends()
    assert (ended.code, ended.out) == (1, "")
    [line] = ended.err.splitlines()
    assert line.startswith("amoeba stand-in: could not carry on: ")
    assert "no reply" in line
    assert "What is the time?" not in line

    hook.reads_as(NEITHER)
    assert hook.ends().reason
    assert len(hook.steps()) == 1


def _replaces_next(
    monkeypatch: pytest.MonkeyPatch, call: Callable[[Callable[[], Any]], Any]
) -> None:
    """``call`` is made in the place of ``mandate_next``, and can make it."""
    really = stand_in_carry.run_step

    def run(step: Any, document: Any) -> Any:
        if step is not MANDATE_NEXT:
            return really(step, document)
        return call(lambda: really(step, document))

    monkeypatch.setattr(stand_in_carry, "run_step", run)


def test_a_step_whose_reply_was_lost_is_given_at_the_next_end(
    hook: CarryingHook, monkeypatch: pytest.MonkeyPatch
) -> None:
    hook.carries()

    def loses(makes: Callable[[], Any]) -> None:
        makes()
        raise NothingDecidedError("the reply was lost")

    with monkeypatch.context() as lost:
        _replaces_next(lost, loses)
        ended = hook.ends()
    assert (ended.code, ended.out) == (1, "")
    assert "could not carry on: the reply was lost" in ended.err

    run = hook.claimed.run_id
    assert run in hook.ends().reason
    assert len(hook.steps()) == 1


def test_a_hook_killed_after_the_claim_loses_no_step(
    hook: CarryingHook, monkeypatch: pytest.MonkeyPatch
) -> None:
    hook.carries()

    def is_killed(makes: Callable[[], Any]) -> None:
        makes()
        raise KeyboardInterrupt

    with monkeypatch.context() as killed:
        _replaces_next(killed, is_killed)
        with pytest.raises(KeyboardInterrupt):
            hook.ends()

    run = hook.claimed.run_id
    assert run in hook.ends().reason
    assert len(hook.steps()) == 1


def test_a_mandate_stopped_after_the_look_claims_nothing(
    hook: CarryingHook, monkeypatch: pytest.MonkeyPatch
) -> None:
    hook.carries()

    def is_stopped(makes: Callable[[], Any]) -> Any:
        asked = {"mandate": 1}
        carry_stop(hook.store, hook.config, asked, now=hook.now, via=Door.CLI)
        return makes()

    _replaces_next(monkeypatch, is_stopped)

    assert hook.ends().is_silent
    assert hook.mandate().state is MandateState.ENDED
    assert hook.steps() == ()


def test_with_decisions_off_nothing_is_claimed_until_they_are_on(
    hook: CarryingHook,
) -> None:
    hook.carries()
    configure(stand_in_decides=False)
    assert hook.ends().is_silent
    assert hook.steps() == ()
    assert hook.plan.cf_calls("") == []

    configure()
    assert "is the design of 100" in hook.ends().reason


# --- what is handed over -------------------------------------------------------------


def test_what_is_handed_over_after_a_step_is_judged(hook: CarryingHook) -> None:
    hook.carries()
    hook.ends()
    hook.works()
    hook.model_is(Script(verdict=DECIDES))

    reason = hook.ends("A plain list or a tree?").reason

    assert "Take the plain list." in reason
    assert hook.case(1).status.state is CaseState.SETTLED
    # No step is given beside a decision, and the one that is claimed stays.
    [step] = hook.steps()
    assert step.given == 1


def test_a_release_that_an_agent_asks_for_keeps_it_waiting_for_him(
    hook: CarryingHook,
) -> None:
    hook.carries()
    hook.model_is(Script(verdict=LEAVES_IT))

    assert hook.ends("All is merged. Shall I release 0.12?").is_silent
    case = hook.case(1)
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.LEFT_TO_PM,
    )
    assert hook.steps() == ()
    assert hook.ends().is_silent
    assert hook.steps() == ()
    assert hook.mandate().state is MandateState.STANDING

    hook.types("No, not yet.")
    hook.reads_as(NEITHER)
    assert "is the design of 100" in hook.ends().reason


def test_a_judge_that_fails_gives_no_step_either(hook: CarryingHook) -> None:
    hook.carries()
    hook.model_is(Script())

    ended = hook.ends("A plain list or a tree?")

    assert (ended.code, ended.out) == (1, "")
    assert hook.steps() == ()


def test_a_decision_does_not_wait_for_the_reading_of_his_words(
    hook: CarryingHook, tmp_path: Path
) -> None:
    hook.carries()
    hook.types("And use the plain one.")
    says = {"says": "hold", "words": None}
    hook.model_is(Script(verdict=DECIDES, reads=says, reads_hangs=True))

    started = time.monotonic()
    assert "Take the plain list." in hook.ends("A plain list or a tree?").reason
    assert time.monotonic() - started < 30
    assert "And use the plain one." in hook.read_prompt  # it was asked
    running = subprocess.run(
        ["ps", "-axo", "command"], capture_output=True, text=True, check=True
    )
    assert str(tmp_path / "bin") not in running.stdout

    hook.model_is(Script(reads=says))
    hook.works()
    assert hook.ends().is_silent
    assert _holds(hook) is HoldReason.HE_WROTE


# --- the report, and a session with no mandate --------------------------------------


def test_the_session_is_reported_as_working_on_the_step(hook: CarryingHook) -> None:
    hook.carries()
    hook.ends("It is recorded.")
    hook.plan.list_runs(exit_code=1)
    hook.works()
    hook.ends(DONE)

    assert hook.reports.said() == [
        ("working", "Carrying on with 100: design of 100"),
        ("idle", DONE),
    ]


def test_a_session_with_no_mandate_pays_one_call_to_the_hub(
    hook: CarryingHook, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    called: list[str] = []
    really = stand_in_case.run_step

    def counted(step: Any, document: Any) -> Any:
        called.append(step.name)
        return really(step, document)

    monkeypatch.setattr(stand_in_case, "run_step", counted)
    monkeypatch.setattr(stand_in_carry, "run_step", counted)
    hook.types("Implement the slice.")
    hook.works()

    assert hook.ends().is_silent
    assert called == [MANDATE_LOOK.name]
    assert hook.times_asked == 0
    assert hook.plan.cf_calls("") == []
    assert not (tmp_path / "bin" / LIST_ARGV_RECORD_FILE).exists()

    # With a question the case brings the answer, and no call is made for it.
    called.clear()
    hook.model_is(Script(verdict=LEAVES_IT))
    assert hook.ends("Shall I release it?").is_silent
    assert called == ["case_open", "case_settle"]
    assert not (tmp_path / "bin" / LIST_ARGV_RECORD_FILE).exists()
