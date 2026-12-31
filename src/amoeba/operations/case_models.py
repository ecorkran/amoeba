"""A case of the stand-in as it is shown (slice 320, D6, D7): the decided ones in
``decisions`` and the whole of one in ``activity``.

Each is made from a case read at a time, so its state is what it is at that time, and
from its member's name and programs, which the caller reads.
"""

from __future__ import annotations

from datetime import datetime
from typing import Final, Self

from pydantic import BaseModel, ConfigDict, JsonValue, model_validator

from amoeba.look_ups.models import LookUp, LookUpName
from amoeba.operations.member_name import MemberName
from amoeba.store.case_orders import CaseOrder
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    BasisKind,
    CaseClosedReason,
    CaseEntryPoint,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import Case
from amoeba.store.vocabulary import Door

#: The kinds of basis that are no record and have no number.
_UNNUMBERED: Final = frozenset({BasisKind.RULE, BasisKind.JUDGMENT})


class _Model(BaseModel):
    """An error quotes no input, which may be the user's words."""

    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)


def _check_names(kind: BasisKind, number: int | None, path: str | None) -> None:
    """Raises ``ValueError`` unless a source of this ``kind`` is named as it must be."""
    if (number is None) != (kind in _UNNUMBERED):
        raise ValueError("number is null exactly for a rule and a judgment")
    if (path is None) == (kind is BasisKind.RULE):
        raise ValueError("path is set exactly for a rule")


class BasisView(_Model):
    """One thing a decision rests on, with its words as they were then."""

    kind: BasisKind
    #: The standing answer's or the record's number, or the look-up's in its case.
    #: Null for a rule and for Amoeba's own judgment, which are no records.
    number: int | None
    given_at: datetime
    #: Empty for a rules file that was named with none of its words.
    text: str
    #: The agent's text the words answered; only for a record of the user's words.
    question: str | None
    #: The rules file's path; only for a rule.
    path: str | None

    @model_validator(mode="after")
    def _is_named(self) -> Self:
        _check_names(self.kind, self.number, self.path)
        return self


class DecidedCase(_Model):
    """A question an agent handed to the user and Amoeba decided."""

    case: int
    #: What ``cases_through`` of ``mark_read`` takes; the order of the listing.
    decision_no: int
    decided_at: datetime
    #: Null for a directory in no member's checkout.
    member: MemberName | None
    #: Every program the member's rows name, sorted.
    programs: tuple[str, ...]
    #: The machine's name when the case opened.
    machine: str
    directory: str
    #: The line that handed something over.
    asked: str
    decision: str
    #: Empty when the judge named no number: ``decision`` says what it follows.
    based_on: tuple[BasisView, ...]
    #: ``settled``, or what became of it once the agent declined.
    state: CaseState
    reason: CaseReason | None
    #: The agent's message when it declined.
    detail: str | None

    @classmethod
    def from_case(
        cls, case: Case, member: MemberName | None, programs: tuple[str, ...]
    ) -> Self:
        """Raises ``ValueError`` for a case that was never settled."""
        if case.decision_no is None or case.judged_at is None or case.decision is None:
            raise ValueError(f"case {case.case_id} was never settled")
        return cls(
            case=case.case_id,
            decision_no=case.decision_no,
            decided_at=case.judged_at,
            member=member,
            programs=programs,
            machine=case.machine,
            directory=case.opening.directory,
            asked=case.opening.asked,
            decision=case.decision,
            based_on=_basis(case),
            state=case.status.state,
            reason=case.status.reason,
            detail=case.detail,
        )


class LookUpView(_Model):
    """One thing the judge looked up, as the case keeps it (slice 322, D8).

    It has no limits of length: a control character written out makes a text longer.
    """

    number: int
    name: LookUpName
    #: As the model gave them.
    arguments: dict[str, JsonValue]
    #: False when it could not be told.
    known: bool
    #: One line that code wrote; empty when there is none.
    fact: str
    answer: str
    #: Whether the model or the case has less than the whole answer.
    cut: bool
    #: Null when it did not finish.
    seconds: float | None


class GrantView(_Model):
    """What allows an order, with the words that do."""

    kind: BasisKind
    #: The standing answer's or the record's; null for a rule.
    number: int | None
    #: The rules file and the commit it was read at; only for a rule.
    path: str | None
    commit: str | None
    words: str

    @model_validator(mode="after")
    def _is_named(self) -> Self:
        _check_names(self.kind, self.number, self.path)
        return self


class OrderView(_Model):
    """One guarded action that a decision orders (slice 323, D7)."""

    action: str
    #: What it acts on.
    on: str
    #: What it costs and the most the words allow; only for a spend.
    amount_usd: float | None
    limit_usd: float | None
    #: Null exactly when ``missing`` says why.
    grant: GrantView | None
    missing: str | None

    @model_validator(mode="after")
    def _is_allowed_or_says_why(self) -> Self:
        if (self.grant is None) == (self.missing is None):
            raise ValueError("an order has either a grant or why it has none")
        return self


class CaseClosing(_Model):
    """How the wait of a case for the user ended."""

    reason: CaseClosedReason
    at: datetime
    #: The record of the user's words that closed it; null for any other end.
    said: int | None
    #: Those words, the answer that came with no record, or the reason of a dismissal;
    #: null when there is none.
    words: str | None
    #: The door an answer, a dismissal or a message from the page came through; null for
    #: words typed in the session, and when it aged (324, D5).
    via: Door | None
    #: Whether the answer was "Do this" on the page.
    took_recommendation: bool


class CaseView(_Model):
    """A case whole, but for what only the judge and the sweep use."""

    case: int
    entry_point: CaseEntryPoint
    member: MemberName | None
    programs: tuple[str, ...]
    machine: str
    directory: str
    conversation: str
    opened_at: datetime
    asked: str
    #: The agent's closing message, as the judge was shown it.
    message: str
    message_cut: bool
    state: CaseState
    reason: CaseReason | None
    #: Whether no model gave a verdict on it, or its decision could not be checked.
    not_judged: bool
    detail: str | None
    #: The judge's text: what it decided, what it recommends when that was withheld, or
    #: why it left the case to the user.
    decision: str | None
    #: What the judge says that a question it left to the user needs of them, the
    #: question in one sentence and what Amoeba would do; null for any other case.
    needs: CaseNeeds | None
    question: str | None
    recommendation: str | None
    #: The guarded actions the decision orders; empty for one that was not checked.
    orders: tuple[OrderView, ...]
    #: Null, as ``decided_at`` is, for a case that was never settled.
    decision_no: int | None
    decided_at: datetime | None
    based_on: tuple[BasisView, ...]
    #: In the order they were asked; empty for a case from before slice 322.
    look_ups: tuple[LookUpView, ...]
    model: str | None
    #: The model of the check; null for a case from before slice 323.
    check_model: str | None
    cost_usd: float | None
    seconds: float | None
    closed: CaseClosing | None

    @classmethod
    def from_case(
        cls,
        case: Case,
        member: MemberName | None,
        programs: tuple[str, ...],
        look_ups: tuple[LookUp, ...],
        orders: tuple[CaseOrder, ...],
    ) -> Self:
        opening, status = case.opening, case.status
        return cls(
            case=case.case_id,
            entry_point=opening.entry_point,
            member=member,
            programs=programs,
            machine=case.machine,
            directory=opening.directory,
            conversation=opening.conversation_id,
            opened_at=case.opened_at,
            asked=opening.asked,
            message=opening.message,
            message_cut=opening.message_cut,
            state=status.state,
            reason=status.reason,
            not_judged=status.reason in NOT_JUDGED_REASONS,
            detail=case.detail,
            decision=case.decision,
            needs=case.needs,
            question=case.question,
            recommendation=case.recommendation,
            orders=tuple(
                OrderView.model_validate(order, from_attributes=True)
                for order in orders
            ),
            decision_no=case.decision_no,
            # A case left to the user was judged too, but decided nothing.
            decided_at=None if case.decision_no is None else case.judged_at,
            based_on=_basis(case),
            look_ups=tuple(
                LookUpView.model_validate(look_up.model_dump()) for look_up in look_ups
            ),
            model=case.model,
            check_model=case.check_model,
            cost_usd=case.cost_usd,
            seconds=case.seconds,
            closed=(
                None
                if status.closed_reason is None
                else CaseClosing(
                    reason=status.closed_reason,
                    at=status.changed_at,
                    said=case.closed_said,
                    words=case.closed_words,
                    via=case.closed_via,
                    took_recommendation=case.took_recommendation,
                )
            ),
        )


def _basis(case: Case) -> tuple[BasisView, ...]:
    return tuple(
        BasisView.model_validate(item, from_attributes=True) for item in case.based_on
    )
