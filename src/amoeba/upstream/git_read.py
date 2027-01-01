"""The one place Amoeba starts ``git``: read-only and bounded.

``git_read`` runs under the call timeout with stdin closed and prompts disabled, and
refuses any subcommand outside :data:`GIT_SUBCOMMANDS`. Amoeba never merges, commits,
checks out, resets, stashes, deletes a branch or pushes, so the allowlist holds only
commands that read. ``remote`` is accepted only as exactly ``remote get-url origin``, so
no remote can be added, changed or removed through it (slice 261, D3), ``ls-remote``
only as exactly ``ls-remote --heads --tags origin``, so nothing else is ever sent, and
``rev-parse`` only in the form of :func:`common_directory_args`.

Until slice 322 this module read objects at a pinned commit and never the working tree
(143, D2). That still holds for the sources of an answer. The judge's look-ups also ask
what the checkout holds now (``ls-files``, ``grep``, ``for-each-ref``, ``status``), with
an environment in which git writes nothing (322, D3).
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Final

from amoeba.upstream.context_forge.cli_call import (
    OUTPUT_HEAD_CHARS,
    CfCallFailed,
    CfRun,
    reads_as_option,
    run_cf,
)

GIT_EXECUTABLE: Final = "git"
SUBCOMMAND_SHOW: Final = "show"
SUBCOMMAND_LOG: Final = "log"
SUBCOMMAND_LS_TREE: Final = "ls-tree"
SUBCOMMAND_REMOTE: Final = "remote"
SUBCOMMAND_LS_FILES: Final = "ls-files"
SUBCOMMAND_GREP: Final = "grep"
SUBCOMMAND_FOR_EACH_REF: Final = "for-each-ref"
SUBCOMMAND_STATUS: Final = "status"
SUBCOMMAND_LS_REMOTE: Final = "ls-remote"
SUBCOMMAND_REV_PARSE: Final = "rev-parse"

#: The only subcommands Amoeba may run; anything else is a programming error.
GIT_SUBCOMMANDS: Final = frozenset(
    {
        SUBCOMMAND_SHOW,
        SUBCOMMAND_LOG,
        SUBCOMMAND_LS_TREE,
        SUBCOMMAND_REMOTE,
        SUBCOMMAND_LS_FILES,
        SUBCOMMAND_GREP,
        SUBCOMMAND_FOR_EACH_REF,
        SUBCOMMAND_STATUS,
        SUBCOMMAND_LS_REMOTE,
        SUBCOMMAND_REV_PARSE,
    }
)

#: Keeps git from waiting on credentials: with stdin closed it fails instead.
_ENV_NO_PROMPT: Final = {"GIT_TERMINAL_PROMPT": "0"}


@dataclass(frozen=True)
class GitReadResult:
    """``git`` ran to completion. The caller reads ``exit_code``."""

    exit_code: int
    stdout: str
    #: The start of stderr only: stdout may hold a file's text, which no failure
    #: detail may quote (385 D4).
    stderr_head: str


@dataclass(frozen=True)
class GitReadFailure:
    """``git`` timed out, could not run or printed no UTF-8; ``detail`` names the
    command and why."""

    detail: str


def _refuse_option(*values: str) -> None:
    """Raise when a commit or branch name could be read by git as an option."""
    for value in values:
        if reads_as_option(value):
            raise ValueError(f"not a commit or branch name: {value!r}")


def resolve_commit_args(target: str) -> tuple[str, ...]:
    """``log -1 --format=%H``: the commit a branch name points at."""
    _refuse_option(target)
    return (SUBCOMMAND_LOG, "-1", "--format=%H", target)


def show_object_args(commit: str, path: str) -> tuple[str, ...]:
    """``show <commit>:<path>``: a blob's content, or a tree's entries.

    An empty ``path`` names the root tree. A path cannot be read as an option here,
    because it follows the colon.
    """
    _refuse_option(commit)
    return (SUBCOMMAND_SHOW, f"{commit}:{path}")


def ls_tree_args(commit: str, directory: str) -> tuple[str, ...]:
    """``ls-tree --name-only <commit> -- <directory>/``: the entries of a directory.

    Exit 0 with empty output means the directory is absent at the commit; a
    directory that is absent is not an error for ``ls-tree``, unlike ``show``.
    """
    _refuse_option(commit)
    # ``--`` ends the options, so a directory named ``-x`` is a path, not a flag.
    return (SUBCOMMAND_LS_TREE, "--name-only", commit, "--", f"{directory}/")


def last_change_args(commit: str, path: str) -> tuple[str, ...]:
    """``log -1 --format=%cI``: committer date of the last commit on ``path``."""
    _refuse_option(commit)
    return (SUBCOMMAND_LOG, "-1", "--format=%cI", commit, "--", path)


def remote_origin_args() -> tuple[str, ...]:
    """``remote get-url origin``: the address of the ``origin`` remote.

    The one form of ``remote`` ``git_read`` runs. Git prints the address as stored,
    which can hold a password, so only ``operations.origin`` should read the output.
    """
    return (SUBCOMMAND_REMOTE, "get-url", "origin")


# --- what a look-up asks (slice 322, D3) --------------------------------------------

#: A pathspec that is taken as it is written, from the root of the checkout.
_LITERAL_PATH: Final = ":(top,literal)"
#: No program of the repository's configuration runs for a ``log``.
_LOG_RUNS_NOTHING: Final = ("--no-ext-diff", "--no-textconv", "--no-show-signature")


def _literal(path: str) -> str:
    return f"{_LITERAL_PATH}{path}"


def list_files_args() -> tuple[str, ...]:
    """``ls-files``: the files of the checkout that git does not ignore, tracked or not,
    each once and ended by a NUL. A link is listed by its own name."""
    return (
        SUBCOMMAND_LS_FILES,
        "-z",
        "--deduplicate",
        "--cached",
        "--others",
        "--exclude-standard",
    )


def search_args(text: str, directory: str) -> tuple[str, ...]:
    """``grep``: the lines of those files that hold ``text`` as it is written, in any
    case, each as file, NUL, line number, NUL, line. An empty ``directory`` is all of
    the checkout. Exit 1 means that none does."""
    return (
        SUBCOMMAND_GREP,
        "--untracked",
        "--no-recurse-submodules",
        "--no-textconv",
        "--no-color",
        "--no-column",
        "--full-name",
        "-I",
        "-n",
        "-z",
        "-i",
        "-F",
        "-e",
        text,
        "--",
        *((_literal(directory),) if directory else ()),
    )


def refs_args(
    fields: str, *prefixes: str, holding: str | None = None, held_by: str | None = None
) -> tuple[str, ...]:
    """``for-each-ref``: the refs under ``prefixes`` in the format ``fields``, newest
    first. ``holding`` leaves only those that hold that commit, and ``held_by`` only
    those whose commit that one holds."""
    _refuse_option(*prefixes, *(name for name in (holding, held_by) if name))
    return (
        SUBCOMMAND_FOR_EACH_REF,
        f"--format={fields}",
        "--sort=-creatordate",
        *(() if holding is None else (f"--contains={holding}",)),
        *(() if held_by is None else (f"--merged={held_by}",)),
        "--",
        *prefixes,
    )


def status_args() -> tuple[str, ...]:
    """``status``: the branch checked out and each file that is not committed, each
    entry ended by a NUL. Git is not started in a submodule."""
    return (
        SUBCOMMAND_STATUS,
        "--porcelain=v2",
        "--branch",
        "--no-renames",
        "--untracked-files=normal",
        "--ignore-submodules=dirty",
        "-z",
    )


def history_args(
    fields: str, target: str, count: int, *, text: str | None, path: str | None
) -> tuple[str, ...]:
    """``log``: the newest ``count`` commits that ``target`` holds, in the format
    ``fields``, of those whose message holds ``text`` and that change ``path``."""
    _refuse_option(target)
    return (
        SUBCOMMAND_LOG,
        f"-{count}",
        f"--format={fields}",
        *_LOG_RUNS_NOTHING,
        "--no-follow",
        "--encoding=UTF-8",
        *(() if text is None else ("-i", "-F", f"--grep={text}")),
        target,
        "--",
        *(() if path is None else (_literal(path),)),
    )


def changed_files_args(commit: str) -> tuple[str, ...]:
    """``log -1 --name-status``: what ``commit`` changed, each kind of change and each
    file ended by a NUL. A merge is compared with the branch it was made on."""
    _refuse_option(commit)
    return (
        SUBCOMMAND_LOG,
        "-1",
        "--format=",
        "--name-status",
        "--no-renames",
        "--diff-merges=first-parent",
        "-z",
        *_LOG_RUNS_NOTHING,
        commit,
        "--",
    )


def remote_refs_args() -> tuple[str, ...]:
    """``ls-remote --heads --tags origin``: the one form of ``ls-remote`` that
    ``git_read`` runs. It sends nothing but the question. Its output is the commit and
    the ref of each branch and tag; its stderr can hold the address with a password."""
    return (SUBCOMMAND_LS_REMOTE, "--heads", "--tags", "origin")


def common_directory_args() -> tuple[str, ...]:
    """``rev-parse --git-common-dir``: the full path of the directory that all worktrees
    of one repo share (slice 325). The one form of ``rev-parse`` that ``git_read``
    runs."""
    return (SUBCOMMAND_REV_PARSE, "--path-format=absolute", "--git-common-dir")


def _subcommand(args: tuple[str, ...]) -> str:
    """The first argument that is not an option."""
    for arg in args:
        if not arg.startswith("-"):
            return arg
    raise ValueError("git arguments hold no subcommand")


def git_read(
    args: tuple[str, ...],
    cwd: Path,
    run: CfRun,
    timeout_seconds: float,
    environment: Mapping[str, str] | None = None,
) -> GitReadResult | GitReadFailure:
    """Run one allowlisted ``git`` command in ``cwd``, with ``environment`` added to
    this process's own. Nothing in it can turn git's prompts on.

    Returns:
        A :class:`GitReadFailure` for a timeout, a missing executable or output that is
        not UTF-8, else the completed command.

    Raises:
        ValueError: ``args`` names a subcommand outside :data:`GIT_SUBCOMMANDS`, or
            ``remote``, ``ls-remote`` or ``rev-parse`` in any form but the one that is
            allowed.
    """
    subcommand = _subcommand(args)
    if subcommand not in GIT_SUBCOMMANDS:
        raise ValueError(f"git {subcommand} is not an allowed read")
    if subcommand == SUBCOMMAND_REMOTE and args != remote_origin_args():
        raise ValueError("git remote is allowed only as `remote get-url origin`")
    if subcommand == SUBCOMMAND_LS_REMOTE and args != remote_refs_args():
        raise ValueError(
            "git ls-remote is allowed only as `ls-remote --heads --tags origin`"
        )
    if subcommand == SUBCOMMAND_REV_PARSE and args != common_directory_args():
        raise ValueError("git rev-parse is allowed only for the shared directory")
    env = {**os.environ, **(environment or {}), **_ENV_NO_PROMPT}
    answer = run_cf(
        (GIT_EXECUTABLE, *args), partial(run, cwd=cwd, env=env), timeout_seconds
    )
    if isinstance(answer, CfCallFailed):
        return GitReadFailure(answer.detail)
    return _result(answer)


def _result(completed: subprocess.CompletedProcess[str]) -> GitReadResult:
    return GitReadResult(
        exit_code=completed.returncode,
        stdout=completed.stdout,
        stderr_head=completed.stderr[:OUTPUT_HEAD_CHARS],
    )


_TREE_HEADER_PREFIX: Final = "tree "
_DIRECTORY_SUFFIX: Final = "/"


def _tree_entries(text: str) -> tuple[str, ...]:
    """The entry lines of ``git show <commit>:<dir>`` output, without the header.

    Only the first non-blank line can be the ``tree …`` header, so a file whose name
    starts with ``tree `` is still listed.
    """
    entries: list[str] = []
    first = True
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if not (first and line.startswith(_TREE_HEADER_PREFIX)):
            entries.append(line)
        first = False
    return tuple(entries)


def parse_tree_listing(text: str) -> tuple[str, ...]:
    """The file names in ``git show <commit>:<dir>`` output, in git's order.

    Skips the ``tree …`` header and blank lines and drops subdirectories (names ending
    in ``/``); directories are not walked. Trailing whitespace and CRLF are tolerated.
    """
    return tuple(e for e in _tree_entries(text) if not e.endswith(_DIRECTORY_SUFFIX))


def parse_tree_directories(text: str) -> tuple[str, ...]:
    """The subdirectory names in the same output, without their trailing ``/``."""
    return tuple(
        e.removesuffix(_DIRECTORY_SUFFIX)
        for e in _tree_entries(text)
        if e.endswith(_DIRECTORY_SUFFIX)
    )
