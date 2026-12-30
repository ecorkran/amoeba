"""The branches and tags of a checkout, as the look-ups on git read them (slice 322,
D3). What the judge names is looked for among these before git is given it."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.look_ups.programs import git_text
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.git_read import refs_args
from amoeba.upstream.main_branch import (
    HEADS,
    ORIGIN,
    ORIGIN_HEAD,
    REMOTES,
    main_branch,
    main_ref,
)

TAGS: Final = "refs/tags/"
#: How many characters of a commit's name are given.
SHORT_CHARS: Final = 10

_FIELDS: Final = "%00".join(
    f"%({field})"
    for field in (
        "refname",
        "objectname",
        "*objectname",
        "objecttype",
        "creatordate:short",
        "symref",
    )
)


@dataclass(frozen=True)
class Ref:
    """A branch, a copy of a remote's branch, or a tag."""

    full: str
    #: The commit it leads to, in full.
    commit: str
    #: An annotated tag's own date, else that of the commit.
    date: str
    #: Whether it is a tag with a date of its own.
    annotated: bool

    @property
    def name(self) -> str:
        """``main``, ``origin/main`` or ``v0.9.0``."""
        for prefix in (HEADS, REMOTES, TAGS):
            if self.full.startswith(prefix):
                return self.full.removeprefix(prefix)
        return self.full

    @property
    def short(self) -> str:
        return self.commit[:SHORT_CHARS]


@dataclass(frozen=True)
class Refs:
    """All refs of a checkout, newest first."""

    refs: tuple[Ref, ...]
    #: The ref of the main branch; ``None`` when there is none.
    main: Ref | None

    def under(self, *prefixes: str) -> list[Ref]:
        return [ref for ref in self.refs if ref.full.startswith(prefixes)]

    def named(self, name: str) -> Ref | None:
        """The branch, tag or remote's branch that ``name`` means, in that order."""
        by_full = {ref.full: ref for ref in self.refs}
        tried = (
            f"{HEADS}{name}",
            f"{TAGS}{name}",
            f"{ORIGIN}{name}",
            f"{REMOTES}{name}",
        )
        return next((by_full[full] for full in (*tried, name) if full in by_full), None)


def read_refs(root: Path, run: CfRun | None = None) -> Refs:
    """The checkout's refs. ``run`` starts git, when given, in the place of
    ``subprocess.run``.

    Raises:
        NotKnown: Git failed.
    """
    refs, origin_head = _read(root, run=run)
    there = {ref.full: ref for ref in refs}
    branches = [full for full in there if full.startswith((HEADS, REMOTES))]
    main = main_ref(main_branch(origin_head, branches), there)
    return Refs(refs, there[main] if main else None)


def refs_holding(root: Path, commit: str) -> list[Ref]:
    """The branches and tags that hold ``commit``."""
    return list(_read(root, holding=commit)[0])


def refs_held_by(root: Path, ref: Ref) -> Collection[str]:
    """The full names of the refs whose commit ``ref`` holds."""
    return {held.full for held in _read(root, held_by=ref.full)[0]}


def _read(
    root: Path,
    *,
    holding: str | None = None,
    held_by: str | None = None,
    run: CfRun | None = None,
) -> tuple[tuple[Ref, ...], str | None]:
    """The refs, without those that only name another, and what ``origin`` calls its
    main branch."""
    args = refs_args(_FIELDS, HEADS, REMOTES, TAGS, holding=holding, held_by=held_by)
    refs: list[Ref] = []
    origin_head: str | None = None
    for line in git_text(root, args, run).split("\n"):
        if not line:
            continue
        full, target, peeled, kind, date, symbolic = line.split("\0")
        if symbolic:
            if full == ORIGIN_HEAD:
                origin_head = symbolic
            continue
        refs.append(Ref(full, peeled or target, date, annotated=kind == "tag"))
    return tuple(refs), origin_head
