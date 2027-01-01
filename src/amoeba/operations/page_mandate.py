"""``give_mandate``: the user tells a session from its page to carry on with an
initiative (slice 325, D3).

Only the page can call it, as ``write_to_session``: no command, no tool and no machine
call has it. Code writes the sentence from what they picked, so no model reads it, and
one write transaction records it as their words, sends it to the session and gives the
mandate. A second press carries the same ``key`` and finds the first. The hub has no
checkout to check the numbers in: the machine does that at the first look at the plan.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Final

from pydantic import ValidationError

from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_texts import page_sentence
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.page_mandate_models import (
    GiveMandateOutcome,
    GiveMandateRejection,
    GiveMandateRequest,
    GiveMandateResult,
)
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.session_words import (
    SessionRefused,
    close_answered,
    send_to_session,
    session_to_write_to,
)
from amoeba.operations.sweep_times import sweep_times
from amoeba.operations.user_message_models import (
    WriteToSessionRejection,
    user_message_view,
)
from amoeba.store.case_sessions import conversation_of
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.checkouts import first_checkout_on
from amoeba.store.machines import machine_name
from amoeba.store.mandate_ends import give_mandate as store_mandate
from amoeba.store.mandate_rows import MandateStop, MandateTerms, WordsRead
from amoeba.store.mandates import carried_by, given_with
from amoeba.store.said import newest_entry_up_to
from amoeba.store.sessions import session_machine_id
from amoeba.store.user_messages import user_message_by_key
from amoeba.store.vocabulary import Door

if TYPE_CHECKING:
    from amoeba.config.user_config import UserConfig
    from amoeba.operations.served_types import ServedEdges
    from amoeba.store.models import Session
    from amoeba.store.store import Store, Transaction
    from amoeba.store.user_messages import UserMessage

_REFUSED_AS: Final = {
    WriteToSessionRejection.NO_SUCH_SESSION: GiveMandateRejection.NO_SUCH_SESSION,
    WriteToSessionRejection.SESSION_BEHIND: GiveMandateRejection.SESSION_BEHIND,
}


@dataclass(frozen=True)
class _Refused:
    code: GiveMandateRejection
    problem: str


@dataclass(frozen=True)
class _Carrier:
    """The session that is told, and where it would carry on."""

    session: Session
    conversation: str
    machine: str
    directory: str


def give_mandate(
    store: Store, document: object, edges: ServedEdges
) -> GiveMandateResult:
    """Give the mandate that ``document`` describes. A rejection records nothing.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = GiveMandateRequest.model_validate(document)
    except ValidationError as error:
        return GiveMandateResult.rejected(
            GiveMandateRejection.MALFORMED, *validation_problems(error)
        )
    config = edges.load_config()
    now, stale_seconds = edges.clock(), config.session_stale_seconds
    with store.write() as transaction:
        sent = user_message_by_key(transaction, request.key, now, stale_seconds)
        if sent is None:
            # First, so that a mandate whose time is over makes no session busy.
            sweep_cases(transaction, now, sweep_times(config))
            carrier = _carrier(transaction, request, now, config, edges.door_version)
            if isinstance(carrier, _Refused):
                return GiveMandateResult.rejected(carrier.code, carrier.problem)
            sent = _give(transaction, config, request, carrier, now)
        given = given_with(transaction, sent.said_id)
        if given is None:
            return GiveMandateResult.rejected(
                GiveMandateRejection.MALFORMED, "key: a message was sent with it"
            )
        return GiveMandateResult(
            outcome=GiveMandateOutcome.GIVEN,
            mandate=mandate_view(transaction, given, now, stale_seconds),
            message=user_message_view(transaction, sent, now),
        )


def _carrier(
    transaction: Transaction,
    request: GiveMandateRequest,
    now: datetime,
    config: UserConfig,
    door_version: int,
) -> _Carrier | _Refused:
    session = session_to_write_to(
        transaction, request.session, now, config.session_stale_seconds, door_version
    )
    if isinstance(session, SessionRefused):
        return _Refused(_REFUSED_AS[session.code], session.problem)
    conversation = conversation_of(transaction, session.session_id)
    if conversation is None:
        return _Refused(
            GiveMandateRejection.NO_CONVERSATION,
            "no hook reports for this session, so nothing would give it a step: run "
            "`amoeba init` on its machine and restart it",
        )
    busy = carried_by(transaction, conversation)
    its_own = (session.member_id, request.initiative)
    if busy is not None and (busy.terms.member_id, busy.terms.initiative) != its_own:
        return _Refused(
            GiveMandateRejection.SESSION_BUSY,
            f"the session carries initiative {busy.terms.initiative} already, as "
            f"mandate {busy.mandate_id}: stop that first",
        )
    machine = session_machine_id(transaction, session.session_id)
    if machine is None:
        raise AssertionError("a live session has a machine")
    name = machine_name(transaction, machine)
    checkout = first_checkout_on(transaction, session.member_id, machine)
    if checkout is None:
        return _Refused(
            GiveMandateRejection.NO_CHECKOUT,
            f"the session's project has no checkout on {name}: register it there "
            "with `amoeba add`",
        )
    return _Carrier(session, conversation, name, checkout.path)


def _give(
    transaction: Transaction,
    config: UserConfig,
    request: GiveMandateRequest,
    carrier: _Carrier,
    now: datetime,
) -> UserMessage:
    parts = request.parts()
    sentence = page_sentence(parts)
    sent = send_to_session(
        transaction, config, carrier.session, sentence, None, request.key, now
    )
    close_answered(transaction, config, sent, now)
    conversation, said = carrier.conversation, sent.said_id
    store_mandate(
        transaction,
        _terms(parts, carrier, sent),
        WordsRead(
            entry=newest_entry_up_to(transaction, conversation, said, now),
            page_said=said,
        ),
        first_said=said,
        steps_left=None,
        now=now,
        closes_at=now + timedelta(days=config.case_open_days),
    )
    return sent


def _terms(parts: MandateParts, carrier: _Carrier, sent: UserMessage) -> MandateTerms:
    return MandateTerms(
        member_id=carrier.session.member_id,
        initiative=parts.initiative,
        directory=carrier.directory,
        machine=carrier.machine,
        conversation_id=carrier.conversation,
        order=parts.order,
        through=parts.through,
        last_slice=parts.last_slice,
        stops=tuple(MandateStop(stop.slice, stop.phase) for stop in parts.stops),
        conditions=(),
        said_ids=(sent.said_id,),
        words=sent.text,
        given_via=Door.PAGE,
    )
