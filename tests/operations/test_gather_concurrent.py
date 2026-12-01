"""``status``'s gather runs its calls at the same time, in a fixed order, and stops
cleanly when one it needs fails (slice 269, D7)."""

from __future__ import annotations

import subprocess
import threading
import time
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path

import pytest

from amoeba.client.errors import HubRefusedError
from amoeba.operations.deps import Deps
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.here_document import HereCaller
from amoeba.operations.run_gather import (
    GATHER_WORKERS,
    MachineGather,
    gather_machine_runs,
)
from amoeba.operations.runs_document import LookupKind
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.upstream.context_forge.project_of import CF_GET_TIMEOUT_SECONDS
from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem
from amoeba.wire.protocol import RefusalCode
from operations.status_support import (
    CfAnswer,
    FakeCf,
    in_directory,
    recorded_run,
    status_deps,
)

RUNNING = "run-20261111-p6-fe470d63"
HERE_ID = "cf-here"
#: Long enough for a loaded machine; reached only when the awaited call never starts.
WAIT_SECONDS = 5.0
#: How long a call still running when the gather raises goes on for.
STILL_RUNNING_SECONDS = 0.1

type Listing = list[ListedRun] | RunListProblem
type Cf = Callable[..., subprocess.CompletedProcess[str]]


class _OpenRuns:
    """The ``open_runs`` step: counts its calls and the threads that made them."""

    def __init__(self) -> None:
        self.threads: list[threading.Thread] = []

    def __call__(self) -> OpenRunsReply:
        self.threads.append(threading.current_thread())
        return OpenRunsReply(run_ids=(), answering_run_ids=(), prune_after_days=30)


def _directory(tmp_path: Path, name: str) -> Path:
    path = tmp_path / name
    path.mkdir()
    return path


def _run_in(directory: Path, run_id: str = RUNNING) -> ListedRun:
    return replace(in_directory(recorded_run(RUNNING), directory), run_id=run_id)


def _deps(tmp_path: Path, cf: Cf, listing: Callable[[], Listing]) -> Deps:
    return replace(status_deps(tmp_path, cf=cf, runs=[]), list_runs=listing)


def _gather(tmp_path: Path, here: Path, cf: Cf, listing: Listing) -> MachineGather:
    deps = _deps(tmp_path, cf, lambda: listing)
    return gather_machine_runs(here, deps, _OpenRuns())


def test_the_working_directory_lookup_and_the_listing_run_at_the_same_time(
    tmp_path: Path,
) -> None:
    here = _directory(tmp_path, "here")
    answers = FakeCf({here: HERE_ID})
    listing_started = threading.Event()

    def cf(argv: Sequence[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert listing_started.wait(WAIT_SECONDS), "the listing was not running"
        return answers(argv, **kwargs)

    def listing() -> Listing:
        listing_started.set()
        return []

    gathered = gather_machine_runs(here, _deps(tmp_path, cf, listing), _OpenRuns())

    assert gathered.here == HereCaller(project_id=HERE_ID)


def test_open_runs_is_asked_once_on_the_calling_thread(tmp_path: Path) -> None:
    here = _directory(tmp_path, "here")
    open_runs = _OpenRuns()
    deps = _deps(tmp_path, FakeCf({here: HERE_ID}), lambda: [])

    gather_machine_runs(here, deps, open_runs)

    assert open_runs.threads == [threading.current_thread()]


def test_a_run_in_the_working_directory_uses_its_answer(tmp_path: Path) -> None:
    here = _directory(tmp_path, "here")
    cf = FakeCf({here: HERE_ID})

    gathered = _gather(tmp_path, here, cf, [_run_in(here)])

    assert cf.calls == [here]
    (run,) = gathered.runs.open_runs
    assert (run.lookup.kind, run.lookup.project_id) == (LookupKind.PROJECT, HERE_ID)


def test_each_failed_lookup_is_recorded_while_the_others_answer(
    tmp_path: Path,
) -> None:
    here, fails, slow, fine = (
        _directory(tmp_path, name) for name in ("here", "fails", "slow", "fine")
    )
    cf = FakeCf(
        {
            here: HERE_ID,
            fails: CfAnswer.FAILS,
            slow: CfAnswer.TIMES_OUT,
            fine: "cf-fine",
        }
    )
    listing = [_run_in(d, f"run-{d.name}") for d in (fails, slow, fine)]

    gathered = _gather(tmp_path, here, cf, listing)

    found = {run.run_id: run.lookup for run in gathered.runs.open_runs}
    assert found["run-fine"].project_id == "cf-fine"
    assert found["run-fails"].kind is found["run-slow"].kind is LookupKind.FAILED
    assert (found["run-fails"].detail or "").startswith("`cf get --json` exited ")
    assert found["run-slow"].detail == (
        f"`cf get --json` timed out after {CF_GET_TIMEOUT_SECONDS}s"
    )


def test_more_directories_than_workers_are_all_looked_up(tmp_path: Path) -> None:
    here = _directory(tmp_path, "here")
    directories = [
        _directory(tmp_path, f"run-{number}") for number in range(GATHER_WORKERS + 1)
    ]
    cf = FakeCf({here: HERE_ID, **{d: f"cf-{d.name}" for d in directories}})

    gathered = _gather(tmp_path, here, cf, [_run_in(d, d.name) for d in directories])

    assert sorted(cf.calls) == sorted([here, *directories])
    assert [run.lookup.project_id for run in gathered.runs.open_runs] == [
        f"cf-{d.name}" for d in directories
    ]


def test_a_failed_working_directory_lookup_asks_nothing_more(tmp_path: Path) -> None:
    here, other = _directory(tmp_path, "here"), _directory(tmp_path, "other")
    cf = FakeCf({here: CfAnswer.FAILS, other: "cf-other"})
    open_runs = _OpenRuns()
    listed = threading.Event()

    def listing() -> Listing:
        time.sleep(STILL_RUNNING_SECONDS)
        listed.set()
        return [_run_in(other)]

    with pytest.raises(ContextForgeError):
        gather_machine_runs(here, _deps(tmp_path, cf, listing), open_runs)

    assert listed.is_set(), "the gather waits for the listing that was running"
    assert open_runs.threads == []
    assert cf.calls == [here]


def test_a_refused_open_runs_raises_once_the_listing_ends(tmp_path: Path) -> None:
    here, other = _directory(tmp_path, "here"), _directory(tmp_path, "other")
    cf = FakeCf({here: HERE_ID, other: "cf-other"})
    refused, listed = threading.Event(), threading.Event()

    def open_runs() -> OpenRunsReply:
        refused.set()
        raise HubRefusedError("no", RefusalCode.DOOR_VERSION)

    def listing() -> Listing:
        assert refused.wait(WAIT_SECONDS), "open_runs waits for the listing"
        time.sleep(STILL_RUNNING_SECONDS)
        listed.set()
        return [_run_in(other)]

    with pytest.raises(HubRefusedError):
        gather_machine_runs(here, _deps(tmp_path, cf, listing), open_runs)

    assert listed.is_set()
    assert cf.calls == [here]


def test_a_listing_that_fails_looks_up_no_run_directory(tmp_path: Path) -> None:
    here = _directory(tmp_path, "here")
    cf = FakeCf({here: HERE_ID})

    gathered = _gather(tmp_path, here, cf, RunListProblem("`sq` was not found on PATH"))

    assert gathered.runs.listing_problem == "`sq` was not found on PATH"
    assert gathered.here == HereCaller(project_id=HERE_ID)
    assert cf.calls == [here]
