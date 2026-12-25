"""``session_report``: the hub side of a session's report (381, D1, D2, D4, D5)."""

from __future__ import annotations

from amoeba.config.user_config import UserConfig
from amoeba.operations.caller import find_caller
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_report import (
    SessionReportOutcome,
    SessionReportReply,
    SessionReportRequest,
)
from amoeba.store.machines import acting_machine_id
from amoeba.store.models import Member, Session
from amoeba.store.session_reports import (
    add_report,
    highest_hook_order,
    newest_reports,
)
from amoeba.store.sessions import live_own_session, live_session_of_client
from amoeba.store.store import Transaction
from amoeba.store.vocabulary import ReportSource, SessionState


def session_report(
    context: StepContext, request: SessionReportRequest
) -> SessionReportReply:
    """The step ``session_report``. Only ``recorded`` writes. The session is looked
    for first: an agent may have changed into a directory that is no member's."""
    session = _session_of(context, context.require_config(), request)
    if session is None:
        return SessionReportReply(outcome=_without_session(context, request))
    transaction = context.transaction
    from_hook = request.client_process is not None
    if from_hook and _superseded(transaction, session.session_id, request):
        return SessionReportReply(outcome=SessionReportOutcome.SUPERSEDED)
    add_report(
        transaction,
        session,
        state=request.state,
        line=request.line,
        source=ReportSource.HOOK if from_hook else ReportSource.AGENT,
        hook_order=request.hook_order,
        conversation_id=request.conversation,
        now=context.now,
    )
    return SessionReportReply(outcome=SessionReportOutcome.RECORDED)


def _session_of(
    context: StepContext, config: UserConfig, request: SessionReportRequest
) -> Session | None:
    """The acting machine's live session the report is for."""
    stale = config.session_stale_seconds
    if request.session_id is not None:
        return live_own_session(
            context.transaction, context.now, stale, request.session_id
        )
    if request.client_process is None:
        raise AssertionError("the request model lets neither be missing")
    return live_session_of_client(
        context.transaction, context.now, stale, request.client_process
    )


def _without_session(
    context: StepContext, request: SessionReportRequest
) -> SessionReportOutcome:
    """Why there is none: a hook's checkout that is no member's never has one."""
    if request.here is None:
        return SessionReportOutcome.NO_SESSION
    transaction = context.transaction
    caller = find_caller(transaction, acting_machine_id(transaction), request.here)
    if isinstance(caller, Member):
        return SessionReportOutcome.NO_SESSION
    return SessionReportOutcome.NOT_MEMBER


def _superseded(
    transaction: Transaction, session_id: str, request: SessionReportRequest
) -> bool:
    """Whether a hook's report came after a later hook's (D4), or says less than the
    ``waiting`` already shown (D5): the notification of a question dialog, whose
    question must stay, or an ``idle`` after the agent itself said it is waiting."""
    highest = highest_hook_order(transaction, session_id)
    if (
        highest is not None
        and request.hook_order is not None
        and request.hook_order <= highest
    ):
        return True
    newest = newest_reports(transaction, (session_id,)).get(session_id)
    if newest is None or newest.state is not SessionState.WAITING:
        return False
    if request.state is SessionState.IDLE:
        return newest.source is ReportSource.AGENT
    return request.state is SessionState.WAITING and request.line is None
