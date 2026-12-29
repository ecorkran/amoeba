"""No look-up changes the repo it looks at (slice 322, D3)."""

from __future__ import annotations

import hashlib
import os
import stat
from collections.abc import Callable
from pathlib import Path

import pytest
from cli.stand_in_support import configure
from git_repo import commit_file, git, head_of, make_branch, make_repo, switch

from amoeba.look_ups.branches import git_branches, remote_refs
from amoeba.look_ups.files import list_files, read_file, search_files
from amoeba.look_ups.github import ci_runs, github_releases, issue, pull_request
from amoeba.look_ups.history import git_commit, git_history, git_tags
from amoeba.look_ups.models import Found, LookUpName, LookUpRepo, LookUpSources
from amoeba.look_ups.plan import plan
from amoeba.look_ups.record import RecordPart, amoeba_record
from amoeba.look_ups.registry import published
from amoeba.look_ups.runs import runs
from look_ups.support import Answer, put_on_path, registry_server, repo_at, sources_of

FIXTURES = Path(__file__).parents[1] / "fixtures"

type Asked = Callable[[LookUpSources, LookUpRepo], Found]

LOOK_UPS: dict[LookUpName, Asked] = {
    LookUpName.READ_FILE: lambda s, r: read_file(s, r, path="README.md"),
    LookUpName.SEARCH_FILES: lambda s, r: search_files(s, r, text="e"),
    LookUpName.LIST_FILES: list_files,
    LookUpName.GIT_HISTORY: git_history,
    LookUpName.GIT_COMMIT: lambda s, r: git_commit(
        s, r, commit=head_of(Path(r.place or ""))
    ),
    LookUpName.GIT_BRANCHES: git_branches,
    LookUpName.GIT_TAGS: git_tags,
    LookUpName.REMOTE_REFS: lambda s, r: remote_refs(s, r, name="main"),
    LookUpName.PULL_REQUEST: pull_request,
    LookUpName.ISSUE: lambda s, r: issue(s, r, number=1),
    LookUpName.CI_RUNS: ci_runs,
    LookUpName.GITHUB_RELEASES: github_releases,
    LookUpName.PUBLISHED: published,
    LookUpName.PLAN: plan,
    LookUpName.RUNS: lambda s, r: runs(s, r, slice_number=1),
    LookUpName.AMOEBA_RECORD: lambda s, r: amoeba_record(
        s, r, what=RecordPart.SESSIONS
    ),
}


def test_every_look_up_is_here() -> None:
    assert set(LOOK_UPS) == set(LookUpName)


def _all_of(directory: Path) -> dict[str, tuple[int, int, str]]:
    """Each file below, its mode, the time it was written and what it holds."""
    held: dict[str, tuple[int, int, str]] = {}
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            facts = path.stat()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            name = str(path.relative_to(directory))
            held[name] = (facts.st_mode, facts.st_mtime_ns, digest)
        else:
            held[f"{path.relative_to(directory)}/"] = (path.lstat().st_mode, 0, "")
    return held


@pytest.fixture
def mark(tmp_path: Path) -> Path:
    return tmp_path / "mark"


@pytest.fixture
def repo(tmp_path: Path, mark: Path) -> Path:
    """A repo in which an ordinary ``git status`` writes the index and starts a
    program: a changed file, a stale index and ``core.fsmonitor``."""
    root = make_repo(tmp_path / "repo")
    commit_file(root, "kept.md", "kept\n", "Keep")
    review = "project-documents/user/reviews/1-review.code.a.md"
    commit_file(root, review, "a review\n", "Review it")
    commit_file(root, "pyproject.toml", '[project]\nname = "requests"\n', "Name it")
    git(root, "tag", "v1.0.0")
    make_branch(root, "work")
    commit_file(root, "work.md", "work\n", "Work")
    switch(root, "main")
    bare = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "main")
    (root / "README.md").write_text("changed\n")
    os.utime(root / "kept.md", (1_000_000_000, 1_000_000_000))
    monitor = tmp_path / "monitor"
    monitor.write_text(f"#!/bin/sh\necho ran >> '{mark}'\nexit 1\n")
    monitor.chmod(monitor.stat().st_mode | stat.S_IXUSR)
    git(root, "config", "core.fsmonitor", str(monitor))
    return root


def test_an_ordinary_status_would_change_this_repo(repo: Path, mark: Path) -> None:
    before = _all_of(repo)

    git(repo, "status")

    assert _all_of(repo) != before
    assert mark.exists()


#: They need an ``origin`` on GitHub, which their ``gh`` answers for.
ON_GITHUB = {
    LookUpName.PULL_REQUEST: "pr_list.json",
    LookUpName.ISSUE: "issue_closed.json",
    LookUpName.CI_RUNS: "runs.json",
    LookUpName.GITHUB_RELEASES: "releases.json",
}


@pytest.mark.parametrize("name", LOOK_UPS)
def test_a_look_up_changes_nothing(
    repo: Path,
    mark: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: LookUpName,
) -> None:
    if name in ON_GITHUB:
        printed = (FIXTURES / "gh" / ON_GITHUB[name]).read_text()
        put_on_path(monkeypatch, tmp_path, "gh", Answer((), printed))
        git(repo, "remote", "set-url", "origin", "https://github.com/cli/cli.git")
    if name is LookUpName.PLAN:
        printed = (FIXTURES / "cf" / "list_initiatives_a.json").read_text()
        put_on_path(monkeypatch, tmp_path, "cf", Answer((), printed))
    if name is LookUpName.RUNS:
        printed = (FIXTURES / "squadron" / "review_show.json").read_text()
        put_on_path(monkeypatch, tmp_path, "sq", Answer((), printed))
    configure()
    asked = repo_at(repo)
    reply = (FIXTURES / "registries" / "pypi_requests.json").read_bytes()
    before = _all_of(repo)
    mark.unlink(missing_ok=True)

    with registry_server({"/pypi/requests/json": (200, reply)}) as registry:
        found = LOOK_UPS[name](sources_of(asked, registry=registry.address), asked)

    assert found.text
    assert found.known
    assert _all_of(repo) == before
    assert not mark.exists()
