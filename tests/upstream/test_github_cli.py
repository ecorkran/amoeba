"""What ``gh`` printed, by recordings of a public repo (slice 322, D4)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest

from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.github_cli import GhProblem, GitHubRepo, NoSuchNumber

GH = Path(__file__).parents[1] / "fixtures" / "gh"


def _repo(
    *, out: str = "", err: str = "", code: int = 0, seen: dict[str, Any] | None = None
) -> GitHubRepo:
    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if seen is not None:
            seen.update(kwargs, argv=argv)
        printed = (GH / f"{out}.json").read_text() if out else ""
        said = (GH / f"{err}.err").read_text() if err else ""
        return subprocess.CompletedProcess(argv, code, printed, said)

    return GitHubRepo("cli", "cli", run, 5.0)


def _fails(error: Exception) -> CfRun:
    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise error

    return run


def test_a_pull_request_is_read() -> None:
    read = _repo(out="pr_merged").pull_request(15431)

    assert not isinstance(read, NoSuchNumber | GhProblem)
    assert (read.number, read.state, read.base) == (15431, "MERGED", "trunk")
    assert read.merged_at == "2026-12-23T17:24:31Z"
    assert read.checks is not None
    assert {check.result for check in read.checks} >= {"SUCCESS", "SKIPPED"}


def test_the_newest_pull_requests_are_read() -> None:
    read = _repo(out="pr_list").pull_requests(10)

    assert not isinstance(read, GhProblem)
    assert len(read) == 10
    assert {one.state for one in read} >= {"OPEN", "CLOSED"}


def test_an_issue_and_a_pull_request_shown_as_one_are_told_apart() -> None:
    read = _repo(out="issue_closed").issue(15390)
    other = _repo(out="issue_is_a_pr").issue(15431)

    assert not isinstance(read, NoSuchNumber | GhProblem)
    assert not isinstance(other, NoSuchNumber | GhProblem)
    assert (read.state, read.reason) == ("CLOSED", "COMPLETED")
    assert read.body.startswith("### Describe the bug")
    assert (read.is_pull_request, other.is_pull_request) == (False, True)


def test_runs_and_releases_are_read() -> None:
    runs = _repo(out="runs").runs(10, None)
    none = _repo(out="runs_branch_none").runs(10, "x")
    releases = _repo(out="releases").releases()

    assert not isinstance(runs, GhProblem)
    assert not isinstance(releases, GhProblem)
    assert (runs[0].status, runs[0].conclusion) == ("completed", "success")
    assert none == ()
    assert (len(releases), releases[0].tag) == (100, "v2.108.0")


def test_a_number_that_is_not_there_is_an_answer() -> None:
    assert _repo(err="pr_gone", code=1).pull_request(9) == NoSuchNumber()
    assert _repo(err="issue_gone", code=1).issue(9) == NoSuchNumber()


@pytest.mark.parametrize(
    ("err", "code", "problem"),
    [
        ("repo_gone", 1, GhProblem.NOT_READ),
        ("issue_repo_gone", 1, GhProblem.NOT_READ),
        ("refused", 1, GhProblem.NOT_SIGNED_IN),
        ("not_signed_in", 4, GhProblem.NOT_SIGNED_IN),
    ],
)
def test_a_failure_is_one_of_the_fixed_texts(
    err: str, code: int, problem: GhProblem
) -> None:
    repo = _repo(err=err, code=code)

    assert repo.pull_request(1) is problem
    assert repo.issue(1) is problem
    assert repo.releases() is problem


@pytest.mark.parametrize(
    ("error", "problem"),
    [
        (FileNotFoundError("gh"), GhProblem.MISSING),
        (subprocess.TimeoutExpired(["gh"], 5.0), GhProblem.TOO_LONG),
        (PermissionError("gh"), GhProblem.NOT_READ),
        (UnicodeDecodeError("utf-8", b"\xff", 0, 1, "bad"), GhProblem.NOT_READ),
    ],
)
def test_a_program_that_does_not_answer(error: Exception, problem: GhProblem) -> None:
    assert GitHubRepo("cli", "cli", _fails(error), 5.0).releases() is problem


def test_output_of_another_shape_is_a_failure() -> None:
    assert _repo(out="releases").pull_request(1) is GhProblem.NOT_READ
    assert _repo().pull_request(1) is GhProblem.NOT_READ


def test_gh_is_told_the_repo_and_asks_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GH_REPO", "other/repo")
    monkeypatch.setenv("GH_HOST", "github.example.invalid")
    seen: dict[str, Any] = {}

    _repo(out="runs", seen=seen).runs(3, "main")

    assert "--repo=github.com/cli/cli" in seen["argv"]
    assert "--branch=main" in seen["argv"]
    assert seen["stdin"] == subprocess.DEVNULL
    assert seen["env"]["GH_PROMPT_DISABLED"] == "1"
    assert "GH_REPO" not in seen["env"]
    assert "GH_HOST" not in seen["env"]


def test_a_branch_that_reads_as_an_option_is_refused() -> None:
    with pytest.raises(ValueError, match="--web"):
        _repo().runs(3, "--web")
