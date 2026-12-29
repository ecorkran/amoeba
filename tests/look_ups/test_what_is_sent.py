"""Nothing the judge writes goes to the network but a whole number and the name of a
branch the checkout has (slice 322, D4)."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from git_repo import commit_file, git, make_branch, make_repo

from amoeba.look_ups.branches import remote_refs
from amoeba.look_ups.github import ci_runs, github_releases, issue, pull_request
from amoeba.look_ups.models import LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.registry import published
from look_ups.support import (
    Answer,
    Program,
    put_on_path,
    registry_server,
    repo_at,
    sources_of,
)

FIXTURES = Path(__file__).parents[1] / "fixtures"
MARKED = "kumquat"
ORIGIN = "https://github.com/cli/cli.git"

type Asked = Callable[[LookUpSources, LookUpRepo], object]

#: Each look-up that uses the network, given the marked word where it takes text.
TEXTS: dict[str, Asked] = {
    "remote_refs": lambda s, r: remote_refs(s, r, name=MARKED),
    "ci_runs": lambda s, r: ci_runs(s, r, branch=MARKED),
    "github_releases": lambda s, r: github_releases(s, r, version=MARKED),
    "published": lambda s, r: published(s, r, version=MARKED),
}
NUMBERS: dict[str, Asked] = {
    "pull_request": lambda s, r: pull_request(s, r, number=4711),
    "issue": lambda s, r: issue(s, r, number=4711),
}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = make_repo(tmp_path / "repo")
    commit_file(root, "pyproject.toml", '[project]\nname = "requests"\n', "Name it")
    git(root, "remote", "add", "origin", ORIGIN)
    return root


@pytest.fixture
def gh(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Program:
    def printed(name: str) -> str:
        return (FIXTURES / "gh" / name).read_text()

    return put_on_path(
        monkeypatch,
        tmp_path,
        "gh",
        Answer(("run",), printed("runs.json")),
        Answer(("release",), printed("releases.json")),
        Answer(("pr",), printed("pr_merged.json")),
        Answer(("issue",), printed("issue_closed.json")),
    )


@pytest.fixture
def git_calls(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Program:
    """A ``git`` that writes down each call and hands all but ``ls-remote`` on."""
    real = shutil.which("git")
    program = put_on_path(monkeypatch, tmp_path, "git")
    script = tmp_path / "programs" / "git"
    lines = script.read_text().splitlines()
    listing = "a" * 40 + "\trefs/heads/main"
    answers = next(i for i, line in enumerate(lines) if line.startswith("for "))
    lines[answers:] = [
        'if "ls-remote" in sys.argv:',
        f"    print({listing!r})",
        "    sys.exit(0)",
        f"os.execv({real!r}, [{real!r}, *sys.argv[1:]])",
    ]
    script.write_text("\n".join(lines))
    return program


def _sent(name: str, repo: Path, asked: Asked) -> list[str]:
    """Each path and its headers that the registry got."""
    look_at = repo_at(repo)
    with registry_server({}) as registry:
        try:
            asked(sources_of(look_at, registry=registry.address), look_at)
        except NotKnown:
            assert name == "ci_runs"
        return [json.dumps(request) for request in registry.asked]


@pytest.mark.parametrize("name", TEXTS)
def test_no_word_of_the_judge_is_sent(
    repo: Path, gh: Program, git_calls: Program, name: str
) -> None:
    sent = _sent(name, repo, TEXTS[name])

    remote = [call for call in git_calls.calls if "ls-remote" in str(call.get("args"))]
    assert len(sent) + len(gh.calls) + len(remote) == (0 if name == "ci_runs" else 1)
    assert MARKED not in json.dumps([sent, gh.calls, git_calls.calls])


@pytest.mark.parametrize("name", NUMBERS)
def test_a_whole_number_is_sent(repo: Path, gh: Program, name: str) -> None:
    _sent(name, repo, NUMBERS[name])

    assert "4711" in str(gh.calls[0]["args"])


def test_a_branch_the_checkout_has_is_sent(repo: Path, gh: Program) -> None:
    make_branch(repo, MARKED)

    _sent("", repo, TEXTS["ci_runs"])

    assert f"--branch={MARKED}" in str(gh.calls[0]["args"])
