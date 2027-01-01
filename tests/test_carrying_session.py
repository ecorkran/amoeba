"""``carrying_session.py``, which the walkthrough of slice 325 carries plans through
with: three slices from the first design to the last merge, through the real hook and
the real commands, with the stubs of ``cf``, ``sq`` and ``claude``."""

from __future__ import annotations

import os
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest
from cf_stub import PLAN_DIR_ENV, PROJECT_ENV, STUB_NAME
from cf_stub_gates import CONFIG_ENV
from cli.cli_support import write_config
from cli.stand_in_support import cases
from live_environment import process_environment
from moving_sq import NO_MOVE_FILE, runs_in, write_moving_sq
from operations.message_support import RECIPIENT, seed_message_members
from operations.plan_rig import PlanRig
from process_containment import contained_popen

from amoeba.config.home import state_layout
from amoeba.operations.local_store import open_state_store
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_values import HoldReason, MandateEnd
from amoeba.store.mandates import get_mandate

TESTS = Path(__file__).parent
#: Well past what nine steps take, so that one that hangs fails the test.
LIMIT_SECONDS = 180
ENDS_SECONDS = 20
SLICES = ["100", "101", "102"]
PHASES = ["design", "tasks", "build"]
PIPELINES = {"design": "P4", "tasks": "P5", "build": "P6"}
BY_SLICE = [f"{number} {phase}" for number in SLICES for phase in PHASES]
BY_PHASE = [f"{number} {phase}" for phase in PHASES for number in SLICES]


class Plays:
    """The scripts in the checkout with the plan."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.plan = PlanRig(tmp_path, monkeypatch)
        for number in SLICES:
            self.plan.slice(int(number))
        self.programs = tmp_path / "bin"
        self._cf_with_its_environment()
        self.moves()
        write_config()
        with open_state_store(state_layout()) as store, store.write() as transaction:
            seed_message_members(transaction)
            transaction.execute(
                "UPDATE checkouts SET path = ? WHERE member_id = ?",
                (str(self.plan.repo), RECIPIENT),
            )

    def _cf_with_its_environment(self) -> None:
        """The scripts pass on no variable that is only for tests."""
        real = self.programs / "cf-stub"
        (self.programs / STUB_NAME).rename(real)
        given = {
            PLAN_DIR_ENV: str(self.plan.plan_dir),
            PROJECT_ENV: RECIPIENT,
            CONFIG_ENV: os.environ[CONFIG_ENV],
        }
        words = shlex.join([f"{name}={value}" for name, value in given.items()])
        program = self.programs / STUB_NAME
        program.write_text(f'#!/bin/sh\nexec env {words} {shlex.quote(str(real))} "$@"')
        program.chmod(0o755)

    def moves(self, *, hangs: bool = False) -> None:
        write_moving_sq(self.programs, self.plan.plan_dir, self.plan.repo, hangs=hangs)

    def start(self, script: str, *arguments: str) -> subprocess.Popen[str]:
        return contained_popen(
            [sys.executable, str(TESTS / script), *arguments],
            cwd=self.plan.repo,
            env=process_environment(os.environ, AMOEBA_HOME=os.environ["AMOEBA_HOME"]),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def run(self, script: str, *arguments: str) -> list[str]:
        process = self.start(script, *arguments)
        out, err = process.communicate(timeout=LIMIT_SECONDS)
        assert process.returncode == 0, err
        return out.splitlines()

    def ordered(self, order: str, *arguments: str) -> None:
        """He says it, and the session records it."""
        assert self.run("stand_in_turn.py", "say", "one", "Do it.") == ["exit 0"]
        given = self.run(
            "stand_in_turn.py",
            *("carry", "one", "100", "--said", "1", "--order", order),
            *("--reads-order", order, *arguments),
        )
        assert given[-2:] == ["exit 0", "model asked: 1"], given

    def carry(self, *arguments: str) -> list[str]:
        return self.run("carrying_session.py", "one", *arguments)

    def started(self) -> list[tuple[str, str]]:
        """The pipeline and the slice of each run, as they were started."""
        runs = runs_in(self.plan.plan_dir)
        return [(run["pipeline"], run["params"]["slice"]) for run in runs]


@pytest.fixture
def plays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Plays:
    return Plays(tmp_path, monkeypatch)


def _as_started(steps: list[str]) -> list[tuple[str, str]]:
    return [(PIPELINES[step.split()[1]], step.split()[0]) for step in steps]


def _mandate() -> Mandate:
    with open_state_store(state_layout()) as store, store.read() as transaction:
        found = get_mandate(transaction, 1)
    assert found is not None
    return found


@pytest.mark.parametrize(
    ("order", "steps"), [("slices", BY_SLICE), ("phases", BY_PHASE)]
)
def test_a_plan_is_carried_through_with_one_instruction(
    plays: Plays, order: str, steps: list[str]
) -> None:
    plays.ordered(order)

    printed = plays.carry()

    assert printed == [*(f"{step}: done" for step in steps), "turn ended"]
    assert plays.started() == _as_started(steps)
    assert _mandate().end_reason is MandateEnd.FINISHED
    assert cases() == []


def test_it_stops_before_a_slice_and_before_a_phase(plays: Plays) -> None:
    stops = ("--stop", "101:build", "--stop", "102")
    plays.ordered("slices", *stops)

    printed = plays.carry()

    done = BY_SLICE[: BY_SLICE.index("101 build")]
    assert printed == [*(f"{step}: done" for step in done), "turn ended"]
    assert _mandate().hold_reason is HoldReason.STOP
    assert len(cases()) == 1

    assert plays.run("stand_in_turn.py", "say", "one", "Go on.") == ["exit 0"]
    assert plays.carry("--reads", "go_on") == ["101 build: done", "turn ended"]
    assert plays.started() == _as_started([*done, "101 build"])
    assert _mandate().hold_reason is HoldReason.STOP
    assert len(cases()) == 2


def test_a_step_that_moves_nothing_is_said_and_steps_can_be_counted(
    plays: Plays,
) -> None:
    (plays.plan.plan_dir / NO_MOVE_FILE).write_text("100")
    plays.ordered("slices")

    assert plays.carry("--steps", "1") == ["100 design: run completed"]
    assert plays.carry() == ["turn ended"]
    assert _mandate().hold_reason is HoldReason.NOT_MOVED

    assert plays.run("stand_in_turn.py", "say", "one", "Once more.") == ["exit 0"]
    printed = plays.carry("--reads", "go_on")
    assert printed == ["100 design: not moved", "turn ended"]


@pytest.mark.parametrize(
    ("bound", "says"), [("1", "did not end within 1 s"), ("60", "stopped")]
)
def test_a_run_that_does_not_end_is_ended_with_the_script(
    plays: Plays, bound: str, says: str
) -> None:
    """Its time is over, or the script is stopped."""
    plays.moves(hangs=True)
    plays.ordered("slices")
    script = plays.start("carrying_session.py", "one", "--bound", bound)
    ends = time.monotonic() + LIMIT_SECONDS
    while not (runs := runs_in(plays.plan.plan_dir)):
        assert time.monotonic() < ends
        time.sleep(0.1)
    [run] = runs
    if says == "stopped":
        script.send_signal(signal.SIGTERM)
    _, err = script.communicate(timeout=ENDS_SECONDS)

    assert script.returncode == 1
    assert err.strip().endswith(says)
    listed = subprocess.run(
        ["ps", "-axo", "command"], capture_output=True, text=True, check=True
    )
    assert run["run_id"] not in listed.stdout
