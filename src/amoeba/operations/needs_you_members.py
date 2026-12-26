"""How ``needs_you`` names a member: its id, its name and its programs (383, D1)."""

from __future__ import annotations

from dataclasses import dataclass, field

from amoeba.operations.decisions_models import MemberName
from amoeba.store.errors import StoreRowError
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_member_any
from amoeba.store.store import Transaction


@dataclass(frozen=True)
class ShownMember:
    """A member as an entry shows it."""

    name: MemberName
    programs: tuple[str, ...]


@dataclass
class ShownMembers:
    """The members of one read, each looked up once."""

    transaction: Transaction
    _found: dict[str, ShownMember] = field(default_factory=dict[str, ShownMember])

    def of(self, member_id: str) -> ShownMember:
        """The member, a removed one too: its question still waits.

        Raises:
            StoreRowError: No row has the id, which a foreign key prevents.
        """
        if member_id not in self._found:
            member = get_member_any(self.transaction, member_id)
            if member is None:
                raise StoreRowError(f"no member with id {member_id}")
            self._found[member_id] = ShownMember(
                MemberName(id=member.project_id, name=member.name),
                programs_of(self.transaction, member_id),
            )
        return self._found[member_id]
