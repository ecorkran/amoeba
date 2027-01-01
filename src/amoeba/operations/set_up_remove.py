"""``set_up`` removal, steps 3 and 4: the checks and the writes (228 D8).

Both run inside ``set_up``'s one write transaction, so the open-question check and the
removal see the same state. A reference with no member row at all (in any program) is
``not_a_member``; an already removed member or an absent pair is no change.
"""

from __future__ import annotations

from datetime import datetime

from amoeba.operations.set_up_models import (
    Change,
    ChangeSubject,
    ChangeVerb,
    OpenQuestion,
    SetUpProblem,
    SetUpProblemCode,
)
from amoeba.operations.set_up_remove_resolve import (
    Reference,
    RemovedMember,
    RemovedPair,
    ResolvedRemoval,
)
from amoeba.store.checkouts import delete_checkouts_of_member
from amoeba.store.mandate_ends import end_mandates_of_member
from amoeba.store.memberships import is_in_program, leave_program, programs_of
from amoeba.store.message_transitions import cancel_member_requests
from amoeba.store.models import Member
from amoeba.store.programs import (
    get_member,
    get_member_any,
    get_program,
    remove_member,
    remove_pair,
)
from amoeba.store.question_closing import member_open_questions
from amoeba.store.standing import withdraw_member_standing
from amoeba.store.store import Transaction


def _problem(code: SetUpProblemCode, detail: str) -> SetUpProblem:
    return SetUpProblem(code=code, detail=detail)


def _member_of_program(
    transaction: Transaction, program_id: str, reference: Reference
) -> Member | None:
    """The member row, removed or not, when it has a row in this program."""
    if not is_in_program(transaction, reference.project_id, program_id):
        return None
    return get_member_any(transaction, reference.project_id)


def _not_a_member(
    transaction: Transaction, path: str, program_id: str | None, reference: Reference
) -> SetUpProblem:
    """Not in the program (listing the ones it is in), or in none at all."""
    where = "any program" if program_id is None else f"program {program_id!r}"
    detail = f"{path}: {reference.text!r} is not and was never a member of {where}"
    programs = programs_of(transaction, reference.project_id)
    if programs:
        detail += f"; it is in {', '.join(map(repr, programs))}"
    return _problem(SetUpProblemCode.NOT_A_MEMBER, detail)


def _removed_member_problems(
    transaction: Transaction, program_id: str | None, item: RemovedMember
) -> list[SetUpProblem]:
    """A whole removal: with no program, any member row will do (267 D5)."""
    member = (
        get_member_any(transaction, item.reference.project_id)
        if program_id is None
        else _member_of_program(transaction, program_id, item.reference)
    )
    if member is None:
        return [_not_a_member(transaction, item.path, program_id, item.reference)]
    if member.removed_at is not None:
        return []
    open_rows = member_open_questions(transaction, member.project_id)
    if not open_rows:
        return []
    keys = ", ".join(f"{row.key.run_id} at {row.key.paused_at}" for row in open_rows)
    return [
        SetUpProblem(
            code=SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS,
            detail=f"{item.path}: {item.reference.text!r} has open questions ({keys}); "
            "`dismiss` or `answer` them first",
            open_questions=tuple(
                OpenQuestion(run_id=row.key.run_id, paused_at=row.key.paused_at)
                for row in open_rows
            ),
        )
    ]


def _removed_pair_problems(
    transaction: Transaction, program_id: str, item: RemovedPair
) -> list[SetUpProblem]:
    return [
        _not_a_member(
            transaction, f"remove.pairs.{item.index}.{end}", program_id, reference
        )
        for end, reference in (("provider", item.provider), ("consumer", item.consumer))
        if _member_of_program(transaction, program_id, reference) is None
    ]


def _concept_problems(
    transaction: Transaction,
    program_id: str | None,
    removal: ResolvedRemoval,
    *,
    concept_given: bool,
) -> list[SetUpProblem]:
    """A member removed whole may hold no program's concept, and a member leaving a
    program may not hold that one's, unless this request clears or moves it."""
    #: The one concept this request sets or clears, checked by its own concept check.
    settled = program_id if concept_given else None
    leaving: list[tuple[RemovedMember, tuple[str, ...]]] = [
        (item, programs_of(transaction, item.reference.project_id))
        for item in removal.members
    ]
    if program_id is not None:
        leaving += [(item, (program_id,)) for item in removal.memberships]
    problems: list[SetUpProblem] = []
    for item, programs in leaving:
        held = tuple(
            other
            for other in programs
            if other != settled
            and (program := get_program(transaction, other)) is not None
            and program.concept_member == item.reference.project_id
        )
        if not held:
            continue
        way_on = (
            "clear the concept (concept: null) or move it in the same request"
            if held == (program_id,)
            else "clear or move each of those concepts first"
        )
        problems.append(
            SetUpProblem(
                code=SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER,
                detail=f"{item.path}: {item.reference.text!r} "
                f"({item.reference.project_id}) is the concept member of program "
                f"{', '.join(map(repr, held))}; {way_on}",
                concept_programs=held,
            )
        )
    return problems


def check_removal(
    transaction: Transaction,
    program_id: str | None,
    removal: ResolvedRemoval,
    *,
    concept_given: bool,
) -> list[SetUpProblem]:
    """Every problem the removal has against the stored state.

    With no program, ``remove.pairs`` and ``remove.memberships`` are not checked:
    the request is already refused for them.
    """
    problems: list[SetUpProblem] = []
    for item in removal.members:
        problems += _removed_member_problems(transaction, program_id, item)
    if program_id is not None:
        for item in removal.memberships:
            if _member_of_program(transaction, program_id, item.reference) is None:
                problems.append(
                    _not_a_member(transaction, item.path, program_id, item.reference)
                )
        for pair in removal.pairs:
            problems += _removed_pair_problems(transaction, program_id, pair)
    problems += _concept_problems(
        transaction, program_id, removal, concept_given=concept_given
    )
    return problems


def _remove_from_program(
    transaction: Transaction, program_id: str, removal: ResolvedRemoval
) -> list[Change]:
    """The pairs named, then the memberships left, in ``program_id``."""
    changes: list[Change] = []
    for pair in removal.pairs:
        provider, consumer = pair.provider.project_id, pair.consumer.project_id
        if remove_pair(transaction, program_id, provider, consumer):
            changes.append(
                Change(
                    verb=ChangeVerb.REMOVED,
                    subject=ChangeSubject.PAIR,
                    detail=f"{provider} -> {consumer}",
                )
            )
    for item in removal.memberships:
        member_id = item.reference.project_id
        # A removed member keeps its rows: they say what it was in.
        if get_member(transaction, member_id) is None:
            continue
        if leave_program(transaction, member_id, program_id):
            name = item.reference.name or member_id
            changes.append(
                Change(
                    verb=ChangeVerb.REMOVED,
                    subject=ChangeSubject.MEMBERSHIP,
                    detail=f"{name} in program {program_id}",
                )
            )
    return changes


def apply_removal(
    transaction: Transaction,
    program_id: str | None,
    removal: ResolvedRemoval,
    now: datetime,
) -> list[Change]:
    """Remove what is still there; one change record per removal made."""
    changes = (
        []
        if program_id is None
        else _remove_from_program(transaction, program_id, removal)
    )
    for item in removal.members:
        if remove_member(transaction, item.reference.project_id, now):
            # After the member is inactive, so the cancelled requests tell only the
            # surviving party (240 D10); inside this transaction, so it rolls back
            # with the removal.
            cancel_member_requests(transaction, item.reference.project_id, now)
            # 230 D8: its member-reach standing answers end with it, in the same
            # transaction; program and all reach are untouched.
            withdraw_member_standing(transaction, item.reference.project_id, now)
            # 325 D7: what its sessions carry ends with it, and a hold's case with that.
            end_mandates_of_member(transaction, item.reference.project_id, now)
            # Its checkouts on every machine go with it (261 D8), and their wake
            # commands with them.
            delete_checkouts_of_member(transaction, item.reference.project_id)
            changes.append(
                Change(
                    verb=ChangeVerb.REMOVED,
                    subject=ChangeSubject.MEMBER,
                    detail=item.reference.name or item.reference.project_id,
                )
            )
    return changes
