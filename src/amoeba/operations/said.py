"""``said``: read the record of what the user typed or chose (slice 271, D4, D5).

One record by number, a session's newest records, or the newest written from the
caller's project on the calling machine. It deletes what has expired before it reads,
so it runs in a write transaction.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Final

from pydantic import ValidationError

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.said_models import (
    SAID_LIST_LIMIT,
    SAID_NOTICE,
    AttachedSaid,
    SaidOutcome,
    SaidRecordView,
    SaidRejection,
    SaidRequest,
    SaidResult,
)
from amoeba.store.machines import acting_machine_name
from amoeba.store.models import Message
from amoeba.store.said import (
    SaidRecord,
    delete_expired_said,
    get_said,
    highest_said_number,
    said_at_place,
    said_of_session,
)
from amoeba.store.store import Store, Transaction

_NOT_A_PROJECT_HELP: Final = "give --session or a record number"


def needs_here(document: object) -> bool:
    """Whether ``document`` asks for the caller's project's records: only that form
    gathers the caller."""
    try:
        request = SaidRequest.model_validate(document)
    except ValidationError:
        return False  # said rejects it as malformed, and needs no gather
    return request.number is None and request.session is None


def said(
    store: Store,
    document: object,
    here: HereCaller | HereNotAProject | None,
    clock: Callable[[], datetime],
) -> SaidResult:
    """What ``document`` asks for. ``here`` is the caller, given for the form
    :func:`needs_here` names.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = SaidRequest.model_validate(document)
    except ValidationError as error:
        return SaidResult(
            outcome=SaidOutcome.REJECTED,
            rejection=SaidRejection.MALFORMED,
            problems=validation_problems(error),
        )
    now = clock()
    with store.write() as transaction:
        delete_expired_said(transaction, now)
        if request.number is not None:
            return _one(transaction, request.number, now)
        if request.session is not None:
            return _listed(
                said_of_session(transaction, request.session, now, SAID_LIST_LIMIT)
            )
        return _of_project(transaction, here, now)


def named_record(
    transaction: Transaction, number: int, now: datetime
) -> SaidRecord | str:
    """The record a ``send`` names (D6), or why it cannot be named: a refusal's
    detail."""
    record = get_said(transaction, number, now)
    if record is None:
        return (
            f"no record has the number {number}, or it has expired; "
            "`amoeba said` lists the records of this project"
        )
    return record


def attached_said(
    transaction: Transaction, message: Message, now: datetime
) -> AttachedSaid | None:
    """The ``said`` of ``message``'s view (D6): ``None`` when it names no record,
    expired when the record is gone, past its time, or of another entry."""
    if message.said_id is None:
        return None
    record = get_said(transaction, message.said_id, now)
    if record is None or record.entry_uuid != message.said_entry_uuid:
        return AttachedSaid.expired(message.said_id)
    return AttachedSaid.shown(record)


def _one(transaction: Transaction, number: int, now: datetime) -> SaidResult:
    record = get_said(transaction, number, now)
    if record is not None:
        return SaidResult(
            outcome=SaidOutcome.SHOWN,
            notice=SAID_NOTICE,
            number=number,
            record=SaidRecordView.from_record(record),
        )
    if number <= highest_said_number(transaction):
        return SaidResult(outcome=SaidOutcome.EXPIRED, number=number)
    return SaidResult(
        outcome=SaidOutcome.REJECTED,
        rejection=SaidRejection.NO_SUCH_RECORD,
        number=number,
        problems=(f"no record has the number {number}",),
    )


def _of_project(
    transaction: Transaction,
    here: HereCaller | HereNotAProject | None,
    now: datetime,
) -> SaidResult:
    if here is None:
        raise AssertionError("the list of a project needs the gathered caller")
    if isinstance(here, HereNotAProject):
        return SaidResult(
            outcome=SaidOutcome.REJECTED,
            rejection=SaidRejection.NOT_A_PROJECT,
            problems=(f"{here.not_a_project}; {_NOT_A_PROJECT_HELP}",),
        )
    machine = acting_machine_name(transaction)
    return _listed(
        said_at_place(transaction, machine, here.project_id, now, SAID_LIST_LIMIT)
    )


def _listed(records: list[SaidRecord]) -> SaidResult:
    return SaidResult(
        outcome=SaidOutcome.LISTED,
        notice=SAID_NOTICE if records else None,
        records=tuple(SaidRecordView.from_record(record) for record in records),
    )
