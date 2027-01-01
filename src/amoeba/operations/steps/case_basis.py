"""What a judgement rests on, with its words (320 D6; 322 D8; 323 D7; 325 D10).

A standing answer, a record of the user's words and a mandate are read from the hub's
own rows, and a look-up from those that came with the judgement. A number that names
none of them by now, or a look-up that could not be told, adds nothing, and the decision
stands. Each source is there once, whether the judge named it or an order rests on it. A
settled decision with none at all rests on Amoeba's own judgment, and says so.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from amoeba.look_ups.models import LookUp, one_line
from amoeba.operations.grants import Source
from amoeba.operations.guarded_actions import GrantKind
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_cases import CaseSettleRequest
from amoeba.operations.steps.page_words import own_words
from amoeba.store.case_values import BasisKind
from amoeba.store.cases import CaseBasis
from amoeba.store.mandates import get_mandate
from amoeba.store.standing import get_standing

#: What a decision says it rests on when nothing else decides it.
OWN_JUDGMENT: Final = "Amoeba's own engineering judgment"


def basis_of(
    context: StepContext,
    request: CaseSettleRequest,
    grants: Sequence[Source],
    *,
    settled: bool,
) -> tuple[CaseBasis, ...]:
    """Everything ``request`` rests on that can be shown: what the judge named, and
    ``grants``, which allow its orders."""
    found = (
        *(
            basis
            for number in _numbers(request.standing, grants, GrantKind.STANDING)
            for basis in _standing(context, number)
        ),
        *(
            basis
            for number in _numbers(request.said, grants, GrantKind.SAID)
            for basis in _said(context, number, request.conversation)
        ),
        *(
            basis
            for number in _numbers(None, grants, GrantKind.MANDATE)
            for basis in _mandate(context, number)
        ),
        *_rules(context, request.rule, grants),
        *(
            CaseBasis(
                BasisKind.LOOK_UP, look_up.number, context.now, _shown(look_up), None
            )
            for look_up in request.look_ups
            if look_up.known and look_up.number in request.rests_on
        ),
    )
    if found or not settled:
        return found
    return (CaseBasis(BasisKind.JUDGMENT, None, context.now, OWN_JUDGMENT, None),)


def _numbers(
    named: int | None, grants: Sequence[Source], kind: GrantKind
) -> tuple[int, ...]:
    """The numbers of this kind, each once: the judge's first."""
    numbers = [named, *(grant.number for grant in grants if grant.kind is kind)]
    return tuple(dict.fromkeys(number for number in numbers if number is not None))


def _standing(context: StepContext, number: int) -> tuple[CaseBasis, ...]:
    row = get_standing(context.transaction, number)
    if row is None:
        return ()
    return (
        CaseBasis(BasisKind.STANDING, row.standing_id, row.given_at, row.text, None),
    )


def _said(
    context: StepContext, number: int, conversation: str
) -> tuple[CaseBasis, ...]:
    record = own_words(context, number, conversation)
    if record is None:
        return ()
    return (
        CaseBasis(
            BasisKind.SAID, record.id, record.written_at, record.text, record.question
        ),
    )


def _mandate(context: StepContext, number: int) -> tuple[CaseBasis, ...]:
    """Only an order rests on one, never the judge's own word."""
    mandate = get_mandate(context.transaction, number)
    if mandate is None:
        return ()
    words = mandate.terms.words
    return (CaseBasis(BasisKind.MANDATE, number, mandate.given_at, words, None),)


def _rules(
    context: StepContext, named: str | None, grants: Sequence[Source]
) -> tuple[CaseBasis, ...]:
    """Each rules file once, with every passage of it that allows an order. The one the
    judge named has none of its own."""
    passages: dict[str, dict[str, None]] = {} if named is None else {named: {}}
    for grant in grants:
        if grant.path is not None:
            passages.setdefault(grant.path, {})[grant.words] = None
    return tuple(
        CaseBasis(BasisKind.RULE, None, context.now, "\n".join(words), None, path=path)
        for path, words in passages.items()
    )


def _shown(look_up: LookUp) -> str:
    asked = one_line(look_up.name, look_up.arguments)
    return f"{asked}: {look_up.fact}" if look_up.fact else asked
