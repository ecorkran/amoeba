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
from amoeba.store.memberships import is_in_program
from amoeba.store.message_transitions import cancel_member_requests
from amoeba.store.models import Member
from amoeba.store.programs import (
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


def _not_a_member(path: str, program_id: str, reference: Reference) -> SetUpProblem:
    detail = (
        f"{path}: {reference.text!r} is not and was never a member of program "
        f"{program_id!r}"
    )
    return _problem(SetUpProblemCode.NOT_A_MEMBER, detail)


def _removed_member_problems(
    transaction: Transaction, program_id: str, item: RemovedMember
) -> list[SetUpProblem]:
    path = f"remove.members.{item.index}"
    member = _member_of_program(transaction, program_id, item.reference)
    if member is None:
        return [_not_a_member(path, program_id, item.reference)]
    if member.removed_at is not None:
        return []
    open_rows = member_open_questions(transaction, member.project_id)
    if not open_rows:
        return []
    keys = ", ".join(f"{row.key.run_id} at {row.key.paused_at}" for row in open_rows)
    return [
        SetUpProblem(
            code=SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS,
            detail=f"{path}: {item.reference.text!r} has open questions ({keys}); "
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
        _not_a_member(f"remove.pairs.{item.index}.{end}", program_id, reference)
        for end, reference in (("provider", item.provider), ("consumer", item.consumer))
        if _member_of_program(transaction, program_id, reference) is None
    ]


def _concept_problems(
    transaction: Transaction, program_id: str, removal: ResolvedRemoval
) -> list[SetUpProblem]:
    """The stored concept's member may not be removed while the concept stays."""
    program = get_program(transaction, program_id)
    if program is None or program.concept_member is None:
        return []
    return [
        _problem(
            SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER,
            f"remove.members.{item.index}: {item.reference.text!r} "
            f"({item.reference.project_id}) is the concept member of program "
            f"{program_id!r}; clear the concept (concept: null) or move it in the "
            "same request",
        )
        for item in removal.members
        if item.reference.project_id == program.concept_member
    ]


def check_removal(
    transaction: Transaction,
    program_id: str,
    removal: ResolvedRemoval,
    *,
    concept_given: bool,
) -> list[SetUpProblem]:
    """Every problem the removal has against the stored state.

    ``concept_given``: the request sets or clears the concept, so the concept member
    is checked by the request's own concept check (or is gone with ``concept: null``).
    """
    problems: list[SetUpProblem] = []
    for item in removal.members:
        problems += _removed_member_problems(transaction, program_id, item)
    for pair in removal.pairs:
        problems += _removed_pair_problems(transaction, program_id, pair)
    if not concept_given:
        problems += _concept_problems(transaction, program_id, removal)
    return problems


def apply_removal(
    transaction: Transaction,
    program_id: str,
    removal: ResolvedRemoval,
    now: datetime,
) -> list[Change]:
    """Remove what is still there; one change record per removal made."""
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
    for item in removal.members:
        if remove_member(transaction, item.reference.project_id, now):
            # After the member is inactive, so the cancelled requests tell only the
            # surviving party (240 D10); inside this transaction, so it rolls back
            # with the removal.
            cancel_member_requests(transaction, item.reference.project_id, now)
            # 230 D8: its member-reach standing answers end with it, in the same
            # transaction; program and all reach are untouched.
            withdraw_member_standing(transaction, item.reference.project_id, now)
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
