"""The steps of a case, as the end-of-turn hook calls them (slice 320, D2, D3, D5).

``case_open`` keeps the question and gives the judge its settings and records in one
reply. ``case_settle`` keeps what the judge said, and only its answer ``settled`` lets
the hook give a decision. ``case_decline`` keeps that an agent did not act on one.
"""

from __future__ import annotations

from datetime import timedelta

from amoeba.config.user_config import UserConfig
from amoeba.operations.caller import find_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said_models import SAID_LIST_LIMIT, SaidRecordView
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_cases import (
    CaseDeclineOutcome,
    CaseDeclineReply,
    CaseDeclineRequest,
    CaseOpenReply,
    CaseOpenRequest,
    CaseSettleOutcome,
    CaseSettleReply,
    CaseSettleRequest,
    CaseTerms,
    CaseVerdict,
    ReachingStanding,
)
from amoeba.store.case_ends import (
    CaseName,
    Judgement,
    close_case,
    decline_case,
    leave_case,
    settle_case,
    sweep_cases,
)
from amoeba.store.case_values import BasisKind, CaseEntryPoint, CaseReason
from amoeba.store.cases import (
    CaseBasis,
    CaseRequest,
    NewCase,
    get_case,
    open_for_pm,
    open_judging,
)
from amoeba.store.machines import acting_machine_id
from amoeba.store.models import Member
from amoeba.store.said import first_said_since, get_said, said_of_session
from amoeba.store.standing import get_standing, standing_reaching
from amoeba.wire.times import TICK_BOUND_SECONDS

#: The time a judgement has beside the model's: the opening's reply and the settling's
#: request.
_CALLS_AROUND_THE_MODEL = timedelta(seconds=2 * TICK_BOUND_SECONDS)


def case_open(context: StepContext, request: CaseOpenRequest) -> CaseOpenReply:
    """The step ``case_open``: the new case's number, and the judge's terms when there
    is something to judge. With decisions stopped there never is, whatever the hook
    says."""
    config, now = context.require_config(), context.now
    transaction = context.transaction
    sweep_cases(transaction, now)
    member_id = _member_id(context, request.here)
    new = _new_case(request, member_id)
    waits = timedelta(days=config.case_open_days)
    expires_at = now + timedelta(days=config.case_keep_days)
    reason = (
        request.unjudged if config.stand_in_decides else CaseReason.DECISIONS_STOPPED
    )
    if reason is not None:
        number = open_for_pm(
            transaction,
            new,
            reason,
            now=now,
            closes_at=now + waits,
            expires_at=expires_at,
        )
        return CaseOpenReply(case=number, terms=None)
    judge_by = (
        now + timedelta(seconds=config.judge_turn_seconds) + _CALLS_AROUND_THE_MODEL
    )
    number = open_judging(
        transaction,
        new,
        config.judge_model,
        now=now,
        judge_by=judge_by,
        closes_at=judge_by + waits,
        expires_at=expires_at,
    )
    return CaseOpenReply(case=number, terms=_terms(context, config, new))


def _member_id(
    context: StepContext, here: HereCaller | HereNotAProject | None
) -> str | None:
    if here is None:
        return None
    transaction = context.transaction
    caller = find_caller(transaction, acting_machine_id(transaction), here)
    return caller.project_id if isinstance(caller, Member) else None


def _new_case(request: CaseOpenRequest, member_id: str | None) -> NewCase:
    return NewCase(
        entry_point=CaseEntryPoint.TURN_END,
        member_id=member_id,
        directory=request.directory,
        conversation_id=request.conversation,
        asked=request.asked,
        message=request.message,
        message_cut=request.message_cut,
        requests=tuple(
            CaseRequest(entry_uuid=shown.entry_uuid, text=shown.text, cut=shown.cut)
            for shown in request.requests
        ),
        seen_entries=request.seen_entries,
    )


def _terms(context: StepContext, config: UserConfig, new: NewCase) -> CaseTerms:
    transaction = context.transaction
    return CaseTerms(
        model=config.judge_model,
        seconds=config.judge_turn_seconds,
        standing=tuple(
            ReachingStanding(
                number=row.standing_id,
                reach=row.reach,
                given_at=row.given_at,
                text=row.text,
            )
            for row in standing_reaching(transaction, new.member_id)
        ),
        said=tuple(
            SaidRecordView.from_record(record)
            for record in said_of_session(
                transaction, new.conversation_id, context.now, SAID_LIST_LIMIT
            )
        ),
    )


def case_settle(context: StepContext, request: CaseSettleRequest) -> CaseSettleReply:
    """The step ``case_settle``. The switch is read again: with decisions stopped by
    now, the case is the user's and nothing of what the judge said is kept."""
    name = CaseName(request.case, request.conversation)
    if not context.require_config().stand_in_decides:
        return _left(context, name, request, CaseReason.DECISIONS_STOPPED)
    if request.verdict is CaseVerdict.FAILED:
        return _left(context, name, request, CaseReason.MODEL_FAILED)
    if request.verdict is CaseVerdict.FOR_PM:
        return _left(context, name, request, CaseReason.LEFT_TO_PM)
    judgement = _judgement(context, request)
    if settle_case(context.transaction, name, judgement, context.now):
        return CaseSettleReply(outcome=CaseSettleOutcome.SETTLED)
    return CaseSettleReply(outcome=CaseSettleOutcome.LATE)


def _left(
    context: StepContext,
    name: CaseName,
    request: CaseSettleRequest,
    reason: CaseReason,
) -> CaseSettleReply:
    """End the judgement with the case the user's, closed at once when they wrote in
    that session while the judge worked (D5)."""
    transaction, now = context.transaction, context.now
    judgement = (
        _judgement(context, request)
        if reason is CaseReason.LEFT_TO_PM
        else Judgement(cost_usd=request.cost_usd, seconds=request.seconds)
    )
    found = leave_case(
        transaction,
        name,
        judgement,
        reason,
        detail=request.text if reason is CaseReason.MODEL_FAILED else None,
        now=now,
        closes_at=now + timedelta(days=context.require_config().case_open_days),
    )
    if not found:
        return CaseSettleReply(outcome=CaseSettleOutcome.LATE)
    case = get_case(transaction, name.case_id, now)
    if case is None:
        raise AssertionError("the case just left to the user is not there")
    words = first_said_since(
        transaction,
        name.conversation_id,
        case.opened_at,
        case.opening.seen_entries,
        now,
    )
    if words is not None:
        close_case(transaction, name.case_id, words, now)
    return CaseSettleReply(outcome=CaseSettleOutcome.FOR_PM)


def _judgement(context: StepContext, request: CaseSettleRequest) -> Judgement:
    return Judgement(
        decision=request.text,
        based_on=(*_standing_basis(context, request), *_said_basis(context, request)),
        cost_usd=request.cost_usd,
        seconds=request.seconds,
    )


# A basis is made from the hub's own rows. A number it holds nothing for by now adds
# none, and the decision stands.


def _standing_basis(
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


def _said_basis(
    context: StepContext, request: CaseSettleRequest
) -> tuple[CaseBasis, ...]:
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


def case_decline(context: StepContext, request: CaseDeclineRequest) -> CaseDeclineReply:
    """The step ``case_decline``: the agent did not act on the decision, so the case is
    the user's. The decision stays on it."""
    now = context.now
    declined = decline_case(
        context.transaction,
        CaseName(request.case, request.conversation),
        request.message,
        now=now,
        closes_at=now + timedelta(days=context.require_config().case_open_days),
    )
    return CaseDeclineReply(
        outcome=CaseDeclineOutcome.DECLINED
        if declined
        else CaseDeclineOutcome.NOT_SETTLED
    )
