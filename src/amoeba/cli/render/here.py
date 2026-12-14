"""The ``Here`` line of ``status`` and bare ``list``: what the calling directory is.
Pure: no I/O."""

from __future__ import annotations

from typing import Final

from amoeba.operations.status_models import HereEntry, HereKind

HERE_TEXT: Final = {
    HereKind.NOT_IN_PROGRAM: (
        "Here: not in any program; `amoeba add` registers this repo"
    ),
    HereKind.NOT_A_PROJECT: "Here: not a Context Forge project",
}


def here_line(here: HereEntry) -> str:
    """The line naming what the calling directory is."""
    if here.kind is HereKind.MEMBER:
        noun = "program" if len(here.programs) == 1 else "programs"
        listed = ", ".join(here.programs)
        return f"Here: {here.member}, a member of {noun} {listed}"
    return HERE_TEXT[here.kind]
