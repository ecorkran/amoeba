"""The look-ups on a checkout's commits and tags (slice 322, D2, D3). Those on its
branches and its remote are in ``branches``."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import (
    Found,
    LookUpRepo,
    LookUpSources,
    NotValid,
)
from amoeba.look_ups.programs import checkout, git_result, git_text
from amoeba.look_ups.readable import path_in
from amoeba.look_ups.refs import (
    SHORT_CHARS,
    TAGS,
    Ref,
    Refs,
    read_refs,
    refs_holding,
)
from amoeba.look_ups.words import (
    counted,
    near_versions,
    same_version,
    sentence,
    some_of,
    with_what_is_not_known,
)
from amoeba.upstream.git_read import (
    changed_files_args,
    history_args,
    resolve_commit_args,
)

#: How many commits or tags are given when none is named.
_NEWEST: Final = 20
#: How many files of a commit, or that are not committed, are named.
_FILES_NAMED: Final = 40
#: How many names a ``fact`` or a sentence lists.
_NAMES: Final = 5
_HEAD: Final = "HEAD"
_COMMIT: Final = re.compile(r"[0-9a-fA-F]{4,64}")
_NO_COMMIT: Final = "The repo has no commit yet."


# --- commits ----------------------------------------------------------------------


def git_history(
    sources: LookUpSources,
    repo: LookUpRepo | None,
    *,
    branch: str | None = None,
    path: str | None = None,
    text: str | None = None,
) -> Found:
    """The newest commits of a branch or tag that match."""
    root = checkout(repo)
    if text is not None and (not text or "\n" in text or "\0" in text):
        raise NotValid("the text to search for is a part of one line")
    place = path_in(repo, root, path) if path else None
    return with_what_is_not_known(
        sources, _history(root, branch or _HEAD, place or None, text)
    )


def _history(root: Path, branch: str, path: str | None, text: str | None) -> Found:
    refs = read_refs(root)
    ref = refs.named(branch)
    if branch == _HEAD:
        if not refs.refs and git_result(root, resolve_commit_args(_HEAD)).exit_code:
            return Found(_NO_COMMIT, "the repo has no commit yet")
    elif ref is None:
        return _no_such_ref(refs, branch)
    target = ref.full if ref else _HEAD
    fields = "%H%x00%cs%x00%s"
    # One more than is given tells whether there are more.
    printed = git_text(
        root, history_args(fields, target, _NEWEST + 1, text=text, path=path)
    )
    commits = [line.split("\0", 2) for line in printed.split("\n") if line]
    where = f"on {ref.name}" if ref else "on what is checked out"
    if not commits:
        return Found(f"No commit {where} matches.", f"no commit {where} matches")
    given = commits[:_NEWEST]
    lines = [f"{commit[:SHORT_CHARS]} {date} {title}" for commit, date, title in given]
    more = len(commits) > _NEWEST
    size = f"the newest {_NEWEST}" if more else counted(len(given), "commit")
    newest, date, _ = given[0]
    fact = f"{size} {where} that match; the newest is {newest[:SHORT_CHARS]} of {date}"
    if more:
        lines.append("There are older ones that match.")
    return Found("\n".join([f"{sentence(size)} {where}:", *lines]), fact)


def _no_such_ref(refs: Refs, name: str) -> Found:
    there = [ref.name for ref in refs.refs if name.casefold() in ref.name.casefold()]
    near = f" Near it: {some_of(there, _NAMES)}." if there else ""
    return Found(
        f"There is no branch or tag {name}.{near}", "there is no such branch or tag"
    )


def git_commit(
    sources: LookUpSources, repo: LookUpRepo | None, *, commit: str
) -> Found:
    """A commit's message, the files it changed and the branches that hold it."""
    root = checkout(repo)
    asked = commit.strip().lower()
    if _COMMIT.fullmatch(asked) is None:
        raise NotValid(
            "a commit is given by 4 to 64 hexadecimal digits; git_history takes a "
            "branch or a tag"
        )
    return with_what_is_not_known(sources, _commit(root, asked))


def _commit(root: Path, asked: str) -> Found:
    refs = read_refs(root)
    answer = git_result(root, resolve_commit_args(asked))
    commit = answer.stdout.strip()
    # A branch with such a name would be taken for the commit.
    if answer.exit_code != 0 or not commit.startswith(asked):
        return Found(
            f"{asked} names no commit of this repo, or more than one.",
            "it names no commit of this repo, or more than one",
        )
    printed = git_text(root, history_args("%cs%x00%B", commit, 1, text=None, path=None))
    date, _, message = printed.partition("\0")
    changed = git_text(root, changed_files_args(commit)).split("\0")
    files = [
        f"{kind} {name}"
        for kind, name in zip(changed[::2], changed[1::2], strict=False)
    ]
    holding = refs_holding(root, commit)
    held = _held_by(refs, holding)
    short = commit[:SHORT_CHARS]
    size = counted(len(files), "file")
    more = len(files) - _FILES_NAMED
    lines = [
        f"{short} of {date} changed {size}. {sentence(held)}.",
        "Its message:",
        message.strip(),
        "The files:",
        *files[:_FILES_NAMED],
        *([f"and {more} more"] if more > 0 else []),
    ]
    return Found("\n".join(lines), f"{short} of {date} changed {size}; {held}")


def _held_by(refs: Refs, holding: list[Ref]) -> str:
    """Which branches and tags hold a commit, the main branch first."""
    names = {ref.full: ref.name for ref in holding}
    said: list[str] = []
    if refs.main is not None:
        does = "holds it" if refs.main.full in names else "does not hold it"
        said.append(f"the main branch {refs.main.name} {does}")
    others = [ref for ref in holding if ref.full != (refs.main and refs.main.full)]
    branches = [ref.name for ref in others if not ref.full.startswith(TAGS)]
    tags = [ref.name for ref in others if ref.full.startswith(TAGS)]
    if branches:
        said.append(f"it is on {some_of(branches, _NAMES)}")
    elif refs.main is None or refs.main.full not in names:
        said.append("no branch holds it")
    if tags:
        said.append(f"it is in {some_of(tags, _NAMES)}")
    return ", ".join(said)


# --- tags -------------------------------------------------------------------------


def git_tags(
    sources: LookUpSources, repo: LookUpRepo | None, *, version: str | None = None
) -> Found:
    """The tags that name a version, or the newest ones."""
    tags = read_refs(checkout(repo)).under(TAGS)
    return with_what_is_not_known(sources, _tags(tags, version))


def _tags(tags: list[Ref], version: str | None) -> Found:
    if not tags:
        return Found("The repo has no tag.", "the repo has no tag")
    if version is None:
        lines = [_tag_line(tag) for tag in tags[:_NEWEST]]
        if len(tags) > _NEWEST:
            lines.append(f"and {len(tags) - _NEWEST} older ones")
        return Found("\n".join(lines), f"the newest tag is {_tag_line(tags[0])}")
    named = [_tag_line(tag) for tag in tags if same_version(tag.name, version)]
    if named:
        return Found("\n".join(named), "; ".join(named))
    text = f"No tag names {version}; the newest is {_tag_line(tags[0])}."
    near = near_versions([tag.name for tag in tags], version)
    if near:
        text += f" Near it, and not the same: {some_of(near, _NAMES)}."
    return Found(text, f"no tag names it; the newest is {_tag_line(tags[0])}")


def _tag_line(tag: Ref) -> str:
    if tag.annotated:
        return f"{tag.name}, tagged {tag.date} at {tag.short}"
    return f"{tag.name}, at {tag.short} of {tag.date}"
