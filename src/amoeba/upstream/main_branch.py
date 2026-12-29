"""Which of a repo's branches is its main one (slice 321 D4, 322 D4). Pure."""

from __future__ import annotations

from collections.abc import Collection
from typing import Final

HEADS: Final = "refs/heads/"
REMOTES: Final = "refs/remotes/"
ORIGIN: Final = f"{REMOTES}origin/"
#: The ref in which git keeps what ``origin`` calls its main branch.
ORIGIN_HEAD: Final = f"{ORIGIN}HEAD"
#: The main branch's name when no remote says which it is, in the order they are tried.
_USUAL_NAMES: Final = ("main", "master")


def main_branch(origin_head: str | None, branches: Collection[str]) -> str | None:
    """The main branch's name: what ``origin`` calls so, else ``main``, else
    ``master``, when the repo has it or a copy of the remote's; ``None`` when it has
    neither. ``origin_head`` is the ref that ``ORIGIN_HEAD`` names, and ``branches`` are
    full refs."""
    if origin_head:
        return origin_head.removeprefix(ORIGIN)
    for name in _USUAL_NAMES:
        if {f"{HEADS}{name}", f"{ORIGIN}{name}"} & set(branches):
            return name
    return None


def main_ref(name: str | None, there: Collection[str]) -> str | None:
    """The ref of the branch ``name``: the repo's own of those ``there``, else its copy
    of the remote's."""
    refs = (f"{HEADS}{name}", f"{ORIGIN}{name}")
    return next((ref for ref in refs if ref in there), None)
