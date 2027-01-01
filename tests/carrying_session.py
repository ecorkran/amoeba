"""Stands in for a Claude Code session that carries on with an initiative (slice 325,
the Verification Walkthrough). Run as a script in the directory of ``stand_in_turn.py``,
with ``AMOEBA_HOME`` set to a throwaway home; no model is called.

``carrying_session.py SESSION [--steps N] [--bound SECONDS] [OPTION]...`` ends the
session's turn through ``amoeba stand-in``. When it is given a step it runs the command
as it was told, waits for the run to end and ends the turn again, until nothing is
given. It prints a line for each step, with what became of it by the end of the next
turn: ``done``, ``not moved``, or how its run ended when nothing more is known; and
``turn ended``. With ``--steps`` it stops when the run of the N-th step has ended,
before it ends that turn. Every other option is one of ``stand_in_turn.py end``, for the
first end of a turn only.

A run that takes longer than ``--bound`` is an error. However the script ends, a run
that it waits for ends with it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import signal
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from types import FrameType
from typing import Any, Final, NoReturn

from live_environment import process_environment
from looking_claude import Script
from process_containment import contained_popen, stop_processes_naming
from session_turns import Session, end_turn, run_amoeba, told_to_run
from turn_end_options import TurnEnd, add_end_options

from amoeba.operations.names import OperationName
from amoeba.store.mandate_values import StepState

#: What the agent says at the end of each turn. It hands nothing over.
CLOSING: Final = "The run has ended."
BOUND_SECONDS: Final = 300.0
#: How much longer ``sq`` may take than the time it was told to wait.
LATE_SECONDS: Final = 30.0
#: How Squadron's ``outcome`` says that a wait was too short.
TIMED_OUT: Final = "timed_out"
_RUN_ID: Final = re.compile(r"(?:--run-id|--resume) (\S+)")


@dataclass(frozen=True)
class Step:
    """A step of the mandate as ``list mandates`` has it."""

    slice: int
    phase: str
    state: StepState
    run_id: str

    @property
    def name(self) -> str:
        return f"{self.slice} {self.phase}"


def _last_step(session: Session) -> Step | None:
    """The step claimed last for the newest mandate of the session."""
    ran = run_amoeba(session, [OperationName.LIST.cli_name, "mandates", "--all", "-j"])
    found: list[dict[str, Any]] = [
        each
        for each in json.loads(ran.out)["mandates"]
        if each["conversation"] == session.id
    ]
    if not found:
        return None
    step = max(found, key=lambda each: each["mandate"])["step"]
    if step is None:
        return None
    return Step(step["slice"], step["phase"], StepState(step["state"]), step["run_id"])


def _shell(line: str, seconds: float) -> str:
    """What ``line`` printed on stdout; its stderr goes on to ours."""
    process = contained_popen(
        line,
        shell=True,  # noqa: S604 - the session's own shell, as it was told
        stdout=subprocess.PIPE,
        text=True,
        env=process_environment(os.environ),
    )
    out, _ = process.communicate(timeout=seconds)
    return out


def _run_to_its_end(reason: str, bound: float) -> str:
    """Do what the step says; how its run ended."""
    line = told_to_run(reason)
    [run_id] = _RUN_ID.findall(line)
    try:
        _shell(line, LATE_SECONDS)
        wait = ["sq", "runs", "wait", run_id, "--json", "--timeout", f"{bound:g}"]
        outcome = json.loads(_shell(shlex.join(wait), bound + LATE_SECONDS))["outcome"]
        if outcome == TIMED_OUT:
            sys.exit(f"the run {run_id} did not end within {bound:g} s")
    except BaseException:
        # The run is in a process of its own, which nothing else would end.
        stop_processes_naming([run_id])
        raise
    return outcome


def _became(step: Step, ended: str, now: Step | None, *, goes_on: bool) -> str:
    """What became of ``step``, whose run ``ended`` so, once the turn has ended."""
    if now is None or now.run_id != step.run_id:
        # Only a step that is done leads on to another one.
        return "done" if goes_on else f"run {ended}"
    if now.state is StepState.DONE:
        return "done"
    return "not moved" if now.state is StepState.FAILED else f"run {ended}"


def carry(session: Session, how: TurnEnd, steps: int | None, bound: float) -> None:
    """End turns until nothing is given, or ``steps`` runs have ended."""
    last: tuple[Step, str] | None = None
    given = 0
    while True:
        ran, reason = end_turn(session, CLOSING, how)
        if ran.code:
            sys.exit(f"the hook exited {ran.code}: {ran.err.strip()}")
        now = _last_step(session)
        if last is not None:
            became = _became(*last, now, goes_on=reason is not None)
            _say(f"{last[0].name}: {became}")
        if reason is None:
            _say("turn ended")
            return
        if now is None:
            sys.exit(f"this is not the step of a mandate: {reason}")
        ended = _run_to_its_end(reason, bound)
        given += 1
        if given == steps:
            _say(f"{now.name}: run {ended}")
            return
        last = now, ended
        how = TurnEnd(Script(), worked=True, kill_after=None)


def _say(line: str) -> None:
    print(line, flush=True)  # noqa: T201 - this script's output


def _ends(_number: int, _frame: FrameType | None) -> NoReturn:
    sys.exit("stopped")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    parser.add_argument("--steps", type=int)
    parser.add_argument("--bound", type=float, default=BOUND_SECONDS)
    add_end_options(parser)
    given = parser.parse_args()
    # As a Ctrl-C does, so that what runs is ended.
    signal.signal(signal.SIGTERM, _ends)
    session = Session.here(given.session)
    if not Path(session.transcript).exists():
        sys.exit(f"the session {given.session} has said nothing yet")
    carry(session, TurnEnd.of(given), given.steps, given.bound)


if __name__ == "__main__":
    main()
