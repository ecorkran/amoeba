"""What a judgement rests on, with its words (320 D6; 322 D8).

A standing answer and a record of the user's words are read from the hub's own rows,
and a look-up from those that came with the judgement. A number that names none of them
by now, or a look-up that could not be told, adds nothing, and the decision stands.
"""

from __future__ import annotations

from amoeba.look_ups.models import LookUp, one_line
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_cases import CaseSettleRequest
from amoeba.store.case_values import BasisKind
from amoeba.store.cases import CaseBasis
from amoeba.store.said import get_said
from amoeba.store.standing import get_standing


def basis_of(context: StepContext, request: CaseSettleRequest) -> tuple[CaseBasis, ...]:
    """Everything ``request`` rests on that can be shown."""
    return (
        *_standing(context, request),
        *_said(context, request),
        *(
            CaseBasis(
                BasisKind.LOOK_UP, look_up.number, context.now, _shown(look_up), None
            )
            for look_up in request.look_ups
            if look_up.known and look_up.number in request.rests_on
        ),
    )


def _standing(
    context: StepContext, request: CaseSettleRequest
) -> tuple[CaseBasis, ...]:
    if request.standing is None:
        return ()
    row = get_standing(context.transaction, request.standing)
    if row is None:
        return ()
    return (
        CaseBasis(BasisKind.STANDING, row.standing_id, row.given_at, row.text, None),
    )


def _said(context: StepContext, request: CaseSettleRequest) -> tuple[CaseBasis, ...]:
    if request.said is None:
        return ()
    record = get_said(context.transaction, request.said, context.now)
    if record is None or record.session_id != request.conversation:
        return ()
    return (
        CaseBasis(
            BasisKind.SAID, record.id, record.written_at, record.text, record.question
        ),
    )


def _shown(look_up: LookUp) -> str:
    asked = one_line(look_up.name, look_up.arguments)
    return f"{asked}: {look_up.fact}" if look_up.fact else asked
