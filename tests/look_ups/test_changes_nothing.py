"""No look-up changes the repo it looks at (slice 322, D3)."""

from __future__ import annotations

import hashlib
import os
import stat
from collections.abc import Callable
from pathlib import Path

import pytest
from git_repo import commit_file, git, head_of, make_branch, make_repo, switch

from amoeba.look_ups.branches import git_branches, remote_refs
from amoeba.look_ups.files import list_files, read_file, search_files
from amoeba.look_ups.history import git_commit, git_history, git_tags
from amoeba.look_ups.models import Found, LookUpName, LookUpRepo, LookUpSources
from look_ups.support import repo_at, sources_of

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
}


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


@pytest.mark.parametrize("name", LOOK_UPS)
def test_a_look_up_changes_nothing(repo: Path, mark: Path, name: LookUpName) -> None:
    asked = repo_at(repo)
    before = _all_of(repo)
    mark.unlink(missing_ok=True)

    found = LOOK_UPS[name](sources_of(asked), asked)

    assert found.text
    assert _all_of(repo) == before
    assert not mark.exists()
