"""What waits on the PM for the page's browser tests (slice 383).

``beta`` has a checkout whose ``sq`` lists two paused runs: one asked a question, which
is on record, and one stopped on a ``BLOCKED:`` line, from the recorded listing and its
captured run file. Its ``sq`` records what it is asked to resume.
"""

from __future__ import annotations

import dataclasses
import json
import shutil
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any, Final

from fake_sq import (
    BLOCKED_RUN_FILE,
    LIST_MIXED,
    PAUSED_AGENT_QUESTION,
    RUNS_LIST_FIXTURES,
    SQUADRON_FIXTURES,
    FakeListing,
    FakeSq,
    recorded_document,
    write_fake_sq,
)
from hub_clients import BIN_DIRECTORY
from hub_fixture import FIRST, SECOND, FixtureHub
from report_hold import let_reports_be_due_in
from store.decision_support import LINT, seed_programs
from store.question_support import NOW, waiting_question
from store.seed import insert_checkout

from amoeba.store.models import QuestionKey
from amoeba.store.questions import insert_question
from amoeba.store.store import Store

ASKING_RUN: Final = "run-20261224-asks"
BLOCKED_RUN: Final = "run-20261105-p6-7dc230a3"
_ASKING: Final = recorded_document(PAUSED_AGENT_QUESTION, ASKING_RUN)
_CHECKPOINT: Final[Any] = _ASKING["checkpoint"]
QUESTION_KEY: Final = QuestionKey(ASKING_RUN, str(_CHECKPOINT["paused_at"]))
QUESTION: Final = waiting_question(QUESTION_KEY).question
#: Longer than one command and its report take, on a loaded machine.
STARTED_WITHIN_SECONDS: Final = 60.0


def _listing(directory: Path) -> str:
    """``sq runs list --json`` on beta: both runs, started in ``directory``."""
    text = (RUNS_LIST_FIXTURES / LIST_MIXED).read_text(encoding="utf-8")
    (blocked,) = [run for run in json.loads(text) if run["run_id"] == BLOCKED_RUN]
    asking = {
        key: _ASKING[key] for key in ("run_id", "pipeline", "status", "checkpoint")
    }
    where = {"working_directory": str(directory)}
    return json.dumps([{**asking, **where}, {**blocked, **where}])


def seed_waiting_runs(hub: FixtureHub) -> FakeSq:
    """Both runs paused on beta and the question on record, the hub serving; returns
    beta's ``sq``. Nothing has reported the runs yet."""
    beta = hub.clients[SECOND]
    repo = beta.clone("lint", None, LINT)
    sq = write_fake_sq(
        beta.home / BIN_DIRECTORY,
        waits={ASKING_RUN: PAUSED_AGENT_QUESTION},
        run_exit_code=0,
        run_stderr="",
        runs_list=FakeListing(stdout=_listing(repo), stderr="", exit_code=0),
    )
    # A client's HOME is its own home, so this is its Squadron runs directory.
    runs = beta.home / ".config" / "squadron" / "runs"
    runs.mkdir(parents=True)
    shutil.copy(SQUADRON_FIXTURES / BLOCKED_RUN_FILE, runs / f"{BLOCKED_RUN}.json")
    hub.stop()
    hub.seed(seed_programs, FIRST)
    hub.seed(lambda store: _seed_question(store, repo), SECOND)
    hub.start()
    return sq


def _seed_question(store: Store, repo: Path) -> None:
    asked = waiting_question(QUESTION_KEY, member_id=LINT)
    with store.write() as transaction:
        insert_checkout(
            transaction, member_id=LINT, cf_project_id=LINT, path=str(repo), now=NOW
        )
        question = dataclasses.replace(asked, checkout=str(repo))
        assert insert_question(transaction, question, now=NOW)


def report_runs(hub: FixtureHub, machine: str = SECOND) -> None:
    """``machine``'s report is due, one command there claims it, and it is stored."""
    before = _reported_at(hub, machine)
    let_reports_be_due_in(hub.layout.store_path)
    call_from(hub, machine)
    wait_for(lambda: _reported_at(hub, machine) != before, "the report is stored")


def call_from(hub: FixtureHub, machine: str) -> None:
    """Any command on ``machine``: its after-step claims what waits for it."""
    done = hub.clients[machine].run("decisions")
    assert done.code == 0, done.err


def wait_for(happened: Callable[[], bool], what: str) -> None:
    deadline = time.monotonic() + STARTED_WITHIN_SECONDS
    while not happened():
        assert time.monotonic() < deadline, f"never: {what}"
        time.sleep(0.1)


def stored(hub: FixtureHub, query: str, *values: str) -> list[tuple[Any, ...]]:
    """Rows of the serving hub's store file."""
    with closing(sqlite3.connect(hub.layout.store_path, timeout=10)) as raw:
        return raw.execute(query, values).fetchall()


def _reported_at(hub: FixtureHub, machine: str) -> object:
    query = (
        "SELECT reported_at FROM machine_runs JOIN machines "
        "ON machines.machine_id = machine_runs.machine_id WHERE machines.name = ?"
    )
    return stored(hub, query, machine)
