"""`git_read` only reads: an allowlist, bounded calls, and tree-listing parsers."""

from __future__ import annotations

import os
import subprocess
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any, cast

import pytest
from git_repo import commit_file, git, head_of, make_repo

from amoeba.committed_files.source_files import SourcesProblem
from amoeba.committed_files.source_reads import read_committed_sources
from amoeba.config.setting_types import RulesChoice
from amoeba.upstream.git_read import (
    GIT_SUBCOMMANDS,
    GitReadFailure,
    GitReadResult,
    changed_files_args,
    common_directory_args,
    git_read,
    history_args,
    last_change_args,
    list_files_args,
    ls_tree_args,
    parse_tree_directories,
    parse_tree_listing,
    refs_args,
    remote_origin_args,
    remote_refs_args,
    resolve_commit_args,
    search_args,
    show_object_args,
    status_args,
)

TIMEOUT = 8.0
FILE_TEXT = "The rules nobody may quote.\n"


@pytest.mark.parametrize("subcommand", ["commit", "checkout", "push", "merge"])
def test_a_subcommand_outside_the_allowlist_is_refused(
    subcommand: str, tmp_path: Path
) -> None:
    assert subcommand not in GIT_SUBCOMMANDS

    with pytest.raises(ValueError, match=subcommand):
        git_read((subcommand,), tmp_path, subprocess.run, TIMEOUT)


def test_an_option_cannot_smuggle_a_second_subcommand_past_the_allowlist(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError, match="push"):
        git_read(("--no-pager", "push"), tmp_path, subprocess.run, TIMEOUT)


def test_git_runs_without_a_prompt_and_with_stdin_closed(tmp_path: Path) -> None:
    seen: dict[str, Any] = {}

    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        seen.update(kwargs, argv=argv)
        return subprocess.CompletedProcess(argv, 0, "", "")

    git_read(resolve_commit_args("main"), tmp_path, run, TIMEOUT)

    assert seen["env"]["GIT_TERMINAL_PROMPT"] == "0"
    assert seen["stdin"] == subprocess.DEVNULL
    assert seen["cwd"] == tmp_path
    assert seen["timeout"] == TIMEOUT
    assert seen["argv"][0] == "git"


@pytest.mark.parametrize(
    "error",
    [subprocess.TimeoutExpired("git", TIMEOUT), FileNotFoundError("git")],
)
def test_a_timeout_and_a_missing_executable_are_failures_not_exceptions(
    error: Exception, tmp_path: Path
) -> None:
    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise error

    result = git_read(resolve_commit_args("main"), tmp_path, run, TIMEOUT)

    assert isinstance(result, GitReadFailure)
    assert "log" in result.detail


@pytest.mark.parametrize("stderr", ["fatal: unable to read blob", ""])
def test_a_failed_read_quotes_stderr_and_never_the_file(
    stderr: str, tmp_path: Path
) -> None:
    """385 D4: ``git show`` can print part of a file and then fail."""

    def run(argv: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(argv, 128, FILE_TEXT, stderr)

    answer = git_read(show_object_args("abc123", "a.md"), tmp_path, run, TIMEOUT)

    assert isinstance(answer, GitReadResult)
    assert answer.stderr_head == stderr


def test_the_problem_of_a_failed_show_holds_none_of_the_file(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "repo")
    commit_file(repo, "CLAUDE.md", FILE_TEXT, "rules")

    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if argv[1] == "show" and argv[-1].endswith(":CLAUDE.md"):
            return subprocess.CompletedProcess(argv, 128, FILE_TEXT, "fatal: injected")
        return cast("subprocess.CompletedProcess[str]", subprocess.run(argv, **kwargs))

    rules = RulesChoice(entries=("CLAUDE.md",), optional=False)
    problem = read_committed_sources(repo, "main", None, rules, 1000, run, TIMEOUT)

    assert isinstance(problem, SourcesProblem)
    assert "fatal: injected" in problem.detail
    assert FILE_TEXT.strip() not in problem.detail


# Slice 143, D2: the sources of an answer are read from objects at a pinned commit, by
# the first four. Slice 322, D3: the judge's look-ups also read the working tree and the
# refs, and ask the remote.


def test_the_allowlist_holds_only_commands_that_read() -> None:
    assert GIT_SUBCOMMANDS == {
        "show",
        "log",
        "ls-tree",
        "remote",
        "ls-files",
        "grep",
        "for-each-ref",
        "status",
        "ls-remote",
        "rev-parse",
    }


@pytest.mark.parametrize(
    "args",
    [
        ("rev-parse", "HEAD"),
        ("rev-parse", "--git-common-dir"),
        ("rev-parse", "--path-format=absolute", "--git-common-dir", "main"),
    ],
)
def test_rev_parse_is_refused_in_any_other_form(
    args: tuple[str, ...], tmp_path: Path
) -> None:
    with pytest.raises(ValueError, match="rev-parse"):
        git_read(args, tmp_path, subprocess.run, TIMEOUT)


def test_every_worktree_of_a_repo_gives_one_shared_directory(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "repo")
    other = make_repo(tmp_path / "other")
    git(repo, "worktree", "add", "-q", "-b", "side", str(tmp_path / "side"))
    (repo / "below").mkdir()

    def shared(directory: Path) -> str:
        return _read(directory, common_directory_args()).stdout.strip()

    assert Path(shared(repo)) == (repo / ".git").resolve()
    assert shared(tmp_path / "side") == shared(repo / "below") == shared(repo)
    assert shared(other) != shared(repo)


@pytest.mark.parametrize(
    "args",
    [
        ("ls-remote",),
        ("ls-remote", "origin"),
        ("ls-remote", "--heads", "--tags", "https://example.com/x"),
        ("ls-remote", "--heads", "--tags", "origin", "a-word-of-the-judge"),
        ("ls-remote", "--upload-pack=touch x", "--heads", "--tags", "origin"),
        ("--no-pager", "ls-remote", "--heads", "--tags", "origin"),
    ],
)
def test_ls_remote_is_refused_in_any_other_form(
    args: tuple[str, ...], tmp_path: Path
) -> None:
    def run(argv: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise AssertionError("git was started")

    with pytest.raises(ValueError, match="ls-remote"):
        git_read(args, tmp_path, run, TIMEOUT)


def test_ls_remote_asks_origin_for_its_branches_and_tags(tmp_path: Path) -> None:
    remote = make_repo(tmp_path / "remote")
    git(remote, "tag", "v1")
    repo = make_repo(tmp_path / "repo")
    git(repo, "remote", "add", "origin", str(remote))

    listed = _read(repo, remote_refs_args()).stdout

    assert {line.split("\t")[1] for line in listed.splitlines()} == {
        "refs/heads/main",
        "refs/tags/v1",
    }


def _environment_of(tmp_path: Path, given: dict[str, str] | None) -> dict[str, str]:
    seen: dict[str, Any] = {}

    def run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        seen.update(kwargs)
        return subprocess.CompletedProcess(argv, 0, "", "")

    git_read(status_args(), tmp_path, run, TIMEOUT, given)
    return cast("dict[str, str]", seen["env"])


def test_a_callers_environment_is_added_and_cannot_turn_prompts_on(
    tmp_path: Path,
) -> None:
    env = _environment_of(
        tmp_path, {"GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "1"}
    )

    own = dict(os.environ)
    assert env == own | {"GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}


def test_without_one_the_environment_is_what_it_was(tmp_path: Path) -> None:
    own = dict(os.environ)
    assert _environment_of(tmp_path, None) == own | {"GIT_TERMINAL_PROMPT": "0"}


def test_the_builders_of_the_look_ups_refuse_a_name_that_reads_as_an_option() -> None:
    option = "--output=x"
    with pytest.raises(ValueError, match="--output"):
        history_args("%H", option, 1, text=None, path=None)
    with pytest.raises(ValueError, match="--output"):
        refs_args("%(refname)", option)
    with pytest.raises(ValueError, match="--output"):
        refs_args("%(refname)", "refs/heads", holding=option)
    with pytest.raises(ValueError, match="--output"):
        refs_args("%(refname)", "refs/heads", held_by=option)
    with pytest.raises(ValueError, match="--output"):
        changed_files_args(option)


def test_text_and_paths_of_the_look_ups_are_never_options_or_patterns() -> None:
    assert search_args("-x.*", "-d*")[-4:] == ("-e", "-x.*", "--", ":(top,literal)-d*")
    assert search_args("a", "")[-1] == "--"
    history = history_args("%H", "main", 20, text="--all", path="-p")
    assert history[-5:] == ("-F", "--grep=--all", "main", "--", ":(top,literal)-p")


def test_no_program_of_the_repos_configuration_runs(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "repo")
    mark = tmp_path / "mark"
    program = tmp_path / "program.sh"
    program.write_text(f"#!/bin/sh\ntouch '{mark}'\n")
    program.chmod(0o755)
    commit_file(repo, ".gitattributes", "*.md diff=own\n", "attributes")
    commit_file(repo, "a.md", "one\n", "a file")
    for key in (
        "diff.external",
        "diff.own.command",
        "diff.own.textconv",
        "gpg.program",
        "core.pager",
        "pager.log",
    ):
        git(repo, "config", key, str(program))
    git(repo, "config", "log.showSignature", "true")
    git(repo, "config", "grep.fullName", "false")
    head = head_of(repo)

    for args in (
        list_files_args(),
        search_args("one", ""),
        refs_args("%(refname)", "refs/heads"),
        status_args(),
        history_args("%H", head, 5, text="file", path="a.md"),
        changed_files_args(head),
    ):
        assert _read(repo, args).exit_code == 0

    assert not mark.exists()


@pytest.mark.parametrize(
    "args",
    [
        ("remote", "add", "origin", "https://example.com/x"),
        ("remote", "set-url", "origin", "https://example.com/x"),
        ("remote", "get-url", "upstream"),
        ("remote",),
        ("--no-pager", "remote", "get-url", "origin"),
    ],
)
def test_remote_is_refused_except_as_get_url_origin(
    args: tuple[str, ...], tmp_path: Path
) -> None:
    calls: list[list[str]] = []

    def run(argv: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(argv)
        return subprocess.CompletedProcess(argv, 0, "", "")

    with pytest.raises(ValueError, match="remote"):
        git_read(args, tmp_path, run, TIMEOUT)

    assert calls == []


def test_remote_get_url_origin_reads_the_address(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "repo")
    git(repo, "remote", "add", "origin", "git@github.com:org/Repo.git")

    answer = git_read(remote_origin_args(), repo, subprocess.run, TIMEOUT)

    assert isinstance(answer, GitReadResult)
    assert answer.stdout.strip() == "git@github.com:org/Repo.git"


def test_remote_get_url_origin_exits_two_when_there_is_no_remote(
    tmp_path: Path,
) -> None:
    repo = make_repo(tmp_path / "repo")

    answer = git_read(remote_origin_args(), repo, subprocess.run, TIMEOUT)

    assert isinstance(answer, GitReadResult)
    assert answer.exit_code == 2


def test_the_object_read_builders_give_exact_arguments() -> None:
    assert resolve_commit_args("main") == ("log", "-1", "--format=%H", "main")
    assert show_object_args("abc123", "docs/a.md") == ("show", "abc123:docs/a.md")
    assert show_object_args("abc123", "") == ("show", "abc123:")
    assert last_change_args("abc123", "docs/a.md") == (
        "log",
        "-1",
        "--format=%cI",
        "abc123",
        "--",
        "docs/a.md",
    )


def test_a_commit_or_target_that_looks_like_an_option_is_refused() -> None:
    option = "--output=x"
    for build in (
        resolve_commit_args,
        partial(show_object_args, path="a.md"),
        partial(last_change_args, path="a.md"),
        partial(ls_tree_args, directory="docs"),
    ):
        with pytest.raises(ValueError, match="--output"):
            build(option)


def _object_repo(tmp_path: Path) -> Path:
    repo = make_repo(tmp_path / "repo")
    commit_file(repo, "docs/top.md", "top\n", "top")
    commit_file(repo, "docs/nested/deep.md", "deep\n", "deep")
    return repo


def test_ls_tree_args_end_the_options_before_the_directory() -> None:
    assert ls_tree_args("abc123", "-docs") == (
        "ls-tree",
        "--name-only",
        "abc123",
        "--",
        "-docs/",
    )


def test_ls_tree_says_a_directory_is_absent_with_exit_zero_and_no_output(
    tmp_path: Path,
) -> None:
    repo = _object_repo(tmp_path)
    commit = head_of(repo)

    present = _read(repo, ls_tree_args(commit, "docs"))
    absent = _read(repo, ls_tree_args(commit, "nowhere"))

    assert (present.exit_code, present.stdout.split()) == (
        0,
        ["docs/nested", "docs/top.md"],
    )
    assert (absent.exit_code, absent.stdout) == (0, "")


def _read(repo: Path, args: tuple[str, ...]) -> GitReadResult:
    result = git_read(args, repo, subprocess.run, TIMEOUT)
    assert isinstance(result, GitReadResult)
    return result


def test_a_directory_listing_keeps_files_and_drops_subdirectories(
    tmp_path: Path,
) -> None:
    repo = _object_repo(tmp_path)
    commit = head_of(repo)

    listing = _read(repo, show_object_args(commit, "docs")).stdout

    assert listing.startswith("tree ")
    assert parse_tree_listing(listing) == ("top.md",)


def test_a_directory_listing_names_its_subdirectories_without_the_slash(
    tmp_path: Path,
) -> None:
    repo = _object_repo(tmp_path)
    commit = head_of(repo)

    listing = _read(repo, show_object_args(commit, "docs")).stdout

    assert parse_tree_directories(listing) == ("nested",)


def test_the_root_listing_names_root_level_files(tmp_path: Path) -> None:
    repo = _object_repo(tmp_path)
    commit = head_of(repo)

    listing = _read(repo, show_object_args(commit, "")).stdout

    assert parse_tree_listing(listing) == ("README.md",)


def test_a_file_named_like_the_tree_header_is_still_listed() -> None:
    text = "tree abc:docs\n\ntree notes.md\nother.md\n"

    assert parse_tree_listing(text) == ("tree notes.md", "other.md")


def test_the_listing_parser_tolerates_crlf_and_trailing_blanks() -> None:
    text = "tree abc:docs\r\n\r\na.md  \r\nsub/\r\nb.md\r\n\r\n"

    assert parse_tree_listing(text) == ("a.md", "b.md")


def test_show_prints_a_blob_and_log_prints_one_date_and_the_commit(
    tmp_path: Path,
) -> None:
    repo = _object_repo(tmp_path)
    commit = head_of(repo)

    blob = _read(repo, show_object_args(commit, "docs/top.md"))
    resolved = _read(repo, resolve_commit_args("main"))
    changed = _read(repo, last_change_args(commit, "docs/top.md"))

    assert blob.stdout == "top\n"
    assert resolved.stdout.strip() == commit
    assert len(changed.stdout.strip().splitlines()) == 1
    assert datetime.fromisoformat(changed.stdout.strip()).tzinfo is not None
