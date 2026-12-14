"""What ``rm``'s members, pairs and ``--concept`` mean (slice 267, D4): the
``set_up`` request they make, or the result that ends the call without one.

With a program, a named member leaves that program. Without one, it is removed whole,
and a pair or ``--concept`` says which program the call works on when it can.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from amoeba.operations.caller import find_member_for_removal
from amoeba.operations.reject_codes import unknown_program_problem
from amoeba.operations.set_up_models import (
    SetUpOutcome,
    SetUpProblem,
    SetUpProblemCode,
    SetUpResult,
    rejected_result,
)
from amoeba.operations.set_up_programs import call_program, program_required
from amoeba.operations.set_up_state import program_state
from amoeba.store.memberships import programs_of, programs_of_pair
from amoeba.store.models import Member
from amoeba.store.store import Transaction

#: A pair as given: the provider's reference, then the consumer's.
type Pair = tuple[str, str]
type Document = dict[str, Any]


def build_request(  # noqa: PLR0913 - the flags of one call
    transaction: Transaction,
    *,
    members: tuple[str, ...],
    pairs: tuple[Pair, ...],
    concept: bool,
    concept_of: tuple[str, ...],
    program: str | None,
) -> Document | SetUpResult:
    """The ``set_up`` request for one ``rm`` call.

    Args:
        members: The members to take out.
        concept_of: Whose program ``--concept`` means when no program or pair says:
            the members named, or the caller's member.
    """
    if program is None:
        return _without_program(
            transaction,
            members=members,
            pairs=pairs,
            concept=concept,
            concept_of=concept_of,
        )
    if concept and not (members or pairs):
        unknown = unknown_program_problem(transaction, program)
        if unknown is not None:
            return rejected_result(
                [SetUpProblem(code=SetUpProblemCode.UNKNOWN_PROGRAM, detail=unknown)]
            )
    return _document(program, leaving=members, pairs=pairs, concept=concept)


def _without_program(
    transaction: Transaction,
    *,
    members: tuple[str, ...],
    pairs: tuple[Pair, ...],
    concept: bool,
    concept_of: tuple[str, ...],
) -> Document | SetUpResult:
    """No ``--program``: members go whole; pairs and the concept pick the program."""
    program: str | None = None
    kept: tuple[Pair, ...] = ()
    if pairs:
        meant = _pairs_meant(transaction, pairs)
        if isinstance(meant, SetUpResult):
            return meant
        program, kept = meant
    if concept and program is None:
        of = concept_of or tuple(end for pair in pairs for end in pair)
        chosen = _concept_program(transaction, of)
        if isinstance(chosen, SetUpResult):
            return chosen
        program = chosen
    if pairs and program is None and not members:
        return _unchanged(transaction, pairs)
    return _document(program, whole=members, pairs=kept, concept=concept)


def _pairs_meant(
    transaction: Transaction, pairs: tuple[Pair, ...]
) -> tuple[str | None, tuple[Pair, ...]] | SetUpResult:
    """The one program the pairs are in, and those that are in any: a pair in no
    program is nothing to remove."""
    ends = _found(transaction, [end for pair in pairs for end in pair])
    if isinstance(ends, SetUpResult):
        return ends
    kept: list[Pair] = []
    programs: set[str] = set()
    for provider, consumer in pairs:
        held = programs_of_pair(
            transaction, ends[provider].project_id, ends[consumer].project_id
        )
        if held:
            kept.append((provider, consumer))
            programs.update(held)
    if len(programs) > 1:
        holder = (
            "the pairs are" if len(kept) > 1 else f"the pair {':'.join(kept[0])} is"
        )
        return rejected_result([program_required("--pair", holder, tuple(programs))])
    return next(iter(programs), None), tuple(kept)


def _concept_program(
    transaction: Transaction, references: Sequence[str]
) -> str | SetUpResult:
    """The one program of the members ``--concept`` is about."""
    found = _found(transaction, references)
    if isinstance(found, SetUpResult):
        return found
    programs = {
        program
        for member in found.values()
        for program in programs_of(transaction, member.project_id)
    }
    chosen = call_program(None, tuple(programs))
    if chosen is not None:
        return chosen
    names = {member.name for member in found.values()}
    holder = f"{next(iter(names))} is" if len(names) == 1 else "the members named are"
    return rejected_result([program_required("--concept", holder, tuple(programs))])


def _found(
    transaction: Transaction, references: Sequence[str]
) -> dict[str, Member] | SetUpResult:
    """Each reference's member, or a ``not_a_member`` for each that was never one."""
    found: dict[str, Member] = {}
    problems: list[SetUpProblem] = []
    for reference in dict.fromkeys(references):
        member = find_member_for_removal(transaction, reference)
        if member is None:
            problems.append(
                SetUpProblem(
                    code=SetUpProblemCode.NOT_A_MEMBER,
                    detail=f"{reference!r} is not and was never a member of any "
                    "program",
                )
            )
        else:
            found[reference] = member
    return rejected_result(problems) if problems else found


def _unchanged(transaction: Transaction, pairs: tuple[Pair, ...]) -> SetUpResult:
    """Nothing to remove: with the state of the program the ends share, when they
    share exactly one."""
    shared: set[str] | None = None
    for end in (end for pair in pairs for end in pair):
        member = find_member_for_removal(transaction, end)
        own = (
            set[str]()
            if member is None
            else set(programs_of(transaction, member.project_id))
        )
        shared = own if shared is None else shared & own
    program = next(iter(shared)) if shared is not None and len(shared) == 1 else None
    return SetUpResult(
        outcome=SetUpOutcome.UNCHANGED,
        change_records=(),
        problems=(),
        program=None if program is None else program_state(transaction, program),
        working_directory=None,
    )


def _document(
    program: str | None,
    *,
    pairs: tuple[Pair, ...],
    concept: bool,
    whole: tuple[str, ...] = (),
    leaving: tuple[str, ...] = (),
) -> Document:
    document: Document = {
        "remove": {
            "members": list(whole),
            "memberships": list(leaving),
            "pairs": [
                {"provider": provider, "consumer": consumer}
                for provider, consumer in pairs
            ],
        }
    }
    if program is not None:
        document["program"] = program
    if concept:
        document["concept"] = None  # given and null: clears the concept
    return document
