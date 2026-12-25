"""A pause nobody recorded is found by the machine's own report, live (slice 383, 17.3).

A machine with no hub, real ``sq``, ``cf`` and models. The run is started with
``--no-pause-hook``, so nothing records its question. ``amoeba view`` is then the only
``amoeba`` running: the after-step it makes while it serves claims the report that
finds the run. ``amoeba needs-you`` lists it with the command that takes its question
up, and that command turns it into a question.

The run records are pruned by the tier's ``squadron_runs_removed`` too, pass or fail;
this test prunes its own run itself, to assert that nothing of it is left.
"""

from __future__ import annotations

import shutil
import subprocess
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import pytest
from browser.page_support import running_view
from live_run_cleanup import SQ_CALL_TIMEOUT_SECONDS, prune_runs_under
from operations.test_report_bound import report_bound_seconds

from amoeba.config.user_config import load_user_config
from amoeba.upstream.squadron.launch import mint_run_id
from amoeba.upstream.squadron.run_outcome import (
    SQ_EXECUTABLE,
    RunOutcome,
    RunOutcomeDocument,
)
from live.pause.harness import (
    AMOEBA,
    CF_PROJECT_NAME,
    PauseWorld,
    inert_hook,
    result_of,
    run_amoeba,
    start_pause,
    store_rows,
)

UNSETTLED_PIPELINE: Final = Path(__file__).parent / "asks_unsettled_question.yaml"
#: How often the store file is read while the report is waited for.
POLL_SECONDS: Final = 2.0
STORED_RUNS: Final = "SELECT document FROM machine_runs"


@pytest.fixture
def waiting_world(pause_world: PauseWorld) -> Iterator[PauseWorld]:
    """A member whose runs, project and home are gone when the test ends."""
    world = inert_hook(pause_world)
    try:
        yield world
    finally:
        prune_runs_under(world.repo)
        # The Context Forge project lives in this directory only, not in the user's.
        shutil.rmtree(world.environ["CONTEXT_FORGE_DATA_DIR"])
        shutil.rmtree(world.amoeba_home)


def _listed_runs() -> str:
    return subprocess.run(
        [SQ_EXECUTABLE, "runs", "list", "--all", "--json"],
        capture_output=True,
        text=True,
        check=True,
        timeout=SQ_CALL_TIMEOUT_SECONDS,
    ).stdout


def _wait_for_report_of(world: PauseWorld, run_id: str, seconds: float) -> float:
    """Until a stored report names ``run_id``; how long it took. It only reads the
    store file: any ``amoeba`` command would claim the report itself."""
    began = time.monotonic()
    while not any(run_id in str(row[0]) for row in store_rows(world, STORED_RUNS)):
        waited = time.monotonic() - began
        assert waited < seconds, f"no report named {run_id} in {waited:.0f} s"
        time.sleep(POLL_SECONDS)
    return time.monotonic() - began


def _needs_you(world: PauseWorld, run_id: str) -> dict[str, Any]:
    """The one entry of ``needs-you`` for the run."""
    done = run_amoeba(world, "needs-you")
    assert done.returncode == 0, done.stderr
    listed: dict[str, Any] = dict(result_of(done))
    assert listed["outcome"] == "listed", listed
    ours = [
        entry
        for entry in listed["entries"]
        if entry["run"] is not None and entry["run"]["run_id"] == run_id
    ]
    assert len(ours) == 1, listed
    entry: dict[str, Any] = ours[0]
    return entry


def test_a_pause_the_hook_missed_is_found_while_only_the_page_is_open(
    waiting_world: PauseWorld,
) -> None:
    world = waiting_world
    config = load_user_config(world.amoeba_home / "config.yaml")
    longest = config.machine_report_seconds + report_bound_seconds()
    run_id = mint_run_id(datetime.now(UTC))
    started = start_pause(world, run_id, opt_out=True, pipeline=UNSETTLED_PIPELINE)
    assert isinstance(started.poll, RunOutcomeDocument), started.sq_output
    assert started.poll.outcome is RunOutcome.PAUSED, started.sq_output

    with running_view(str(AMOEBA), world.environ):
        took = _wait_for_report_of(world, run_id, longest)
        print(f"LIVE: the report named the run {took:.0f} s after the page opened")

    found = _needs_you(world, run_id)
    assert found["kind"] == "paused_run", found
    assert found["member"]["name"] == CF_PROJECT_NAME, found
    (command,) = found["commands"]
    assert command.endswith(f"amoeba handle-pause {run_id}"), found
    assert command.startswith("cd "), found

    handled = run_amoeba(world, "handle-pause", run_id)
    assert result_of(handled)["outcome"] == "waiting_on_pm", handled.stdout
    question = _needs_you(world, run_id)
    assert question["kind"] == "question", question
    assert question["text"], question
    assert question["commands"][0].startswith(f"amoeba answer {run_id} "), question

    assert run_id in prune_runs_under(world.repo)
    assert run_id not in _listed_runs()
