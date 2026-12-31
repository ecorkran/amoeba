"""``reply`` to a message the user wrote on Amoeba's page (slice 386, D3).

``reply`` comes here by the id, before any request is loaded. Only the session the
message names may answer it, with the one action ``answer``, and the first answer wins.
One write transaction sweeps, checks and writes. The answer has no delivery: the user
reads it on the page.
"""

from __future__ import annotations

from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.message_member import Refusal
from amoeba.operations.message_models import ReplyAction, ReplyOutcome, ReplyRequest
from amoeba.operations.message_rejection import record_in_transaction
from amoeba.operations.message_results import ReplyResult
from amoeba.operations.names import OperationName
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.sweep_times import sweep_times
from amoeba.operations.user_message_models import user_message_view
from amoeba.store.machines import acting_machine_name
from amoeba.store.message_sweep import sweep
from amoeba.store.store import Store
from amoeba.store.user_messages import (
    UserMessage,
    change_user_message,
    is_addressed_to,
    user_message,
    user_state,
)
from amoeba.store.vocabulary import UserMessageState


def reply_to_user_message(
    store: Store,
    config: UserConfig,
    request: ReplyRequest,
    *,
    caller: str,
    session_id: str | None,
    now: datetime,
) -> ReplyResult:
    """Store the answer of the session ``session_id``, or refuse it.

    Raises:
        StoreError: The store cannot be used.
    """
    stale_seconds = config.session_stale_seconds
    with store.write() as transaction:
        sweep(transaction, now, config.prune_after_days, sweep_times(config))
        message = user_message(transaction, request.id, now, stale_seconds)
        is_own = message is not None and is_addressed_to(
            message,
            session_id=session_id,
            member_id=caller,
            machine=acting_machine_name(transaction),
        )
        problem = _problem(message, request, caller, now, is_own=is_own)
        if problem is not None:
            record_in_transaction(
                transaction,
                caller,
                OperationName.REPLY.value,
                now,
                to_ref=None,
                message_id=request.id,
                parent_id=None,
                code=problem.code,
                detail=problem.detail,
            )
            return ReplyResult.rejected(problem.code, (problem.detail,))
        if message is None:
            raise AssertionError("a reply with no problem has a message")
        answered = change_user_message(
            transaction, message, UserMessageState.ANSWERED, now, answer=request.text
        )
        return ReplyResult(
            outcome=ReplyOutcome.APPLIED,
            notice=QUOTED_DATA_NOTICE,
            rejection=None,
            request=None,
            user_message=user_message_view(transaction, answered, now),
            problems=(),
        )


def _problem(
    message: UserMessage | None,
    request: ReplyRequest,
    caller: str,
    now: datetime,
    *,
    is_own: bool,
) -> Refusal | None:
    """Why this reply is refused, or ``None``: whose message it is comes first, so
    another session learns nothing of its state."""
    if message is None:
        return _refusal(
            RejectCode.UNKNOWN_REQUEST,
            f"no message has the id {request.id!r}",
            caller,
        )
    if not is_own:
        return _refusal(
            RejectCode.NOT_ADDRESSEE,
            f"{request.id!r} was written by the user to one session, which answers it "
            "with its own `reply` tool",
            caller,
        )
    if request.action is not ReplyAction.ANSWER:
        return _refusal(
            RejectCode.NOT_APPLICABLE,
            f"{request.id!r} is a message of the user's: its one action is "
            f"`{ReplyAction.ANSWER.value}`, with text",
            caller,
        )
    state = user_state(message, now)
    if state in (UserMessageState.OPEN, UserMessageState.UNDELIVERED):
        return None
    return _refusal(
        RejectCode.NOT_APPLICABLE, f"{request.id!r} is already {state.value}", caller
    )


def _refusal(code: RejectCode, detail: str, caller: str) -> Refusal:
    return Refusal(code, detail, record_under=caller)
