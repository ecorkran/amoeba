"""``inbox``: a member's requests and notes, and what changed since a delivery number
(slice 240, D7; slice 243, D4).

One read transaction: no write, no read marker, no sweep. Every read applies
``effective_state``, so an open request past its expiry shows ``expired`` at once. The
caller keeps ``as_of_seq`` and passes it back as ``since``, so two worktrees of one
member each see every delivery after their own point.

What the user wrote on Amoeba's page is there for the one session it was written to
(slice 386, D3), and so is a notice of Amoeba's (slice 324, D7): the session, its member
and its machine must all be the message's.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from pydantic import ValidationError

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.message_document import declared_text
from amoeba.operations.message_member import Refusal, caller_of
from amoeba.operations.message_models import InboxOutcome, InboxRequest
from amoeba.operations.message_results import (
    DeliveryView,
    InboxResult,
    NoteView,
    RequestDirection,
    RequestView,
)
from amoeba.operations.notice_view import AmoebaNoticeView
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode, validation_problems
from amoeba.operations.said import attached_said
from amoeba.operations.user_message_models import USER_NOTICE, user_message_view
from amoeba.store.deliveries import deliveries_since, highest_assigned_seq
from amoeba.store.machines import acting_machine_name
from amoeba.store.messages import requests_changed_since, requests_of
from amoeba.store.models import Message
from amoeba.store.notes import received_notes
from amoeba.store.session_notices import SessionNotice, notices_of_session
from amoeba.store.store import Store, Transaction
from amoeba.store.user_messages import (
    UserMessage,
    is_addressed_to,
    user_messages_of_session,
    user_state,
)
from amoeba.store.vocabulary import UserMessageState

__all__ = ["InboxResult", "inbox"]


def inbox(
    store: Store,
    document: object,
    *,
    here: HereCaller | HereNotAProject,
    clock: Callable[[], datetime],
    stale_seconds: float,
    session_id: str | None = None,
) -> InboxResult:
    """The inbox of the member whose checkout ``here`` is, and of the session
    ``session_id`` when one is calling. ``stale_seconds`` is how old a live session's
    last heartbeat may be.

    Raises:
        StoreError: The store cannot be used.
    """
    now = clock()
    caller = caller_of(store, here, declared_text(document, "member"))
    if isinstance(caller, Refusal):
        return InboxResult.rejected(caller.code, (caller.detail,), since=None)
    try:
        request = InboxRequest.model_validate(document)
    except ValidationError as error:
        return InboxResult.rejected(
            RejectCode.MALFORMED, validation_problems(error), since=None
        )
    with store.read() as transaction:
        reader = _Reader(caller.member_id, session_id, stale_seconds)
        return _read(transaction, reader, request, now)


@dataclass(frozen=True)
class _Reader:
    """Whose inbox it is."""

    member: str
    #: ``None`` when no session is calling.
    session_id: str | None
    stale_seconds: float


def _read(
    transaction: Transaction, reader: _Reader, request: InboxRequest, now: datetime
) -> InboxResult:
    member = reader.member
    as_of_seq = highest_assigned_seq(transaction)
    since = request.since
    if since is not None and since > as_of_seq:
        detail = (
            f"since {since} is beyond the last record, {as_of_seq}; "
            "call inbox without since"
        )
        return InboxResult.rejected(
            RejectCode.BEYOND_LAST_RECORD, (detail,), since=since
        )
    if since is None:
        held = requests_of(transaction, member)
        deliveries = ()
    else:
        held = requests_changed_since(transaction, member, since, now)
        deliveries = deliveries_since(transaction, member, reader.session_id, since)
    # Notes come through the member's own deliveries, so ``deliveries`` already holds
    # each note's ``sent`` row when ``since`` is given.
    notes = received_notes(transaction, member, since)
    own = _own_messages(transaction, reader, now)
    notices = _own_notices(transaction, reader, since)
    # A delivery that names the session is of one of its own messages or notices, or,
    # from another machine that sent the same id, of none it may see.
    own_ids = {each.message_id for each in (*own, *notices)}
    deliveries = tuple(
        item
        for item in deliveries
        if item.session_id is None or item.message_id in own_ids
    )
    if since is not None:
        own = _changed(own, {item.message_id for item in deliveries}, now)
    return InboxResult(
        outcome=InboxOutcome.LISTED,
        notice=QUOTED_DATA_NOTICE,
        rejection=None,
        member=member,
        since=since,
        as_of_seq=as_of_seq,
        requests=tuple(_view(transaction, message, member, now) for message in held),
        notes=tuple(
            NoteView.from_message(item.note, attached_said(transaction, item.note, now))
            for item in notes
        ),
        user_messages=tuple(
            user_message_view(transaction, message, now) for message in own
        ),
        user_notice=USER_NOTICE if own else None,
        amoeba_notices=tuple(AmoebaNoticeView.from_notice(item) for item in notices),
        deliveries=tuple(DeliveryView.from_delivery(item) for item in deliveries),
        problems=(),
    )


def _own_messages(
    transaction: Transaction, reader: _Reader, now: datetime
) -> tuple[UserMessage, ...]:
    """Every held message of the user's to the calling session, oldest first."""
    if reader.session_id is None:
        return ()
    held = user_messages_of_session(
        transaction, reader.session_id, None, now, reader.stale_seconds
    )
    machine = acting_machine_name(transaction)
    return tuple(
        message
        for message in reversed(held)
        if is_addressed_to(
            message,
            session_id=reader.session_id,
            member_id=reader.member,
            machine=machine,
        )
    )


def _own_notices(
    transaction: Transaction, reader: _Reader, since: int | None
) -> tuple[SessionNotice, ...]:
    """Amoeba's notices to the calling session, oldest first; with ``since``, those
    delivered after it."""
    if reader.session_id is None:
        return ()
    held = notices_of_session(transaction, reader.session_id, since)
    machine = acting_machine_name(transaction)
    return tuple(
        item
        for item in reversed(held)
        if is_addressed_to(
            item.notice,
            session_id=reader.session_id,
            member_id=reader.member,
            machine=machine,
        )
    )


def _changed(
    messages: tuple[UserMessage, ...], delivered: set[str], now: datetime
) -> tuple[UserMessage, ...]:
    """Those a delivery is about, and those past their expiry that no sweep has
    recorded, as ``requests_changed_since`` has it for requests."""
    return tuple(
        message
        for message in messages
        if message.message_id in delivered
        or (
            message.state is UserMessageState.OPEN
            and user_state(message, now) is UserMessageState.EXPIRED
        )
    )


def _view(
    transaction: Transaction, message: Message, member: str, now: datetime
) -> RequestView:
    direction = (
        RequestDirection.SENT
        if message.from_member == member
        else RequestDirection.RECEIVED
    )
    said = attached_said(transaction, message, now)
    return RequestView.from_message(message, now, direction, said)
