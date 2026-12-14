"""``pause_sources``: what the gather reads from the store (262 D4, D5).

For each program the member is in (267 D6): the program, its members and the concept
member's checkout on the calling machine (its path and Context Forge id only: a wake
command is returned by ``wake_read`` alone). Then the PM precedent and the standing
answers. A named request's result is read here too.
"""

from __future__ import annotations

from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_pause import (
    CheckoutRef,
    PauseProgram,
    PauseSourcesReply,
    PauseSourcesRequest,
)
from amoeba.operations.steps.pause import request_facts
from amoeba.store.answers import pm_precedent
from amoeba.store.checkouts import first_checkout_on
from amoeba.store.errors import StoreRowError
from amoeba.store.machines import acting_machine_id
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_member, get_program, members_of
from amoeba.store.standing import standing_reaching
from amoeba.store.store import Transaction


def pause_sources(
    context: StepContext, request: PauseSourcesRequest
) -> PauseSourcesReply:
    """The stored facts a gather needs for ``request.member_id``'s pause.

    Raises:
        StoreRowError: The member or one of its programs is not stored.
    """
    transaction = context.transaction
    member = get_member(transaction, request.member_id)
    if member is None:
        raise StoreRowError(f"member {request.member_id} is not stored")
    facts = (
        None
        if request.request_id is None
        else request_facts(transaction, request.request_id, context.now)
    )
    return PauseSourcesReply(
        programs=tuple(
            _program(transaction, program_id)
            for program_id in programs_of(transaction, member.project_id)
        ),
        precedent=pm_precedent(transaction, member.project_id),
        standing=standing_reaching(transaction, member.project_id),
        request=facts,
    )


def _program(transaction: Transaction, program_id: str) -> PauseProgram:
    program = get_program(transaction, program_id)
    if program is None:
        raise StoreRowError(f"program {program_id} has a member but no record")
    concept = None
    if program.concept_member is not None:
        row = first_checkout_on(
            transaction, program.concept_member, acting_machine_id(transaction)
        )
        if row is not None:
            concept = CheckoutRef(path=row.path, cf_project_id=row.cf_project_id)
    return PauseProgram(
        program=program,
        members=members_of(transaction, program_id),
        concept_checkout=concept,
    )
