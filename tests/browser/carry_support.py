"""A checkout with a plan for the page's browser tests, and the turns of a session in it
that end after the first (slice 325)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Final

from cf_stub import PLAN_DIR_ENV, write_cf_stub
from hub_clients import BIN_DIRECTORY
from process_containment import contained_popen

from amoeba.store.case_values import CaseNeeds
from browser.agent_support import SoloMachine

TURN_SCRIPT: Final = Path(__file__).parents[1] / "stand_in_turn.py"
INITIATIVE: Final = 100
#: The slices of its plan. Nothing is written of either.
SLICES: Final = (100, 101)
#: Both hooks' reads and calls, on a loaded machine.
TURN_ENDS_SECONDS: Final = 60.0
#: The options for ``agent``: it was given work, and ends its turn with nothing to ask.
#: Its hook has then reported, so that the page knows that it can be given steps.
HOOKED: Final = (
    *("--say", "Tidy the docs.", "--end", "The docs are tidy."),
    *("--reply", "for_pm", "--needs", CaseNeeds.NOTHING),
)
#: ``cf`` of a home: who the project is, as before, and its plan from ``plan_stub``.
_CF_SCRIPT: Final = """#!/bin/sh
case "$1" in get) exec "{project_stub}" "$@" ;; esac
{variable}="{plan}" exec "{plan_stub}" "$@"
"""


def give_it_a_plan(solo: SoloMachine) -> None:
    """The ``cf`` of ``solo`` answers a plan of two slices too."""
    home = Path(solo.environment["HOME"])
    plan = home / "plan"
    plan.mkdir()
    entries = [
        {
            "index": number,
            "name": f"Slice {number}",
            "isChecked": False,
            "designFile": None,
            "status": "not_started",
        }
        for number in SLICES
    ]
    (plan / f"slices-{INITIATIVE}.json").write_text(
        json.dumps({"entries": entries}), encoding="utf-8"
    )
    cf = home / BIN_DIRECTORY / "cf"
    project_stub = cf.rename(cf.with_name("cf-project"))
    plan_stub = write_cf_stub(home / "plan-bin") / "cf"
    cf.write_text(
        _CF_SCRIPT.format(
            project_stub=project_stub,
            variable=PLAN_DIR_ENV,
            plan=plan,
            plan_stub=plan_stub,
        ),
        encoding="utf-8",
    )
    cf.chmod(0o755)


def end_a_turn(solo: SoloMachine, name: str, message: str) -> str:
    """The session ``name``, which runs, ends a turn on ``message``; what its hook
    printed. No model is asked: the turn fails if one is."""
    child = contained_popen(
        [sys.executable, str(TURN_SCRIPT), "end", name, message],
        cwd=solo.checkout,
        env=solo.environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        out, err = child.communicate(timeout=TURN_ENDS_SECONDS)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    assert child.returncode == 0, err
    return out
