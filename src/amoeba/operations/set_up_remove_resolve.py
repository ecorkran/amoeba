"""``set_up`` removal, step 2: each reference in ``remove`` becomes an id (228 D8).

A reference is a member's name or id, found in the store (261 D6). A removed member
is found by its id only. A reference nobody matches is kept as written, so the checks
reject it as ``not_a_member``.

Leaving a member's last program is removing the member (267 D5), so an active member
under ``remove.memberships`` whose only program is the request's is a whole removal.

The ways a request can contradict itself are ``malformed`` problems here, with the
path of the offending entry: a member under both ``members`` and a removal list, or
under both removal lists; a pair under both ``depends_on`` and ``remove.pairs``; and a
member being removed or leaving named as the end of a pair (in ``remove.pairs`` or as
a ``depends_on`` provider).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum

from amoeba.operations.set_up_models import (
    RemoveRequest,
    SetUpProblem,
    SetUpProblemCode,
)
from amoeba.store.models import Member

#: Finds one reference in the store: an active member by name or id, or a removed one
#: by id (``caller.find_member_for_removal``).
type Lookup = Callable[[str], Member | None]


@dataclass(frozen=True)
class Reference:
    """A reference as written, its id, and the member's name when it matched one."""

    text: str
    project_id: str
    name: str | None


class RemovalList(StrEnum):
    """The list of ``remove`` a member reference was given in."""

    MEMBERS = "members"
    MEMBERSHIPS = "memberships"


@dataclass(frozen=True)
class RemovedMember:
    #: Position in its list, for problem details.
    index: int
    reference: Reference
    listed_in: RemovalList

    @property
    def path(self) -> str:
        return f"remove.{self.listed_in.value}.{self.index}"


@dataclass(frozen=True)
class RemovedPair:
    #: Position in ``remove.pairs``.
    index: int
    provider: Reference
    consumer: Reference


@dataclass(frozen=True)
class ResolvedRemoval:
    #: The members removed whole, from either list.
    members: tuple[RemovedMember, ...] = ()
    pairs: tuple[RemovedPair, ...] = ()
    #: The members that leave the request's program and stay members.
    memberships: tuple[RemovedMember, ...] = ()

    @property
    def leaving_ids(self) -> frozenset[str]:
        """Everyone the request takes out of its program."""
        leaving = (*self.members, *self.memberships)
        return frozenset(item.reference.project_id for item in leaving)

    @property
    def is_empty(self) -> bool:
        return not (self.members or self.pairs or self.memberships)


@dataclass(frozen=True)
class RequestedPair:
    """A ``depends_on`` entry of the request, as resolved."""

    member_index: int
    position: int
    provider_id: str
    consumer_id: str


def _reference(text: str, lookup: Lookup) -> Reference:
    found = lookup(text)
    if found is None:
        return Reference(text, text, name=None)
    return Reference(text, found.project_id, name=found.name)


def _malformed(detail: str) -> SetUpProblem:
    return SetUpProblem(code=SetUpProblemCode.MALFORMED, detail=detail)


def resolve_removal(
    remove: RemoveRequest,
    lookup: Lookup,
    member_ids: dict[str, int],
    requested_pairs: Sequence[RequestedPair],
    *,
    is_last_program: Callable[[str], bool],
) -> tuple[ResolvedRemoval, list[SetUpProblem]]:
    """The removal as ids, and the ways it contradicts the rest of the request.

    ``member_ids`` maps each id under ``members`` to its position there.
    ``is_last_program`` says whether an id is an active member's whose only program is
    the request's.
    """
    whole = _members(remove.members, RemovalList.MEMBERS, lookup)
    leaving = _members(remove.memberships, RemovalList.MEMBERSHIPS, lookup)
    pairs = tuple(
        RemovedPair(
            index,
            _reference(entry.provider, lookup),
            _reference(entry.consumer, lookup),
        )
        for index, entry in enumerate(remove.pairs)
    )
    problems = [
        _malformed(
            f"{item.path}: {member_id} is also listed as {whole[member_id].path}"
        )
        for member_id, item in leaving.items()
        if member_id in whole
    ]
    stays: list[RemovedMember] = []
    for member_id, item in leaving.items():
        if member_id in whole:
            continue
        if is_last_program(member_id):
            whole[member_id] = item
        else:
            stays.append(item)
    removal = ResolvedRemoval(tuple(whole.values()), pairs, tuple(stays))
    return removal, problems + _contradictions(removal, member_ids, requested_pairs)


def _members(
    texts: Sequence[str], listed_in: RemovalList, lookup: Lookup
) -> dict[str, RemovedMember]:
    """One list's references by id; the same member twice is one removal."""
    members: dict[str, RemovedMember] = {}
    for index, text in enumerate(texts):
        reference = _reference(text, lookup)
        members.setdefault(
            reference.project_id, RemovedMember(index, reference, listed_in)
        )
    return members


def _contradictions(
    removal: ResolvedRemoval,
    member_ids: dict[str, int],
    requested_pairs: Sequence[RequestedPair],
) -> list[SetUpProblem]:
    problems: list[SetUpProblem] = []
    removed = (*removal.members, *removal.memberships)
    removed_by = {item.reference.project_id: item.path for item in removed}
    for item in removed:
        listed = member_ids.get(item.reference.project_id)
        if listed is not None:
            problems.append(
                _malformed(
                    f"{item.path}: {item.reference.project_id} is also listed as "
                    f"members.{listed}"
                )
            )
    for pair in removal.pairs:
        for end, reference in (
            ("provider", pair.provider),
            ("consumer", pair.consumer),
        ):
            if reference.project_id in removed_by:
                problems.append(
                    _malformed(
                        f"remove.pairs.{pair.index}.{end}: {reference.project_id} is "
                        f"removed by {removed_by[reference.project_id]}"
                    )
                )
        for requested in requested_pairs:
            if (requested.provider_id, requested.consumer_id) == (
                pair.provider.project_id,
                pair.consumer.project_id,
            ):
                problems.append(
                    _malformed(
                        f"remove.pairs.{pair.index}: also given as "
                        f"members.{requested.member_index}.depends_on."
                        f"{requested.position}"
                    )
                )
    for requested in requested_pairs:
        if requested.provider_id in removed_by:
            problems.append(
                _malformed(
                    f"members.{requested.member_index}.depends_on."
                    f"{requested.position}.provider: {requested.provider_id} is "
                    f"removed by {removed_by[requested.provider_id]}"
                )
            )
    return problems
