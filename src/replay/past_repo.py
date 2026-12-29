"""A repo as it stood at a past time (slice 321, D4).

``repo_then`` reads what the reflogs and tags of a real repo say of that time, and
``open_past_repo`` makes a repository that has only that. The real repo is only read.
"""

from __future__ import annotations

import shutil
from collections.abc import Generator, Iterable
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.operations.here import GIT_ENTRY, git_root
from amoeba.upstream.main_branch import (
    HEADS,
    ORIGIN_HEAD,
    REMOTES,
    main_branch,
    main_ref,
)
from replay.files import SetFiles
from replay.git_calls import GitFailed, git
from replay.records import LeftOut, RepoThen
from replay.settings import COMMITS_SHOWN

_TAGS: Final = "refs/tags/"
#: What the ``.git`` file of a linked worktree says before its git directory.
_GIT_DIRECTORY_IS: Final = "gitdir:"
#: Length of an object's name in a repository that uses SHA-256.
_SHA256_CHARS: Final = 64
#: Unknown of every repo: git keeps nothing that would tell.
_ALWAYS_UNKNOWN: Final = (
    "Whether files had changes that were not committed is not known.",
    "A branch or tag deleted since then is not known.",
)


class CommitGone(Exception):
    """The repo no longer has the commit that was checked out."""


# --- what the repo was ------------------------------------------------------------


@dataclass
class _Refs:
    """The branches and tags that are known to have been there, and the names of those
    of which the repo cannot say."""

    known: dict[str, str] = field(default_factory=dict[str, str])
    unknown_branches: list[str] = field(default_factory=list[str])
    undated_tags: list[str] = field(default_factory=list[str])


def repo_then(directory: Path, when: datetime) -> RepoThen | LeftOut | None:
    """The repo ``directory`` is in as it stood at ``when``; ``None`` when it is in
    none, and a reason when the directory or its commit of then is gone.

    Raises:
        GitFailed: Git failed or took too long.
    """
    if not directory.is_dir():
        return LeftOut.DIRECTORY_GONE
    root = git_root(directory)
    if root is None:
        return None
    try:
        printed = git(
            directory,
            "rev-parse",
            "--path-format=absolute",
            "--show-toplevel",
            "--git-dir",
            "--git-common-dir",
        )
    except GitFailed:
        # Not told by git's words, which differ between its versions.
        if _git_directory_is_gone(root):
            return LeftOut.REPO_GONE  # a worktree whose repository was removed
        raise
    checkout, own, common = (Path(line) for line in printed.splitlines())
    seconds = int(when.timestamp())
    commit = _stood_at(own / "logs" / "HEAD", seconds)
    if commit is None or commit not in _existing(directory, [commit]):
        return LeftOut.REPO_GONE
    refs, main_name = _refs_then(directory, common, seconds)
    main = main_ref(main_name, refs.known)
    return RepoThen(
        checkout=str(checkout),
        git_directory=str(common),
        commit=commit,
        refs=refs.known,
        main_ref=main,
        recent_commits=_recent_commits(directory, commit),
        unknown=tuple(_unknown(refs, main)),
    )


def _git_directory_is_gone(root: Path) -> bool:
    """Whether the ``.git`` of ``root`` is, or leads to, no git directory: each has a
    ``HEAD``. Only what is not there is gone. What cannot be read may be there."""
    entry = root / GIT_ENTRY
    try:
        if not entry.is_dir():
            text = entry.read_text("utf-8", errors="surrogateescape")
            if not text.startswith(_GIT_DIRECTORY_IS):
                return False
            entry = root / text.removeprefix(_GIT_DIRECTORY_IS).strip()
        (entry / "HEAD").lstat()
    except (FileNotFoundError, NotADirectoryError):
        return True
    except OSError:
        # Not known, so git's own failure is raised and the entry is tried again.
        return False
    return False


@dataclass(frozen=True)
class _Move:
    """One line of a reflog."""

    before: str
    after: str
    seconds: int


def _moves(reflog: Path) -> list[_Move]:
    """The lines of a reflog, oldest first; none when there is no such file. One that
    cannot be read is passed over."""
    try:
        lines = reflog.read_text("utf-8", errors="replace").split("\n")
    except FileNotFoundError:
        return []
    found: list[_Move] = []
    for line in lines:
        # <old> <new> <name> <<email>> <seconds> <zone>\t<message>
        fields = line.partition("\t")[0].split(" ")
        if len(fields) >= 5 and fields[-2].isdecimal():
            found.append(_Move(fields[0], fields[1], int(fields[-2])))
    return found


def _is_no_commit(name: str) -> bool:
    return not name.strip("0")


def _stood_at(reflog: Path, seconds: int) -> str | None:
    """The commit a ref named then; ``None`` when its reflog does not go back so far."""
    earlier = [move.after for move in _moves(reflog) if move.seconds <= seconds]
    return earlier[-1] if earlier and not _is_no_commit(earlier[-1]) else None


def _made_later(reflog: Path, seconds: int) -> bool:
    """Whether the reflog holds the ref's making, and that was after ``seconds``."""
    moves = _moves(reflog)
    return bool(moves) and _is_no_commit(moves[0].before) and moves[0].seconds > seconds


def _refs_then(directory: Path, common: Path, seconds: int) -> tuple[_Refs, str | None]:
    """The refs of then, and the name of the main branch as it is called now."""
    listed = git(
        directory,
        "for-each-ref",
        "--format=%(refname)%09%(objectname)%09%(objecttype)%09%(creatordate:unix)"
        "%09%(symref)",
    )
    refs = _Refs()
    origin_head: str | None = None
    branches: set[str] = set()
    for line in listed.splitlines():
        name, target, kind, dated, symbolic = line.split("\t")
        if symbolic:
            if name == ORIGIN_HEAD:
                origin_head = symbolic
        elif name.startswith((HEADS, REMOTES)):
            branches.add(name)
            reflog = common / "logs" / name
            stood = _stood_at(reflog, seconds)
            if stood is not None:
                refs.known[name] = stood
            elif not _made_later(reflog, seconds):
                refs.unknown_branches.append(name)
        elif name.startswith(_TAGS) and dated and int(dated) <= seconds:
            # The date is an annotated tag's own; another kind of tag has only its
            # commit's, which says that it was not there before.
            if kind == "tag":
                refs.known[name] = target
            else:
                refs.undated_tags.append(name)
    _drop_gone(directory, refs)
    return refs, main_branch(origin_head, branches)


def _drop_gone(directory: Path, refs: _Refs) -> None:
    """Take out the branches whose commit of then the repo no longer has."""
    there = _existing(directory, refs.known.values())
    for name in [name for name, target in refs.known.items() if target not in there]:
        del refs.known[name]
        refs.unknown_branches.append(name)


def _existing(directory: Path, objects: Iterable[str]) -> set[str]:
    """Those of ``objects`` that the repo has."""
    asked = "".join(f"{name}\n" for name in dict.fromkeys(objects))
    if not asked:
        return set()
    printed = git(directory, "cat-file", "--batch-check", given=asked)
    fields = (line.split() for line in printed.splitlines())
    return {name for name, *rest in fields if rest != ["missing"]}


def _recent_commits(directory: Path, commit: str) -> tuple[str, ...]:
    printed = git(
        directory,
        "log",
        f"-{COMMITS_SHOWN}",
        "--format=%cs %s",
        "--no-show-signature",
        commit,
        "--",
    )
    return tuple(line for line in printed.split("\n") if line)


def _unknown(refs: _Refs, main: str | None) -> Iterable[str]:
    if main is None:
        yield "Which branch was the main branch, and its state, is not known."
    if refs.unknown_branches:
        names = ", ".join(refs.unknown_branches)
        yield f"Whether these branches were there, and where, is not known: {names}."
    if refs.undated_tags:
        names = ", ".join(refs.undated_tags)
        yield f"Whether these tags were there yet is not known: {names}."
    yield from _ALWAYS_UNKNOWN


def _in_checkout(path: Path) -> Path:
    """``path`` with its directory's links followed, as git names what it tracks."""
    return path.parent.resolve() / path.name


def holds(repo: RepoThen, path: Path) -> bool:
    """Whether ``path`` is a place in the repo's checkout, tracked or not."""
    return _in_checkout(path).is_relative_to(repo.checkout)


def file_at(repo: RepoThen, commit: str, path: Path) -> str | None:
    """The text ``path`` had in ``commit``; ``None`` when the commit has no such file,
    or a link that leads out of the repo.

    Raises:
        GitFailed: Git failed or took too long.
    """
    if not holds(repo, path):
        return None
    place = _in_checkout(path).relative_to(repo.checkout)
    printed = git(
        Path(repo.git_directory),
        "cat-file",
        "--batch",
        "--follow-symlinks",
        given=f"{commit}:{place.as_posix()}\n",
    )
    header, _, text = printed.partition("\n")
    fields = header.split(" ")
    if len(fields) != 3 or fields[1] != "blob":
        return None
    return text.removesuffix("\n")


# --- the past repo ----------------------------------------------------------------


@contextmanager
def open_past_repo(files: SetFiles, repo: RepoThen) -> Generator[Path]:
    """A repository in ``work/`` with the refs of then, the commit of then checked out,
    and the objects of the real one. It is removed when the block ends.

    Raises:
        CommitGone: The real repo no longer has that commit.
        GitFailed: Git failed or took too long.
    """
    with files.work_directory("repo") as directory:
        _make(directory, repo)
        yield directory


def _make(directory: Path, repo: RepoThen) -> None:
    source = Path(repo.git_directory)
    if not (source / "objects").is_dir():
        raise CommitGone
    kind = "sha256" if len(repo.commit) == _SHA256_CHARS else "sha1"
    git(directory, "init", "-q", "--template=", f"--object-format={kind}")
    own = directory / ".git"
    alternates = own / "objects" / "info" / "alternates"
    alternates.parent.mkdir(exist_ok=True)
    alternates.write_text(f"{source / 'objects'}\n", encoding="utf-8")
    if (source / "shallow").is_file():
        shutil.copyfile(source / "shallow", own / "shallow")
    there = _existing(directory, [repo.commit, *repo.refs.values()])
    if repo.commit not in there:
        raise CommitGone
    refs = {name: target for name, target in repo.refs.items() if target in there}
    created = "".join(f"create {name} {target}\n" for name, target in refs.items())
    git(directory, "update-ref", "--stdin", given=created)
    git(directory, "checkout", "-q", "--detach", repo.commit)
