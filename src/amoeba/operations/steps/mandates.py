"""The steps that give a mandate (slice 325, D2).

``mandate_terms`` says why there can be none, or gives what the reading of the user's
words needs. ``mandate_give`` looks again, since a model was asked in between, and
writes it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Final

from amoeba.operations.caller import NotAProject, NotInProgram, find_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.mandate_models import CarryOnRejection, MandateView
from amoeba.operations.mandate_parts import MandateParts, parts_of
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.steps.models_mandates import (
    MandateGiveReply,
    MandateGiveRequest,
    MandateRefused,
    MandateTermsReply,
    MandateTermsRequest,
    ReadingLimits,
)
from amoeba.operations.steps.models_mandates import MandateTerms as TermsToRead
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_sessions import conversation_told, session_in
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.checkouts import checkout_at, first_checkout_on
from amoeba.store.machines import acting_machine_id, machine_id_by_name, machine_name
from amoeba.store.mandate_ends import give_mandate
from amoeba.store.mandate_rows import Mandate, MandateStop, MandateTerms, WordsRead
from amoeba.store.mandate_values import MandateState
from amoeba.store.mandates import carried_by, get_mandate, given_with
from amoeba.store.said import SaidRecord, get_said, newest_entry_up_to
from amoeba.store.sessions import session_machine_id

if TYPE_CHECKING:
    from amoeba.config.user_config import UserConfig
    from amoeba.operations.steps.context import StepContext

#: Between the texts of two records.
_BETWEEN_RECORDS: Final = "\n"


@dataclass(frozen=True)
class _Asked:
    """What a mandate would be given with."""

    member_id: str
    #: The records, oldest first, and the lowest that gave no mandate yet.
    records: tuple[SaidRecord, ...]
    first_said: int
    conversation: str
    machine: str
    directory: str


def mandate_terms(
    context: StepContext, request: MandateTermsRequest
) -> MandateTermsReply:
    """The step ``mandate_terms``."""
    asked = _asked(context, request)
    if isinstance(asked, MandateRefused):
        return MandateTermsReply(refused=asked)
    if isinstance(asked, Mandate):
        return MandateTermsReply(given=_view(context, asked))
    return MandateTermsReply(
        terms=TermsToRead(
            records=tuple(map(SaidRecordView.from_record, asked.records)),
            conversation=asked.conversation,
            limits=reading_limits(context.require_config()),
        )
    )


def mandate_give(context: StepContext, request: MandateGiveRequest) -> MandateGiveReply:
    """The step ``mandate_give``. The mandate begins after the newest record that it is
    given with: what the user wrote later is read at the first look."""
    transaction, now = context.transaction, context.now
    config = context.require_config()
    # First, so that one whose time is over makes no session busy.
    sweep_cases(transaction, now, sweep_times(config))
    asked = _asked(context, request)
    if isinstance(asked, MandateRefused):
        return MandateGiveReply(refused=asked)
    if isinstance(asked, Mandate):
        return MandateGiveReply(mandate=_view(context, asked), unchanged=True)
    newest = asked.records[-1].id
    number = give_mandate(
        transaction,
        _terms(asked, request),
        WordsRead(
            entry=newest_entry_up_to(transaction, asked.conversation, newest, now),
            page_said=newest,
        ),
        first_said=asked.first_said,
        steps_left=request.steps_left,
        now=now,
        closes_at=now + timedelta(days=config.case_open_days),
    )
    given = get_mandate(transaction, number)
    if given is None:
        raise AssertionError("the mandate just given is not there")
    return MandateGiveReply(mandate=_view(context, given))


def reading_limits(config: UserConfig) -> ReadingLimits:
    """The check's model and limits, which the readings of the user's words have too."""
    return ReadingLimits(
        model=config.judge_check_model,
        seconds=config.judge_turn_seconds,
        max_cost_usd=config.judge_max_cost_usd,
    )


def _view(context: StepContext, mandate: Mandate) -> MandateView:
    stale_seconds = context.require_config().session_stale_seconds
    return mandate_view(context.transaction, mandate, context.now, stale_seconds)


def _terms(asked: _Asked, request: MandateGiveRequest) -> MandateTerms:
    parts = request.parts
    return MandateTerms(
        member_id=asked.member_id,
        initiative=parts.initiative,
        directory=asked.directory,
        machine=asked.machine,
        conversation_id=asked.conversation,
        order=parts.order,
        through=parts.through,
        last_slice=parts.last_slice,
        stops=tuple(MandateStop(stop.slice, stop.phase) for stop in parts.stops),
        conditions=parts.conditions,
        said_ids=tuple(record.id for record in asked.records),
        words=_BETWEEN_RECORDS.join(record.text for record in asked.records),
        given_via=request.via,
    )


# --- Why there can be none ---------------------------------------------------------


def _asked(
    context: StepContext, request: MandateTermsRequest
) -> _Asked | Mandate | MandateRefused:
    """What the mandate would be given with, the one that the same call gave before, or
    why there can be none."""
    transaction = context.transaction
    acting = acting_machine_id(transaction)
    caller = find_caller(transaction, acting, request.here)
    if isinstance(caller, (NotAProject, NotInProgram)):
        return MandateRefused(
            rejection=CarryOnRejection.NOT_A_MEMBER,
            problem="this directory is not a member's checkout: call from the repo "
            "whose initiative it is, or register it with `amoeba add`",
        )
    records = _records(context, request.said)
    if isinstance(records, MandateRefused):
        return records
    first_said = _first_unused(context, records, caller.project_id, request.parts)
    if not isinstance(first_said, int):
        return first_said
    conversation = _conversation(context, records)
    if isinstance(conversation, MandateRefused):
        return conversation
    busy = carried_by(transaction, conversation)
    if (
        busy is not None
        and busy.closes_at > context.now
        and not _is_for(busy, caller.project_id, request.parts)
    ):
        return MandateRefused(
            rejection=CarryOnRejection.SESSION_BUSY,
            problem=f"the session carries initiative {busy.terms.initiative} already, "
            f"as mandate {busy.mandate_id}: a session carries one at a time",
        )
    place = _place(context, request.here, caller.project_id, conversation, records)
    if isinstance(place, MandateRefused):
        return place
    machine, directory = place
    return _Asked(
        member_id=caller.project_id,
        records=records,
        first_said=first_said,
        conversation=conversation,
        machine=machine,
        directory=directory,
    )


def _records(
    context: StepContext, numbers: Sequence[int]
) -> tuple[SaidRecord, ...] | MandateRefused:
    records: list[SaidRecord] = []
    for number in sorted(set(numbers)):
        record = get_said(context.transaction, number, context.now)
        if record is None:
            return _no_record(
                f"there is no record {number}, or it has expired. One is written a "
                "moment after the user sends the message: if it was just sent, try "
                "again in a few seconds",
            )
        records.append(record)
    return tuple(records)


def _no_record(problem: str) -> MandateRefused:
    return MandateRefused(rejection=CarryOnRejection.NO_SUCH_RECORD, problem=problem)


def _first_unused(
    context: StepContext,
    records: Sequence[SaidRecord],
    member_id: str,
    parts: MandateParts,
) -> int | Mandate | MandateRefused:
    """The lowest record that gave no mandate yet. One that did can be named again only
    while its mandate goes on, beside newer words that change it. The mandate itself
    when the call is the one that gave it."""
    numbers = {record.id for record in records}
    used = {
        number: mandate
        for number in numbers
        if (mandate := given_with(context.transaction, number)) is not None
    }
    if not used:
        return min(numbers)
    newest = max(used.values(), key=lambda mandate: mandate.mandate_id)
    goes_on = newest.state is not MandateState.ENDED and newest.closes_at > context.now
    if goes_on and _is_for(newest, member_id, parts):
        its_own = set(newest.terms.said_ids)
        if numbers <= its_own and parts.same_as(parts_of(newest.terms)):
            return newest
        if not numbers <= its_own and used.keys() <= its_own:
            return min(numbers - its_own)
    return MandateRefused(
        rejection=CarryOnRejection.RECORD_USED,
        problem=f"mandate {newest.mandate_id} was given with these words already"
        + (
            ". To change it, name the user's newer words too"
            if goes_on
            else ", and has ended. It takes new words of the user's to carry on again"
        ),
    )


def _is_for(mandate: Mandate, member_id: str, parts: MandateParts) -> bool:
    terms = mandate.terms
    return (terms.member_id, terms.initiative) == (member_id, parts.initiative)


def _conversation(
    context: StepContext, records: Sequence[SaidRecord]
) -> str | MandateRefused:
    """The one conversation that every record is of."""
    told: set[str] = set()
    for record in records:
        conversation = conversation_told(context.transaction, record)
        if conversation is None:
            return _no_record(
                f"record {record.id} was written on Amoeba's page to no session, or to "
                "one that no hook reports for, so no session was told to carry on",
            )
        told.add(conversation)
    if len(told) > 1:
        numbers = ", ".join(str(record.id) for record in records)
        return MandateRefused(
            rejection=CarryOnRejection.MALFORMED,
            problem=f"said: the records {numbers} are of more than one session, and "
            "one session carries the initiative",
        )
    return told.pop()


def _place(
    context: StepContext,
    here: HereCaller | HereNotAProject,
    member_id: str,
    conversation: str,
    records: Sequence[SaidRecord],
) -> tuple[str, str] | MandateRefused:
    """The machine that the conversation is on, and the member's checkout there: the
    caller's own when that is the machine it calls from."""
    transaction = context.transaction
    session = session_in(transaction, conversation)
    machine = None if session is None else session_machine_id(transaction, session)
    if machine is None:
        # No session is known: the words were typed on the machine their record names.
        names = [record.machine for record in records if record.machine is not None]
        machine = machine_id_by_name(transaction, names[-1]) if names else None
    if machine is None:
        return _no_record("the machine of the session that was told is not known")
    acting = acting_machine_id(transaction)
    checkout = (
        checkout_at(transaction, acting, here.project_id)
        if machine == acting and isinstance(here, HereCaller)
        else first_checkout_on(transaction, member_id, machine)
    )
    name = machine_name(transaction, machine)
    if checkout is None:
        return MandateRefused(
            rejection=CarryOnRejection.NOT_A_MEMBER,
            problem=f"this project has no checkout on {name}, where the session runs "
            "that was told to carry on: register it there with `amoeba add`",
        )
    return name, checkout.path
