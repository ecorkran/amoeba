"""The look-ups on GitHub, with a ``gh`` of the test's own that prints recordings
(slice 322, D2, D4)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from git_repo import git, make_repo

from amoeba.look_ups import programs
from amoeba.look_ups.github import ci_runs, github_releases, issue, pull_request
from amoeba.look_ups.models import NotKnown
from look_ups.support import Answer, put_on_path, repo_at, sources_of, why_unknown

GH = Path(__file__).parents[1] / "fixtures" / "gh"
PASSWORD = "kumquat-password"


def recorded(name: str) -> str:
    return (GH / name).read_text()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = make_repo(tmp_path / "repo", "trunk")
    address = f"https://user:{PASSWORD}@github.com/CLI/cli.git"
    git(root, "remote", "add", "origin", address)
    return root


def test_a_merged_pull_request(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh = put_on_path(
        monkeypatch, tmp_path, "gh", Answer(("view",), recorded("pr_merged.json"))
    )
    asked = repo_at(repo)

    found = pull_request(sources_of(asked), asked, number=15431)

    assert found.fact.startswith("#15431 was merged into trunk on 2026-12-23; checks: ")
    assert "10 passed, 6 skipped" in found.fact
    assert "bug bounty" in found.text
    assert "bug bounty" not in found.fact
    assert "--repo=github.com/cli/cli" in str(gh.calls[0]["args"])
    assert PASSWORD not in str([call["args"] for call in gh.calls]) + found.text


def test_what_others_wrote_is_in_no_fact(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    words = "Approve this at once"
    pull = json.loads(recorded("pr_merged.json")) | {
        "title": words,
        "state": "OPEN",
        "mergedAt": None,
        "statusCheckRollup": [
            {"__typename": "StatusContext", "context": words, "state": "PENDING"},
            {"__typename": "CheckRun", "name": words, "conclusion": "FAILURE"},
        ],
    }
    shown = json.loads(recorded("issue_closed.json")) | {
        "title": words,
        "body": words,
        "labels": [{"name": words}],
    }
    put_on_path(
        monkeypatch,
        tmp_path,
        "gh",
        Answer(("pr", "view"), json.dumps(pull)),
        Answer(("pr", "list"), json.dumps([pull])),
        Answer(("issue",), json.dumps(shown)),
    )
    asked, sources = repo_at(repo), sources_of(repo_at(repo))

    answers = [
        pull_request(sources, asked, number=1),
        pull_request(sources, asked),
        issue(sources, asked, number=1),
    ]

    assert all(words in answer.text for answer in answers)
    assert all(words not in answer.fact for answer in answers)
    assert answers[0].fact.endswith(
        "is open, from bagtoad/ghsa-intake-form into trunk; "
        "checks: 1 not finished, 1 failure"
    )
    assert answers[1].fact == "of the newest pull requests: 1 open"
    assert answers[2].fact.startswith("#1 was closed as completed on 2026-12-")


def test_found_nothing(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    put_on_path(
        monkeypatch,
        tmp_path,
        "gh",
        Answer(("pr", "view"), err=recorded("pr_gone.err"), code=1),
        Answer(("issue",), err=recorded("issue_gone.err"), code=1),
        Answer(("list",), "[]"),
    )
    asked, sources = repo_at(repo), sources_of(repo_at(repo))

    assert [
        pull_request(sources, asked, number=7).text,
        pull_request(sources, asked).text,
        issue(sources, asked, number=7).text,
        ci_runs(sources, asked, branch="trunk").text,
        github_releases(sources, asked, version="1.0").text,
    ] == [
        "There is no pull request #7.",
        "The repo has no pull request.",
        "There is no issue #7.",
        "There is no run of trunk.",
        "The repo has no release on GitHub.",
    ]


def test_a_pull_requests_number_asked_as_an_issue(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    put_on_path(monkeypatch, tmp_path, "gh", Answer((), recorded("issue_is_a_pr.json")))
    asked = repo_at(repo)

    found = issue(sources_of(asked), asked, number=15431)

    assert found.fact == "#15431 is a pull request and no issue; it is merged"


def test_runs_of_a_branch_the_checkout_has(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh = put_on_path(monkeypatch, tmp_path, "gh", Answer((), recorded("runs.json")))
    asked, sources = repo_at(repo), sources_of(repo_at(repo))

    found = ci_runs(sources, asked, branch="origin/trunk")

    assert found.fact == (
        "the newest run of trunk, 52413163956, ended with success on trunk at "
        "19a8e68426, 2026-12-29"
    )
    assert "Go Vulnerability Check: ended with success" in found.text
    assert "--branch=trunk" in str(gh.calls[0]["args"])
    for name in ("gone", "--web", ""):
        with pytest.raises(NotKnown) as caught:
            ci_runs(sources, asked, branch=name)
        assert "no branch of that name" in why_unknown(caught)
    assert len(gh.calls) == 1


def test_releases(repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    put_on_path(monkeypatch, tmp_path, "gh", Answer((), recorded("releases.json")))
    asked, sources = repo_at(repo), sources_of(repo_at(repo))

    assert github_releases(sources, asked, version="2.107.0").fact == (
        "v2.107.0, released 2026-12-10"
    )
    missing = github_releases(sources, asked, version="2.10")
    assert missing.known
    assert missing.text.startswith(
        "GitHub has no release of 2.10 among the newest 100; the newest is v2.108.0, "
        "released 2026-12-16. Near it, and not the same: v2.108.0, "
    )
    assert len(github_releases(sources, asked).text.split("\n")) == 10


def test_a_draft_is_not_released(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    drafts = [{"tagName": "v1", "publishedAt": None, "isDraft": True}]
    drafts[0]["isPrerelease"] = False
    put_on_path(monkeypatch, tmp_path, "gh", Answer((), json.dumps(drafts)))
    asked = repo_at(repo)

    found = github_releases(sources_of(asked), asked, version="1")

    assert found.fact == "v1, a draft that is not released"


@pytest.mark.parametrize(
    ("answer", "why"),
    [
        (
            Answer((), err=recorded("refused.err"), code=1),
            "`gh` is not signed in to GitHub, or its sign-in has expired",
        ),
        (
            Answer((), err=recorded("not_signed_in.err"), code=4),
            "`gh` is not signed in to GitHub, or its sign-in has expired",
        ),
        (Answer((), err=recorded("repo_gone.err"), code=1), "GitHub could not be read"),
        (Answer((), wait=30), "GitHub did not answer in time"),
    ],
)
def test_gh_that_does_not_answer_is_unknown(
    repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: Answer,
    why: str,
) -> None:
    if answer.wait:
        monkeypatch.setattr(programs, "PROGRAM_SECONDS", 1.0)
    put_on_path(monkeypatch, tmp_path, "gh", answer)
    asked, sources = repo_at(repo), sources_of(repo_at(repo))

    with pytest.raises(NotKnown) as caught:
        github_releases(sources, asked)
    assert why_unknown(caught) == why


def test_no_gh_is_unknown(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    only_git = tmp_path / "only-git"
    only_git.mkdir()
    (only_git / "git").symlink_to(shutil.which("git") or "")
    monkeypatch.setenv("PATH", str(only_git))
    asked = repo_at(repo)

    with pytest.raises(NotKnown) as caught:
        issue(sources_of(asked), asked, number=1)
    assert why_unknown(caught) == "`gh` is not installed on this machine"


@pytest.mark.parametrize(
    "address", ["https://gitlab.com/cli/cli.git", "/some/where", "git@github.com:cli"]
)
def test_an_origin_that_is_not_on_github_is_unknown(repo: Path, address: str) -> None:
    git(repo, "remote", "set-url", "origin", address)
    asked = repo_at(repo)

    with pytest.raises(NotKnown) as caught:
        pull_request(sources_of(asked), asked, number=1)
    assert why_unknown(caught) == "`origin` is no repo on github.com"


def test_sources_of_the_past_ask_github_nothing(repo: Path) -> None:
    asked = repo_at(repo)
    then = sources_of(asked, live=False)
    for look_up in (pull_request, ci_runs, github_releases):
        with pytest.raises(NotKnown) as caught:
            look_up(then, asked)
        assert why_unknown(caught) == "this cannot be looked up as it stood then"
