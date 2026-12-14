"""What a ``status`` result covers: its members, each with its program, and the words
its section titles end in (slice 269, D2, D3). Pure: no I/O.

The scope is read from ``StatusResult.programs``, which holds every program in scope,
empty ones included: one program is named by its id, several are ``every program``.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Final

from amoeba.cli.render.text import covered_program, scope_text, section_title
from amoeba.operations.status_models import MemberStatus, StatusResult

MEMBER_HEADER: Final = "Member"
PROGRAM_HEADER: Final = "Program"


@dataclass(frozen=True)
class PlacedMember:
    """A member's status and the program it is shown under."""

    program: str
    status: MemberStatus


@dataclass(frozen=True)
class StatusScope:
    """The members of a result, in its order, and what they cover."""

    members: tuple[PlacedMember, ...]
    #: ``program <id>``, or ``every program``.
    text: str
    #: True when a table of members needs a Program column.
    several_programs: bool
    #: The ids of the members listed under more than one program.
    shared: frozenset[str]

    def title(self, heading: str) -> str:
        """``heading``, saying what its section covers."""
        return section_title(heading, self.text)

    def block_member(self, placed: PlacedMember) -> list[str]:
        """The first parts of a block's heading: the member, and its program when the
        member is listed under more than one, so its repeated blocks differ (267 D7)."""
        member = placed.status.member
        if member.id in self.shared:
            return [member.name, placed.program]
        return [member.name]

    def member_headers(self) -> list[str]:
        """The first headers of a table of members (269 D2)."""
        if self.several_programs:
            return [MEMBER_HEADER, PROGRAM_HEADER]
        return [MEMBER_HEADER]

    def member_cells(self, placed: PlacedMember) -> list[str]:
        """A row's cells under :meth:`member_headers`."""
        name = placed.status.member.name
        return [name, placed.program] if self.several_programs else [name]


def status_scope(result: StatusResult) -> StatusScope:
    programs = [entry.program for entry in result.programs]
    members = tuple(
        PlacedMember(entry.program, member)
        for entry in result.programs
        for member in entry.members
    )
    listed = Counter(placed.status.member.id for placed in members)
    return StatusScope(
        members=members,
        shared=frozenset(each for each, times in listed.items() if times > 1),
        text=scope_text(covered_program(programs)),
        several_programs=len(programs) > 1,
    )
