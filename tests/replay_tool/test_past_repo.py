"""A repo as it stood at a past time, from real repositories (slice 321, D4)."""

from __future__ import annotations

import shutil
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from git_repo import commit_file, git, head_of, make_branch, switch

from replay import git_calls
from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.past_repo import CommitGone, file_at, open_past_repo, repo_then
from replay.records import LeftOut, RepoThen

from .invented import AT, the_set

BEFORE = AT - timedelta(days=1)
AFTER = AT + timedelta(days=1)


def _dated(when: datetime) -> dict[str, str]:
    text = when.isoformat()
    return {"GIT_COMMITTER_DATE": text, "GIT_AUTHOR_DATE": text}


def _at(repo: Path, when: datetime, *arguments: str) -> None:
    """Run git with its clock at ``when``: a reflog's time is the committer's."""
    git(repo, *arguments, env=_dated(when))


def _commit(repo: Path, when: datetime, text: str) -> str:
    return commit_file(repo, "CLAUDE.md", text, f"say {text}", date=when.isoformat())


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repo with one commit a day before ``AT``."""
    path = tmp_path / "home" / "repo"
    path.mkdir(parents=True)
    _at(path, BEFORE, "init", "-q", "-b", "main")
    _commit(path, BEFORE, "then")
    return path


@pytest.fixture
def files() -> SetFiles:
    files = the_set()
    files.root.mkdir(parents=True)
    return files


def _then(directory: Path, when: datetime = AT) -> RepoThen:
    found = repo_then(directory, when)
    assert isinstance(found, RepoThen)
    return found


def _unknown(found: RepoThen) -> str:
    return " ".join(found.unknown)


def test_what_came_later_is_not_in_the_past_repo(repo: Path, files: SetFiles) -> None:
    first = head_of(repo)
    _at(repo, BEFORE, "tag", "-a", "v1", "-m", "one")
    _at(repo, BEFORE, "branch", "old")
    _commit(repo, AFTER, "later")
    _at(repo, AFTER, "tag", "-a", "v2", "-m", "two")
    _at(repo, AFTER, "branch", "new")

    found = _then(repo)
    with open_past_repo(files, found) as past:
        assert (past / "CLAUDE.md").read_text() == "then"
        assert git(past, "log", "--all", "--format=%H").stdout.split() == [first]
        assert git(past, "tag").stdout.split() == ["v1"]
        branches = git(past, "for-each-ref", "--format=%(refname)", "refs/heads")
        assert branches.stdout.split() == ["refs/heads/main", "refs/heads/old"]
        assert git(past, "branch", "--show-current").stdout == ""

    assert not past.exists()
    assert (found.commit, found.main_ref) == (first, "refs/heads/main")
    assert found.recent_commits == (f"{BEFORE:%Y-%m-%d} say then",)
    # What was made later is known not to have been there, so it is not named.
    assert "new" not in _unknown(found)


def test_a_file_as_a_commit_had_it(repo: Path) -> None:
    (repo / "AGENTS.md").symlink_to("CLAUDE.md")
    (repo / "outside.md").symlink_to("/etc/hosts")
    git(repo, "add", "-A")
    _at(repo, BEFORE, "commit", "-q", "-m", "links")
    _commit(repo, AFTER, "later")
    found = _then(repo)

    def read(path: Path) -> str | None:
        return file_at(found, found.commit, path)

    assert read(repo / "CLAUDE.md") == "then"
    assert read(repo / "AGENTS.md") == "then"
    assert read(repo / "outside.md") is None
    assert read(repo / "missing.md") is None
    assert read(repo.parent / "CLAUDE.md") is None


def test_a_worktrees_own_reflog_says_what_it_had(repo: Path, tmp_path: Path) -> None:
    linked = tmp_path / "linked"
    _at(repo, BEFORE, "worktree", "add", "-q", "-b", "side", str(linked))
    side = _commit(linked, BEFORE + timedelta(hours=1), "side")
    _commit(repo, BEFORE + timedelta(hours=2), "main moved")

    found = _then(linked)

    assert (found.commit, found.checkout) == (side, str(linked.resolve()))
    assert found.git_directory == str((repo / ".git").resolve())
    assert found.refs["refs/heads/main"] == head_of(repo)


def test_a_reflog_that_begins_later_gives_no_commit(repo: Path) -> None:
    assert repo_then(repo, BEFORE - timedelta(days=1)) is LeftOut.REPO_GONE


def test_a_branch_whose_reflog_was_cut_is_unknown(repo: Path) -> None:
    make_branch(repo, "side")
    _commit(repo, AFTER, "later")
    reflog = repo / ".git" / "logs" / "refs" / "heads" / "side"
    reflog.write_text(reflog.read_text().splitlines(keepends=True)[-1])
    switch(repo, "main")

    found = _then(repo)

    assert "refs/heads/side" not in found.refs
    assert "refs/heads/side" in _unknown(found)


def test_an_undated_tag_is_unknown_and_not_there(repo: Path) -> None:
    git(repo, "tag", "light")
    _commit(repo, AFTER, "later")
    git(repo, "tag", "light-and-later")

    found = _then(repo)

    assert not [name for name in found.refs if name.startswith("refs/tags/")]
    assert "refs/tags/light." in _unknown(found)
    assert "light-and-later" not in _unknown(found)


def test_the_remotes_head_names_the_main_branch(repo: Path, tmp_path: Path) -> None:
    _at(repo, BEFORE, "branch", "-m", "main", "trunk")
    clone = tmp_path / "clone"
    _at(tmp_path, BEFORE, "clone", "-q", str(repo), str(clone))

    assert _then(clone).main_ref == "refs/heads/trunk"


def test_no_main_branch(repo: Path) -> None:
    _at(repo, BEFORE, "branch", "-m", "main", "trunk")

    found = _then(repo)

    assert found.main_ref is None
    assert "main branch" in _unknown(found)


def test_no_repo_a_directory_that_is_gone_and_a_worktree_without_its_repo(
    repo: Path, tmp_path: Path
) -> None:
    linked = tmp_path / "linked"
    _at(repo, BEFORE, "worktree", "add", "-q", "-b", "side", str(linked))
    shutil.rmtree(repo)

    assert repo_then(tmp_path, AT) is None
    assert repo_then(repo, AT) is LeftOut.DIRECTORY_GONE
    assert repo_then(linked, AT) is LeftOut.REPO_GONE


def _linked(repo: Path, tmp_path: Path) -> Path:
    linked = tmp_path / "linked"
    _at(repo, BEFORE, "worktree", "add", "-q", "-b", "side", str(linked))
    return linked


def _git_that_says(said: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    program = tmp_path / "bin" / "git"
    program.parent.mkdir()
    program.write_text(f"#!/bin/sh\necho '{said}' >&2\nexit 128\n")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(program.parent), prepend=":")


@pytest.mark.parametrize(
    "said",
    [
        pytest.param("fatal: not a git repository: (null)", id="git 2.50"),
        pytest.param(
            "fatal: gitfile does not point to a valid repository: linked/.git",
            id="git 2.56",
        ),
    ],
)
def test_a_repo_that_is_gone_is_not_told_by_gits_words(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, said: str
) -> None:
    linked = _linked(repo, tmp_path)
    _git_that_says(said, tmp_path, monkeypatch)

    # The same words of a repo that is there are a failure, to be tried again.
    with pytest.raises(GitFailed, match="exited 128"):
        repo_then(linked, AT)

    shutil.rmtree(repo)
    assert repo_then(linked, AT) is LeftOut.REPO_GONE


def test_a_relative_git_directory_is_found_from_the_checkout(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    linked = _linked(repo, tmp_path)
    own = Path((linked / ".git").read_text().removeprefix("gitdir:").strip())
    relative = own.resolve().relative_to(linked.resolve(), walk_up=True)
    (linked / ".git").write_text(f"gitdir: {relative}\n")
    _git_that_says("fatal: broken", tmp_path, monkeypatch)

    with pytest.raises(GitFailed):
        repo_then(linked, AT)

    shutil.rmtree(repo)
    assert repo_then(linked, AT) is LeftOut.REPO_GONE


def test_a_repo_that_cannot_be_looked_at_is_not_called_gone(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    linked = _linked(repo, tmp_path)
    _git_that_says("fatal: broken", tmp_path, monkeypatch)

    repo.parent.chmod(0)
    try:
        with pytest.raises(GitFailed):
            repo_then(linked, AT)
    finally:
        repo.parent.chmod(0o755)

    (linked / ".git").write_text("no pointer\n")
    with pytest.raises(GitFailed):
        repo_then(linked, AT)


def test_a_commit_that_is_gone(repo: Path, files: SetFiles) -> None:
    found = _then(repo)
    shutil.rmtree(repo / ".git" / "objects")
    (repo / ".git" / "objects").mkdir()

    with pytest.raises(CommitGone), open_past_repo(files, found):
        pass
    assert repo_then(repo, AT) is LeftOut.REPO_GONE
    assert list(files.work.iterdir()) == []


def test_git_that_fails_or_takes_too_long(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    program = tmp_path / "bin" / "git"
    program.parent.mkdir()
    program.write_text("#!/bin/sh\necho broken >&2\nexit 3\n")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(program.parent), prepend=":")

    with pytest.raises(GitFailed, match="exited 3: broken"):
        repo_then(repo, AT)

    program.write_text("#!/bin/sh\nexec sleep 60\n")
    monkeypatch.setattr(git_calls, "GIT_SECONDS", 1)
    with pytest.raises(GitFailed, match="more than 1 seconds"):
        repo_then(repo, AT)


def test_the_users_hooks_do_not_run_and_the_real_repo_stays_the_same(
    repo: Path, files: SetFiles, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home, ran = tmp_path / "home", tmp_path / "ran"
    hook = home / "hooks" / "post-checkout"
    hook.parent.mkdir()
    hook.write_text(f"#!/bin/sh\ntouch {ran}\n")
    hook.chmod(0o755)
    shutil.copy(hook, repo / ".git" / "hooks" / "post-checkout")
    (home / ".gitconfig").write_text(f"[core]\n\thooksPath = {hook.parent}\n")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / ".gitconfig"))

    def contents() -> dict[str, bytes]:
        paths = (path for path in repo.rglob("*") if path.is_file())
        return {str(path): path.read_bytes() for path in paths}

    before = contents()
    with open_past_repo(files, _then(repo)) as past:
        (past / "CLAUDE.md").write_text("changed there")

    assert contents() == before
    assert not ran.exists()
