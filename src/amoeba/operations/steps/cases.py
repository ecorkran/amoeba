"""The steps of a case, as the end-of-turn hook calls them (slice 320, D2, D3, D5; 323,
D4, D7).

``case_open`` keeps the question and gives the judge its settings and records in one
reply. ``case_settle`` keeps what the judge said and confirms what allows each guarded
action it orders; only its answer ``settled`` lets the hook give a decision.
``case_decline`` keeps that an agent did not act on one.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Final

from amoeba.config.user_config import UserConfig
from amoeba.operations.caller import find_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said_models import SAID_LIST_LIMIT, SaidRecordView
from amoeba.operations.steps.case_basis import basis_of
from amoeba.operations.steps.case_grants import (
    NO_ORDERS,
    CheckedOrders,
    check_orders,
)
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.mandate_steps import carried_mandate
from amoeba.operations.steps.models_cases import (
    CaseDeclineOutcome,
    CaseDeclineReply,
    CaseDeclineRequest,
    CaseOpenReply,
    CaseOpenRequest,
    CaseRepo,
    CaseSettleOutcome,
    CaseSettleReply,
    CaseSettleRequest,
    CaseTerms,
    CaseVerdict,
    ReachingStanding,
)
from amoeba.operations.steps.page_words import shown_page_words
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_ends import (
    CaseName,
    Judgement,
    close_case,
    decline_case,
    leave_case,
    settle_case,
)
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import CaseEntryPoint, CaseNeeds, CaseReason
from amoeba.store.cases import (
    CaseRequest,
    NewCase,
    get_case,
    open_for_pm,
    open_judging,
)
from amoeba.store.checkouts import first_checkout_on
from amoeba.store.machines import acting_machine_id
from amoeba.store.memberships import programs_of
from amoeba.store.models import Member
from amoeba.store.programs import get_member, members_of
from amoeba.store.said import first_said_since, said_of_session
from amoeba.store.standing import standing_reaching
from amoeba.store.store import Transaction
from amoeba.wire.times import TICK_BOUND_SECONDS

#: The time a judgement has beside the model's: the opening's reply and the settling's
#: request.
_CALLS_AROUND_THE_MODEL = timedelta(seconds=2 * TICK_BOUND_SECONDS)
#: Why the case is the user's, for each verdict that leaves it to them.
_REASON_OF: Final[dict[CaseVerdict, CaseReason]] = {
    CaseVerdict.FOR_PM: CaseReason.LEFT_TO_PM,
    CaseVerdict.FAILED: CaseReason.MODEL_FAILED,
    CaseVerdict.UNCLEAR: CaseReason.UNCLEAR,
    CaseVerdict.UNCHECKED: CaseReason.CHECK_FAILED,
}
#: The reasons with which nothing the judge said is kept as the case's decision.
_NOTHING_KEPT: Final = frozenset(
    {CaseReason.MODEL_FAILED, CaseReason.DECISIONS_STOPPED}
)


def case_open(context: StepContext, request: CaseOpenRequest) -> CaseOpenReply:
    """The step ``case_open``: the new case's number, and the judge's terms when there
    is something to judge. With decisions stopped there never is, whatever the hook
    says."""
    config, now = context.require_config(), context.now
    transaction = context.transaction
    sweep_cases(transaction, now, sweep_times(config))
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
        check_model=config.judge_check_model,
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
    page_words, page_words_left_out = shown_page_words(context, new.conversation_id)
    return CaseTerms(
        runtime=config.judge_runtime,
        model=config.judge_model,
        check_model=config.judge_check_model,
        max_cost_usd=config.judge_max_cost_usd,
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
        page_words=page_words,
        page_words_left_out=page_words_left_out,
        repos=_repos(transaction, new.member_id),
        mandate=carried_mandate(context, new.conversation_id),
    )


def _repos(transaction: Transaction, member_id: str | None) -> tuple[CaseRepo, ...]:
    """The members of every program this one is in, itself first and each once, with
    its first checkout on the calling machine (322 D3)."""
    asking = None if member_id is None else get_member(transaction, member_id)
    if asking is None:
        return ()
    members = {asking.project_id: asking}
    for program in programs_of(transaction, asking.project_id):
        for member in members_of(transaction, program):
            members.setdefault(member.project_id, member)
    machine_id = acting_machine_id(transaction)
    repos: list[CaseRepo] = []
    for member in members.values():
        checkout = first_checkout_on(transaction, member.project_id, machine_id)
        repos.append(
            CaseRepo(
                member=member.name,
                project_id=None if checkout is None else checkout.cf_project_id,
                path=None if checkout is None else checkout.path,
            )
        )
    return tuple(repos)


def case_settle(context: StepContext, request: CaseSettleRequest) -> CaseSettleReply:
    """The step ``case_settle``. The switch is read again: with decisions stopped by
    now, the case is the user's and nothing of what the judge said is kept, only what it
    cost and looked up. A decision with one order that nothing allows is withheld
    whole, and stays on the case as what Amoeba recommends (323, D4)."""
    name = CaseName(request.case, request.conversation)
    if not context.require_config().stand_in_decides:
        return _left(context, name, request, CaseReason.DECISIONS_STOPPED)
    if request.verdict is not CaseVerdict.SETTLED:
        return _left(context, name, request, _REASON_OF[request.verdict])
    case = get_case(context.transaction, name.case_id, context.now)
    if case is None:
        return CaseSettleReply(outcome=CaseSettleOutcome.LATE)
    checked = check_orders(context, case, request)
    if checked.refused is not None:
        return _left(context, name, request, CaseReason.NO_GRANT, checked)
    if settle_case(
        context.transaction,
        name,
        _judgement(context, request, checked, settled=True),
        context.now,
        keep_until=checked.keep_until,
    ):
        return CaseSettleReply(outcome=CaseSettleOutcome.SETTLED)
    return CaseSettleReply(outcome=CaseSettleOutcome.LATE)


def _left(
    context: StepContext,
    name: CaseName,
    request: CaseSettleRequest,
    reason: CaseReason,
    checked: CheckedOrders = NO_ORDERS,
) -> CaseSettleReply:
    """End the judgement with the case the user's, closed at once when they wrote in
    that session while the judge worked (D5)."""
    transaction, now = context.transaction, context.now
    judgement = (
        Judgement(
            cost_usd=request.cost_usd,
            seconds=request.seconds,
            look_ups=request.look_ups,
        )
        if reason in _NOTHING_KEPT
        else _judgement(context, request, checked, settled=False)
    )
    found = leave_case(
        transaction,
        name,
        judgement,
        reason,
        detail=_detail(request, reason, checked),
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


def _detail(
    request: CaseSettleRequest, reason: CaseReason, checked: CheckedOrders
) -> str | None:
    """What went wrong with the judgement; ``None`` when nothing did."""
    if reason is CaseReason.MODEL_FAILED:
        return request.text
    if reason is CaseReason.NO_GRANT:
        return checked.refused
    if reason in (CaseReason.UNCLEAR, CaseReason.CHECK_FAILED):
        return request.detail
    return None


def _judgement(
    context: StepContext,
    request: CaseSettleRequest,
    checked: CheckedOrders,
    *,
    settled: bool,
) -> Judgement:
    # A question that the judge left with no word of what it needs is a decision.
    left = request.verdict is CaseVerdict.FOR_PM
    needs = request.needs or CaseNeeds.DECISION if left else None
    return Judgement(
        decision=request.text,
        based_on=basis_of(context, request, checked.grants, settled=settled),
        cost_usd=request.cost_usd,
        seconds=request.seconds,
        look_ups=request.look_ups,
        orders=checked.orders,
        needs=needs,
        question=request.question,
        recommendation=request.recommendation,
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
