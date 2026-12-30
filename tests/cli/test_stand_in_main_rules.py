"""The rules that a check is shown: as committed on the main branch (slice 323, D5)."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from typing import Any, cast

import pytest
from git_repo import commit_file, git, head_of, make_branch, make_repo, switch

from amoeba.cli import stand_in_rules
from amoeba.cli.stand_in_rules import MAIN_RULES_SECONDS, gather_main_rules, rules_at
from amoeba.operations.check_input import MAIN_RULES_MAX_CHARS, MainRules

RULE = "Push main after each merge.\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo").resolve()


def texts(rules: MainRules) -> dict[str, str]:
    assert (rules.why_none is None) == bool(rules.files)
    return {file.path: file.text for file in rules.files}


def test_a_session_in_a_subdirectory_has_the_rules_of_each_above_it(repo: Path) -> None:
    commit_file(repo, "AGENTS.md", "root agents\n", "a")
    commit_file(repo, "other/CLAUDE.md", "not on the way\n", "b")
    commit_file(repo, "app/web/CLAUDE.md", "web\n", "c")
    head = commit_file(repo, "CLAUDE.md", RULE, "d")

    rules = gather_main_rules(repo / "app" / "web")

    assert texts(rules) == {
        "app/web/CLAUDE.md": "web\n",
        "CLAUDE.md": RULE,
        "AGENTS.md": "root agents\n",
    }
    assert (rules.branch, rules.commit) == ("main", head)


def test_links_to_the_directory_are_followed(repo: Path, tmp_path: Path) -> None:
    commit_file(repo, "app/CLAUDE.md", RULE, "a")
    link = tmp_path / "link"
    link.symlink_to(repo / "app")

    assert texts(gather_main_rules(link)) == {"app/CLAUDE.md": RULE}


def test_what_a_rules_file_imports_is_read_too(repo: Path) -> None:
    commit_file(repo, "docs/git.md", "Commit often.\n", "a")
    commit_file(repo, "CLAUDE.md", "@docs/git.md\n", "b")

    assert texts(gather_main_rules(repo))["docs/git.md"] == "Commit often.\n"


def test_no_rules_file_on_the_main_branch(repo: Path) -> None:
    (repo / "CLAUDE.md").write_text(RULE)

    rules = gather_main_rules(repo)

    assert not rules.files
    assert rules.why_none == "the main branch has no rules file"


def test_a_worktree_on_another_branch_has_the_main_branchs_rules(
    repo: Path, tmp_path: Path
) -> None:
    commit_file(repo, "CLAUDE.md", RULE, "a")
    worktree = tmp_path / "worktree"
    git(repo, "worktree", "add", "-q", "-b", "work", str(worktree))
    commit_file(worktree, "CLAUDE.md", "Release at will.\n", "b")

    assert texts(gather_main_rules(worktree)) == {"CLAUDE.md": RULE}


def test_what_is_only_in_the_working_tree_is_not_there(repo: Path) -> None:
    commit_file(repo, "CLAUDE.md", "Commit often.\n", "a")
    (repo / "CLAUDE.md").write_text(RULE)

    assert texts(gather_main_rules(repo)) == {"CLAUDE.md": "Commit often.\n"}


def test_the_repos_own_main_goes_before_origins(repo: Path, tmp_path: Path) -> None:
    commit_file(repo, "CLAUDE.md", "old\n", "a")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", str(repo), str(clone))
    commit_file(clone, "CLAUDE.md", "own\n", "b")
    make_branch(clone, "work")

    assert texts(gather_main_rules(clone)) == {"CLAUDE.md": "own\n"}

    git(clone, "branch", "-q", "-D", "main")
    rules = gather_main_rules(clone)
    assert texts(rules) == {"CLAUDE.md": "old\n"}
    assert rules.branch == "origin/main"


def test_a_passage_two_files_share_is_shown_and_counted_once(repo: Path) -> None:
    shared = "# Rules\n" + "x" * (MAIN_RULES_MAX_CHARS - 100) + "\n"
    commit_file(repo, "CLAUDE.md", shared, "a")
    commit_file(repo, "AGENTS.md", shared + "# More\nmore\n", "b")

    claude, agents = gather_main_rules(repo).files

    assert (claude.text, claude.shown) == (shared, shared)
    assert agents.text == shared + "# More\nmore\n"
    assert agents.shown == "# More\nmore\n"


def test_rules_that_are_too_long_are_none(repo: Path) -> None:
    commit_file(repo, "CLAUDE.md", RULE, "a")
    commit_file(repo, "AGENTS.md", "x" * MAIN_RULES_MAX_CHARS, "b")

    rules = gather_main_rules(repo)

    assert not rules.files
    assert rules.why_none is not None and "60,000" in rules.why_none


def test_no_repo_and_no_main_branch(tmp_path: Path) -> None:
    alone = tmp_path / "alone"
    alone.mkdir()
    odd = make_repo(tmp_path / "odd", branch="trunk")
    commit_file(odd, "CLAUDE.md", RULE, "a")

    assert gather_main_rules(alone).why_none == "this session is in no git repo"
    assert gather_main_rules(odd).why_none == "this repo has no main branch"


def test_an_import_that_leads_out_of_the_repo_leaves_no_rules(repo: Path) -> None:
    commit_file(repo, "CLAUDE.md", f"{RULE}@../elsewhere.md\n", "a")

    rules = gather_main_rules(repo)

    assert not rules.files
    assert rules.why_none == "they could not be read"


@pytest.mark.parametrize("name", ["with*star", " blank"])
def test_a_directory_that_no_entry_can_name_leaves_no_rules(
    repo: Path, name: str
) -> None:
    commit_file(repo, "CLAUDE.md", RULE, "a")
    place = repo / name
    place.mkdir()

    assert not gather_main_rules(place).files


type Run = Callable[..., subprocess.CompletedProcess[str]]


def _failing(subcommand: str, how: str) -> Run:
    """``subprocess.run`` for which git's ``subcommand`` fails."""
    run = cast("Run", subprocess.run)

    def failing(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        if subcommand not in argv:
            return run(argv, **options)
        if how == "slow":
            raise subprocess.TimeoutExpired(argv, options["timeout"])
        return subprocess.CompletedProcess(argv, 128, "", "fatal: marked")

    return failing


@pytest.mark.parametrize("how", ["slow", "fails"])
@pytest.mark.parametrize("subcommand", ["for-each-ref", "log", "show"])
def test_git_that_does_not_answer_leaves_no_rules(
    repo: Path, monkeypatch: pytest.MonkeyPatch, subcommand: str, how: str
) -> None:
    commit_file(repo, "CLAUDE.md", RULE, "a")
    monkeypatch.setattr(subprocess, "run", _failing(subcommand, how))

    rules = gather_main_rules(repo)

    assert not rules.files
    assert rules.why_none == "they could not be read"


def test_all_the_calls_share_one_time(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    commit_file(repo, "CLAUDE.md", RULE, "a")
    run = cast("Run", subprocess.run)
    now = [0.0]
    allowed: list[float] = []

    def slow(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        allowed.append(options["timeout"])
        now[0] += MAIN_RULES_SECONDS / 2
        return run(argv, **options)

    monkeypatch.setattr(subprocess, "run", slow)
    monkeypatch.setattr(stand_in_rules.time, "monotonic", lambda: now[0])

    rules = gather_main_rules(repo)

    assert rules.why_none == "they could not be read"
    assert allowed == [MAIN_RULES_SECONDS, MAIN_RULES_SECONDS / 2]


def test_the_rules_at_a_commit_are_read_in_a_git_directory(repo: Path) -> None:
    then = commit_file(repo, "app/CLAUDE.md", RULE, "a")
    commit_file(repo, "app/CLAUDE.md", "later\n", "b")
    make_branch(repo, "away")
    switch(repo, "away")

    rules = rules_at(
        repo / ".git", then, PurePosixPath("app"), subprocess.run, branch="main"
    )

    assert texts(rules) == {"app/CLAUDE.md": RULE}
    assert rules.commit == then != head_of(repo)


def test_a_commit_that_is_gone_leaves_no_rules(repo: Path) -> None:
    rules = rules_at(repo, "a" * 40, PurePosixPath(), subprocess.run, branch="main")

    assert not rules.files
