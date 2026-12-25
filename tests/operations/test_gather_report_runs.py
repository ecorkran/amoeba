"""The gather for a machine's own report (slice 383, D6): no caller's project, and the
hub is asked for the open runs while the listing runs."""

from __future__ import annotations

import subprocess
import threading
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path

from amoeba.operations.deps import Deps
from amoeba.operations.run_gather import gather_report_runs
from amoeba.operations.runs_document import LookupKind, RunsDocument
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem
from operations.status_support import FakeCf, in_directory, recorded_run, status_deps

RUNNING = "run-20261111-p6-fe470d63"
#: Long enough for a loaded machine; reached only when the awaited call never starts.
WAIT_SECONDS = 5.0


def _reply(*run_ids: str) -> OpenRunsReply:
    return OpenRunsReply(run_ids=run_ids, answering_run_ids=(), prune_after_days=30)


def _deps(
    tmp_path: Path,
    listing: Callable[[], list[ListedRun] | RunListProblem],
    cf: Callable[..., subprocess.CompletedProcess[str]] | None = None,
) -> Deps:
    return replace(
        status_deps(tmp_path, cf=cf or FakeCf({}), runs=[]), list_runs=listing
    )


def test_open_runs_is_asked_on_this_thread_while_the_listing_is_running(
    tmp_path: Path,
) -> None:
    asked = threading.Event()
    threads: list[threading.Thread] = []

    def listing() -> list[ListedRun]:
        assert asked.wait(WAIT_SECONDS), "open_runs waited for the listing"
        return []

    def open_runs() -> OpenRunsReply:
        threads.append(threading.current_thread())
        asked.set()
        return _reply()

    assert gather_report_runs(_deps(tmp_path, listing), open_runs) == RunsDocument()
    assert threads == [threading.current_thread()]


def test_a_listing_problem_is_the_whole_document(tmp_path: Path) -> None:
    deps = _deps(tmp_path, lambda: RunListProblem("`sq` was not found on PATH"))

    runs = gather_report_runs(deps, lambda: _reply("gone-run"))

    assert runs == RunsDocument(listing_problem="`sq` was not found on PATH")


def test_only_the_runs_directories_are_looked_up(tmp_path: Path) -> None:
    forge = tmp_path / "forge"
    forge.mkdir()
    asked: list[object] = []
    answers = FakeCf({forge: "cf-forge"})

    def cf(argv: Sequence[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        asked.append(kwargs["cwd"])
        return answers(argv, **kwargs)

    listed = in_directory(recorded_run(RUNNING), forge)
    runs = gather_report_runs(
        _deps(tmp_path, lambda: [listed], cf), lambda: _reply(RUNNING, "gone-run")
    )

    assert asked == [forge]
    (run,) = runs.open_runs
    assert (run.lookup.kind, run.lookup.project_id) == (LookupKind.PROJECT, "cf-forge")
    assert runs.absent_runs == ("gone-run",)
