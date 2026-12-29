"""The look-ups on commits, branches, tags and ``origin``, on real repos with a bare one
as the remote (slice 322, D2 to D4)."""

from __future__ import annotations

import socket
from pathlib import Path

import pytest
from git_repo import (
    commit_file,
    detach_head,
    git,
    head_of,
    make_branch,
    make_repo,
    merge_branch,
    switch,
)

from amoeba.look_ups import programs
from amoeba.look_ups.branches import git_branches, remote_refs
from amoeba.look_ups.history import git_commit, git_history, git_tags
from amoeba.look_ups.models import Found, NotKnown, NotValid
from look_ups.support import repo_at, sources_of, why_unknown

DAY = "2026-12-27T10:00:00+00:00"
SHOWN_DAY = "2026-12-27"
PASSWORD = "kumquat-password"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """``main`` with a tag and a merged branch, and a branch that is not merged."""
    root = make_repo(tmp_path / "repo")
    make_branch(root, "done")
    commit_file(root, "docs/done.md", "done\n", "Finish the [guide]", date=DAY)
    switch(root, "main")
    merge_branch(root, "done")
    git(root, "tag", "-a", "v0.9.0", "-m", "0.9.0", env={"GIT_COMMITTER_DATE": DAY})
    make_branch(root, "open-work")
    commit_file(root, "b.md", "b\n", "Start more", date=DAY)
    switch(root, "main")
    return root


def with_origin(root: Path) -> Path:
    """The repo with a bare one as ``origin``, which has all of its refs."""
    bare = root.parent / "origin.git"
    git(root.parent, "init", "-q", "--bare", str(bare))
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "--all")
    git(root, "push", "-q", "origin", "--tags")
    return bare


def history(
    root: Path,
    branch: str | None = None,
    path: str | None = None,
    text: str | None = None,
) -> Found:
    asked = repo_at(root)
    return git_history(sources_of(asked), asked, branch=branch, path=path, text=text)


def commit(root: Path, name: str) -> Found:
    asked = repo_at(root)
    return git_commit(sources_of(asked), asked, commit=name)


def branches(root: Path) -> Found:
    asked = repo_at(root)
    return git_branches(sources_of(asked), asked)


def tags(root: Path, version: str | None = None) -> Found:
    asked = repo_at(root)
    return git_tags(sources_of(asked), asked, version=version)


def remote(root: Path, name: str) -> Found:
    asked = repo_at(root)
    return remote_refs(sources_of(asked), asked, name=name)


# --- git_history ------------------------------------------------------------------


def test_history_gives_hash_date_and_title(repo: Path) -> None:
    head = head_of(repo)

    found = history(repo)

    first, *lines = found.text.split("\n")
    assert first == "3 commits on what is checked out:"
    assert lines[0].startswith(head[:10])
    assert any(line.endswith(f"{SHOWN_DAY} Finish the [guide]") for line in lines)
    assert found.fact.startswith("3 commits on what is checked out that match; ")
    assert "guide" not in found.fact


def test_history_of_a_branch_a_path_and_a_text(repo: Path) -> None:
    assert "Start more" in history(repo, branch="open-work").text
    assert "Start more" not in history(repo, branch="v0.9.0").text
    assert history(repo, path="docs").text.count("\n") == 1
    assert history(repo, path=str(repo / "docs/done.md")).text.count("\n") == 1
    assert history(repo, text="THE [G").text.count("\n") == 1


def test_history_finds_nothing(repo: Path) -> None:
    found = history(repo, text="release")

    assert found.known
    assert found.text == "No commit on what is checked out matches."


def test_more_commits_than_are_given_are_said_to_be_there(tmp_path: Path) -> None:
    root = make_repo(tmp_path / "repo")
    for number in range(20):
        git(root, "commit", "-q", "--allow-empty", "-m", f"Change {number}")

    lines = history(root).text.split("\n")

    assert lines[0] == "The newest 20 on what is checked out:"
    assert lines[-1] == "There are older ones that match."
    assert len(lines) == 22


@pytest.mark.parametrize("name", ["open", "--all", "-x", "HEAD~1", "main..open-work"])
def test_a_branch_that_is_not_there_is_not_given_to_git(repo: Path, name: str) -> None:
    found = history(repo, branch=name)

    assert found.known
    assert found.text.startswith(f"There is no branch or tag {name}.")
    assert ("Near it: open-work." in found.text) == (name == "open")


def test_history_that_cannot_be_told(repo: Path) -> None:
    with pytest.raises(NotKnown):
        history(repo, path="../other")
    with pytest.raises(NotValid):
        history(repo, text="two\nlines")


def test_a_repo_with_no_commit(tmp_path: Path) -> None:
    root = tmp_path / "new"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")

    assert history(root).text == "The repo has no commit yet."
    assert tags(root).text == "The repo has no tag."
    found = branches(root)
    assert found.known
    assert found.text == (
        "main is checked out. Every file is committed.\n"
        "There is no branch with a commit."
    )


# --- git_commit -------------------------------------------------------------------


def test_a_commit_has_its_message_files_and_branches(repo: Path) -> None:
    named = git(repo, "rev-parse", "done").stdout.strip()

    found = commit(repo, named[:8].upper())

    start, _, held = found.fact.partition("; ")
    assert start == f"{named[:10]} of {SHOWN_DAY} changed 1 file"
    assert held in {
        f"the main branch main holds it, it is on {others}, it is in v0.9.0"
        for others in ("done, open-work", "open-work, done")
    }
    assert "Finish the [guide]\nThe files:\nA docs/done.md" in found.text


def test_a_commit_that_main_does_not_hold(repo: Path) -> None:
    named = git(repo, "rev-parse", "open-work").stdout.strip()

    assert commit(repo, named).fact.endswith(
        "the main branch main does not hold it, it is on open-work"
    )


def test_a_merge_changed_what_it_brought(repo: Path) -> None:
    assert "A docs/done.md" in commit(repo, head_of(repo)).text


def test_a_commit_that_is_not_there_or_is_a_branch(repo: Path) -> None:
    git(repo, "branch", "abcd")
    for name in ("abcdef0123", "abcd", "f" * 40):
        found = commit(repo, name)
        assert found.known
        assert found.text == f"{name} names no commit of this repo, or more than one."
    for name in ("main", "HEAD", "--all", "abc"):
        with pytest.raises(NotValid):
            commit(repo, name)


# --- git_branches -----------------------------------------------------------------


def test_branches_say_what_main_holds(repo: Path) -> None:
    found = branches(repo)

    assert found.fact == (
        "main is checked out, every file is committed; main does not hold open-work"
    )
    lines = found.text.split("\n")
    assert any(
        line.startswith("main at") and "the main branch" in line for line in lines
    )
    assert any(
        line.startswith("done at") and line.endswith(", held by main") for line in lines
    )
    assert any(
        line.startswith("open-work at") and line.endswith("not held by main")
        for line in lines
    )


def test_uncommitted_files_are_named(repo: Path) -> None:
    (repo / "README.md").write_text("changed\n")
    (repo / "new file.md").write_text("new\n")

    found = branches(repo)

    assert "2 files not committed: README.md, new file.md." in found.text
    assert "2 files not committed" in found.fact


def test_a_detached_checkout_and_no_main_branch(repo: Path) -> None:
    head = head_of(repo)
    detach_head(repo)
    git(repo, "branch", "-m", "main", "trunk")

    found = branches(repo)

    assert found.fact == (
        f"no branch is checked out, but {head[:10]}, every file is committed; "
        "which branch is the main one is not known"
    )
    assert "held by" not in found.text


def test_a_copy_of_a_remote_branch_is_given_when_it_differs(repo: Path) -> None:
    with_origin(repo)
    assert "origin/" not in branches(repo).text
    switch(repo, "open-work")
    commit_file(repo, "c.md", "c\n", "Not pushed")

    text = branches(repo).text

    assert "as they were last fetched:\norigin/open-work at" in text
    assert "origin/main" not in text


def test_branches_that_cannot_be_read(repo: Path) -> None:
    (repo / ".git" / "HEAD").write_text("nonsense\n")
    with pytest.raises(NotKnown) as caught:
        branches(repo)
    assert why_unknown(caught) == "git could not read the repo"


# --- git_tags ---------------------------------------------------------------------


@pytest.mark.parametrize("version", ["0.9.0", "v0.9.0", " V0.9.0 "])
def test_a_tag_names_a_version_with_or_without_its_v(repo: Path, version: str) -> None:
    found = tags(repo, version)

    assert found.text == f"v0.9.0, tagged {SHOWN_DAY} at {head_of(repo)[:10]}"
    assert found.fact == found.text


def test_near_versions_are_named_and_neither_is_said_to_be_it(repo: Path) -> None:
    git(repo, "tag", "v0.90.0")

    found = tags(repo, "0.9")

    assert found.known
    assert found.text.startswith("No tag names 0.9; the newest is v0.90.0, at ")
    near = found.text.partition("Near it, and not the same: ")[2]
    assert sorted(near.rstrip(".").split(", ")) == ["v0.9.0", "v0.90.0"]
    assert found.fact.startswith("no tag names it; the newest is v0.90.0")


def test_the_newest_tags(repo: Path) -> None:
    for number in range(20):
        git(repo, "tag", f"nightly-{number}")

    lines = tags(repo).text.split("\n")

    assert len(lines) == 21
    assert lines[-1] == "and 1 older ones"


# --- remote_refs ------------------------------------------------------------------


def test_origin_has_a_branch_and_a_tag(repo: Path) -> None:
    with_origin(repo)
    head = head_of(repo)[:10]

    assert remote(repo, "main").text == f"branch main at {head}, the same as here"
    assert remote(repo, "origin/main").text == remote(repo, "main").text
    found = remote(repo, "0.9.0")
    assert found.text == f"tag v0.9.0 at {head}, the same as here"
    assert found.fact == f"origin has {found.text}"


def test_a_tag_and_a_branch_that_were_not_pushed(repo: Path) -> None:
    with_origin(repo)
    pushed = head_of(repo)[:10]
    commit_file(repo, "c.md", "c\n", "Not pushed")
    git(repo, "tag", "v0.9.1")

    assert "v0.9.1" in tags(repo, "0.9.1").text
    found = remote(repo, "0.9.1")
    assert found.known
    assert found.text.startswith("`origin` has no branch or tag 0.9.1 now.")
    assert remote(repo, "main").text == (
        f"branch main at {pushed}; here it is at {head_of(repo)[:10]}"
    )


def test_a_remote_branch_that_is_not_here(repo: Path) -> None:
    with_origin(repo)
    git(repo, "branch", "-D", "open-work")
    assert remote(repo, "open-work").text.endswith("which this checkout does not have")


def test_no_origin_is_unknown(repo: Path) -> None:
    with pytest.raises(NotKnown) as caught:
        remote(repo, "main")
    assert why_unknown(caught) == "the repo has no `origin`"


def test_a_remote_that_refuses_is_unknown_and_its_password_is_not_told(
    repo: Path,
) -> None:
    address = f"http://user:{PASSWORD}@127.0.0.1:9/nothing.git"
    git(repo, "remote", "add", "origin", address)

    with pytest.raises(NotKnown) as caught:
        remote(repo, "main")

    assert why_unknown(caught) == "`origin` could not be read"
    assert caught.value.__cause__ is None


def test_a_password_in_the_address_of_a_remote_that_answers(repo: Path) -> None:
    bare = with_origin(repo)
    address = f"https://user:{PASSWORD}@example.invalid/repo.git"
    git(repo, "remote", "set-url", "origin", address)
    git(repo, "config", f"url.{bare}.insteadOf", address)

    found = remote(repo, "main")

    assert found.text.endswith("the same as here")
    assert PASSWORD not in found.text + found.fact


def test_a_remote_that_does_not_answer_is_unknown(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(programs, "PROGRAM_SECONDS", 1.0)
    with socket.create_server(("127.0.0.1", 0)) as silent:
        port = silent.getsockname()[1]
        git(repo, "remote", "add", "origin", f"http://127.0.0.1:{port}/repo.git")
        with pytest.raises(NotKnown) as caught:
            remote(repo, "main")
    assert why_unknown(caught) == "`origin` could not be read"


# --- sources of the past ----------------------------------------------------------


def test_a_past_repo_says_what_is_not_known_and_nothing_of_today(repo: Path) -> None:
    with_origin(repo)
    (repo / "README.md").write_text("changed\n")
    asked = repo_at(repo)
    unknown = "A branch or tag deleted since then is not known."
    then = sources_of(asked, live=False, not_known=(unknown,))

    answers = [
        git_history(then, asked),
        git_history(then, asked, branch="gone"),
        git_commit(then, asked, commit=head_of(repo)),
        git_tags(then, asked, version="7"),
        git_branches(then, asked),
    ]

    assert all(answer.text.startswith(f"{unknown}\n\n") for answer in answers)
    assert "checked out" not in answers[-1].text + answers[-1].fact
    assert "committed" not in answers[-1].text + answers[-1].fact
    with pytest.raises(NotKnown) as caught:
        remote_refs(then, asked, name="main")
    assert why_unknown(caught) == "this cannot be looked up as it stood then"
