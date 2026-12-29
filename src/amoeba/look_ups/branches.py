"""The look-ups on a checkout's branches, and on what its ``origin`` holds now (slice
322, D2 to D4)."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import Found, LookUpRepo, LookUpSources, NotKnown
from amoeba.look_ups.programs import checkout, git_result, git_text
from amoeba.look_ups.refs import SHORT_CHARS, TAGS, Ref, read_refs, refs_held_by
from amoeba.look_ups.words import (
    counted,
    near_versions,
    same_version,
    some_of,
    with_what_is_not_known,
)
from amoeba.upstream.git_read import remote_origin_args, remote_refs_args, status_args
from amoeba.upstream.main_branch import HEADS, REMOTES

#: How many files that are not committed are named, and how many names a ``fact`` lists.
_FILES_NAMED: Final = 40
_NAMES: Final = 5
_NO_ORIGIN: Final = "the repo has no `origin`"
_ORIGIN_NOT_READ: Final = "`origin` could not be read"


def git_branches(sources: LookUpSources, repo: LookUpRepo | None) -> Found:
    """What is checked out, and each branch with whether the main one holds it."""
    root = checkout(repo)
    refs = read_refs(root)
    # What is checked out in a past repo, and uncommitted, is of today.
    now, now_fact = _checked_out(root) if sources.live else ([], "")
    branches = refs.under(HEADS)
    copies = [ref for ref in refs.under(REMOTES) if not _is_copy_of_one(ref, branches)]
    if not branches and not copies:
        text = "There is no branch with a commit."
        facts = [now_fact, "there is no branch with a commit"]
        return with_what_is_not_known(sources, _found([*now, text], facts))
    held = refs_held_by(root, refs.main) if refs.main else ()
    lines = [_branch_line(ref, refs.main, ref.full in held) for ref in branches]
    if copies:
        lines += ["Branches of a remote, as they were last fetched:"]
        lines += [_branch_line(ref, refs.main, ref.full in held) for ref in copies]
    if refs.main is None:
        fact = "which branch is the main one is not known"
    else:
        apart = [ref.name for ref in (*branches, *copies) if ref.full not in held]
        fact = (
            f"{refs.main.name} does not hold {some_of(apart, _NAMES)}"
            if apart
            else f"{refs.main.name} holds every branch"
        )
    lines.insert(0, f"{fact}.")
    return with_what_is_not_known(sources, _found([*now, *lines], [now_fact, fact]))


def _found(lines: Iterable[str], facts: Iterable[str]) -> Found:
    return Found("\n".join(lines), "; ".join(fact for fact in facts if fact))


def _is_copy_of_one(copy: Ref, branches: list[Ref]) -> bool:
    """Whether a branch here has the same name and commit."""
    name = copy.name.partition("/")[2]
    return any(ref.name == name and ref.commit == copy.commit for ref in branches)


def _branch_line(ref: Ref, main: Ref | None, held: bool) -> str:
    line = f"{ref.name} at {ref.short}, {ref.date}"
    if main is None:
        return line
    if ref.full == main.full:
        return f"{line}, the main branch"
    return f"{line}, {'held' if held else 'not held'} by {main.name}"


def _checked_out(root: Path) -> tuple[list[str], str]:
    """What is checked out and what is not committed, in lines and as a fact."""
    branch, commit = "", ""
    changed: list[str] = []
    for entry in git_text(root, status_args()).split("\0"):
        if entry.startswith("# branch.head "):
            branch = entry.removeprefix("# branch.head ")
        elif entry.startswith("# branch.oid "):
            commit = entry.removeprefix("# branch.oid ")
        elif entry and not entry.startswith("#"):
            changed.append(_changed_path(entry))
    on = (
        f"no branch is checked out, but {commit[:SHORT_CHARS]}"
        if branch == "(detached)"
        else f"{branch} is checked out"
    )
    if not changed:
        return [f"{on}. Every file is committed."], (f"{on}, every file is committed")
    size = f"{counted(len(changed), 'file')} not committed"
    return [f"{on}. {size}: {some_of(changed, _FILES_NAMED)}."], (f"{on}, {size}")


def _changed_path(entry: str) -> str:
    """The path in an entry of ``status --porcelain=v2``: after one field for a file
    git does not track, eight for a changed one, and ten for one in conflict."""
    before = {"?": 1, "u": 10}.get(entry[0], 8)
    return entry.split(" ", before)[-1]


# --- the remote -------------------------------------------------------------------


def remote_refs(sources: LookUpSources, repo: LookUpRepo | None, *, name: str) -> Found:
    """What ``origin`` holds now under ``name``. The name is not sent: it is looked for
    in the reply. Nothing git says of a failure is passed on, as it can hold a
    password."""
    if not sources.live:
        raise NotKnown("what `origin` held then is not known")
    root = checkout(repo)
    if git_result(root, remote_origin_args()).exit_code != 0:
        raise NotKnown(_NO_ORIGIN)
    try:
        printed = git_text(root, remote_refs_args())
    except NotKnown:
        raise NotKnown(_ORIGIN_NOT_READ) from None
    there = _remote(printed)
    wanted = name.strip().removeprefix(HEADS).removeprefix(TAGS)
    wanted = wanted.removeprefix("origin/")
    here = {ref.full: ref for ref in read_refs(root).refs}
    found = [
        _remote_line(full, commit, here.get(full))
        for full, commit in there.items()
        if _is_meant(full, wanted)
    ]
    if found:
        return Found("\n".join(found), "origin has " + "; ".join(found))
    names = [_name_there(full) for full in there]
    near = near_versions(names, wanted)
    others = counted(len(names), "other")
    text = f"`origin` has no branch or tag {wanted} now. It has {others}."
    if near:
        text += f" Near it, and not the same: {some_of(near, _NAMES)}."
    return Found(text, "origin has no such branch or tag now")


def _remote(printed: str) -> dict[str, str]:
    """The commit of each ref in the output of ``ls-remote``. The line of an annotated
    tag is followed by one that names the commit, which counts."""
    commits: dict[str, str] = {}
    for line in printed.split("\n"):
        commit, _, full = line.partition("\t")
        if full:
            commits[full.removesuffix("^{}")] = commit
    return commits


def _name_there(full: str) -> str:
    return full.removeprefix(HEADS).removeprefix(TAGS)


def _is_meant(full: str, wanted: str) -> bool:
    if full.startswith(TAGS):
        return same_version(_name_there(full), wanted)
    return _name_there(full) == wanted


def _remote_line(full: str, commit: str, here: Ref | None) -> str:
    kind = "tag" if full.startswith(TAGS) else "branch"
    line = f"{kind} {_name_there(full)} at {commit[:SHORT_CHARS]}"
    if here is None:
        return f"{line}, which this checkout does not have"
    if here.commit == commit:
        return f"{line}, the same as here"
    return f"{line}; here it is at {here.short}"
