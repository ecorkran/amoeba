"""A live test removes the Squadron run records it left behind (issue #51).

The live tier hands the real ``HOME`` to ``sq``, so every run it starts is recorded
in the real run folder. These cases stub the listing and the prune call, so they run
with no ``sq`` and no spend.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import live_run_cleanup
import pytest
from live_run_cleanup import RunCleanupError, prune_runs_under, runs_under

from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem
from amoeba.upstream.squadron.run_outcome import SQ_EXECUTABLE


def _run(run_id: str, directory: Path | None) -> ListedRun:
    return ListedRun(run_id, "asks_question", "paused", directory, None)


def _stub(
    monkeypatch: pytest.MonkeyPatch,
    listing: list[ListedRun] | RunListProblem,
    exit_code: int = 0,
) -> list[list[str]]:
    """Stub the listing and record each stop and prune command."""
    commands: list[list[str]] = []

    def stop_processes_naming(markers: list[str]) -> list[int]:
        commands.append(["stop", *markers])
        return []

    def list_runs(*, timeout_seconds: float) -> list[ListedRun] | RunListProblem:
        return listing

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        commands.append(command)
        return subprocess.CompletedProcess(command, exit_code, "", "prune said no")

    monkeypatch.setattr(live_run_cleanup, "list_runs", list_runs)
    monkeypatch.setattr(
        live_run_cleanup, "stop_processes_naming", stop_processes_naming
    )
    monkeypatch.setattr(live_run_cleanup.subprocess, "run", run)
    return commands


def test_only_runs_started_under_the_directory_are_chosen(tmp_path: Path) -> None:
    ours = tmp_path / "test_one0" / "member"
    listing = [
        _run("ours", ours),
        _run("ours-at-root", tmp_path),
        _run("real", Path("/Users/someone/repos/project")),
        _run("sibling", tmp_path.parent / (tmp_path.name + "-other")),
        _run("old-no-directory", None),
    ]
    assert runs_under(tmp_path, listing) == ["ours", "ours-at-root"]


def test_a_directory_that_is_gone_or_a_symlink_spelling_still_matches(
    tmp_path: Path,
) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real)
    listing = [_run("through-link", link / "gone" / "member")]
    assert runs_under(real, listing) == ["through-link"]


def test_the_chosen_runs_are_stopped_then_pruned_by_id(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    listing = [_run("a", tmp_path / "x"), _run("real", Path("/elsewhere"))]
    commands = _stub(monkeypatch, listing)
    assert prune_runs_under(tmp_path) == ["a"]
    assert commands == [
        ["stop", "a"],
        [SQ_EXECUTABLE, "runs", "prune", "a", "--yes"],
    ]


def test_nothing_to_prune_runs_no_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    commands = _stub(monkeypatch, [_run("real", Path("/elsewhere"))])
    assert prune_runs_under(tmp_path) == []
    assert commands == []


def test_a_listing_that_cannot_be_read_is_an_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _stub(monkeypatch, RunListProblem("`sq` was not found on PATH"))
    with pytest.raises(RunCleanupError, match="not found on PATH"):
        prune_runs_under(tmp_path)


def test_a_prune_that_fails_is_an_error_quoting_its_output(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _stub(monkeypatch, [_run("a", tmp_path)], exit_code=1)
    with pytest.raises(RunCleanupError, match="prune said no"):
        prune_runs_under(tmp_path)
