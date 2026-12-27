"""The columns every source of the activity list selects, and how a text is read for a
line (slice 384, D5)."""

from __future__ import annotations

from typing import Final

#: A line's text is cut to this (D5). One character more is read, which says whether
#: there was more.
LINE_TEXT_MAX_CHARS: Final = 300
_READ_CHARS: Final = LINE_TEXT_MAX_CHARS + 1


def columns(  # noqa: PLR0913 - one for each column every source selects
    *,
    member: str = "NULL",
    to_member: str = "NULL",
    program: str = "NULL",
    machine: str = "NULL",
    session: str = "NULL",
    text: str = "NULL",
    about: str = "NULL",
) -> str:
    """The columns every source selects after its time and key."""
    return ", ".join((member, to_member, program, machine, session, text, about))


def start_of(column: str) -> str:
    return f"substr({column}, 1, {_READ_CHARS})"


def end_of(column: str) -> str:
    """The agent's text before recorded words, whose question comes last."""
    return f"substr({column}, -{_READ_CHARS})"
