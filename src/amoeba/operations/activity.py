"""``activity``: what happened across every repo and machine, newest first (slice 384).

It only reads, in one transaction, and gives every caller the same document: any joined
machine may read all of it, as with ``session`` (D7).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from pydantic import ValidationError

from amoeba.operations.activity_lines import People, line_view
from amoeba.operations.activity_models import (
    ActivityOutcome,
    ActivityRejection,
    ActivityRequest,
    ActivityResult,
)
from amoeba.operations.activity_record import record_of, shows_attached_words
from amoeba.operations.caller import find_member_for_removal
from amoeba.operations.quoted_data import notice_of
from amoeba.operations.reject_codes import unknown_program_problem, validation_problems
from amoeba.store.activity import (
    ACTIVITY_SCAN_LIMIT,
    ActivityFilter,
    machine_is_known,
    read_activity,
)
from amoeba.store.activity_position import ActivityKey, record_text
from amoeba.store.decisions import unread_records
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityKind

#: How many lines a result holds.
ACTIVITY_PAGE_SIZE: Final = 50
#: The kinds that show the user's words, which have a notice of their own.
_SAID_KINDS: Final = frozenset(
    {ActivityKind.SAID, ActivityKind.MESSAGE, ActivityKind.CASE}
)
#: The kinds that show no text another agent wrote: the PM's rulings, a wake's outcome,
#: and recorded words, whose own notice covers the question. A message has the agent's
#: answer too and a case the agent's question, so they are not among them.
_NOT_QUOTED: Final = frozenset(
    {ActivityKind.STANDING, ActivityKind.WAKE, ActivityKind.SAID}
)


@dataclass(frozen=True)
class _Unknown:
    """A field that names nothing Amoeba knows."""

    rejection: ActivityRejection
    problem: str


def activity(
    store: Store,
    document: object,
    clock: Callable[[], datetime],
    *,
    stale_seconds: float,
) -> ActivityResult:
    """The lines, or the one record, ``document`` asks for. ``stale_seconds`` says
    which sessions are live, which the state of a message to one depends on.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = ActivityRequest.model_validate(document)
    except ValidationError as error:
        return _rejected(ActivityRejection.MALFORMED, *validation_problems(error))
    now = clock()
    with store.read() as transaction:
        if request.record_key is not None:
            return _show(transaction, *request.record_key, now, stale_seconds)
        narrowed = _filter(transaction, request)
        if isinstance(narrowed, _Unknown):
            return _rejected(narrowed.rejection, narrowed.problem)
        return _list(transaction, request, narrowed, now, stale_seconds)


def notice_for(kinds: Iterable[ActivityKind]) -> str | None:
    """What a reader is told of the texts of records of these kinds (240 D11, 271
    D8)."""
    shown = set(kinds)
    return notice_of(
        agents_text=bool(shown - _NOT_QUOTED), users_words=bool(shown & _SAID_KINDS)
    )


def _rejected(rejection: ActivityRejection, *problems: str) -> ActivityResult:
    return ActivityResult(
        outcome=ActivityOutcome.REJECTED, rejection=rejection, problems=problems
    )


def _show(
    transaction: Transaction,
    kind: ActivityKind,
    key: ActivityKey,
    now: datetime,
    stale_seconds: float,
) -> ActivityResult:
    record = record_of(transaction, kind, key, now, stale_seconds)
    if record is None:
        return _rejected(
            ActivityRejection.NO_SUCH_RECORD,
            f"nothing is kept as {record_text(kind, key)}: "
            "it was never given, or it was withdrawn or has expired",
        )
    return ActivityResult(
        outcome=ActivityOutcome.SHOWN,
        notice=notice_for(
            (kind, ActivityKind.SAID) if shows_attached_words(record) else (kind,)
        ),
        record=record,
    )


def _list(
    transaction: Transaction,
    request: ActivityRequest,
    narrowed: ActivityFilter,
    now: datetime,
    stale_seconds: float,
) -> ActivityResult:
    page = read_activity(
        transaction,
        now=now,
        stale_seconds=stale_seconds,
        narrowed=narrowed,
        before=request.position,
        page_size=ACTIVITY_PAGE_SIZE,
        scan_limit=ACTIVITY_SCAN_LIMIT,
    )
    people = People(transaction)
    unread = narrowed.unread
    # Only of a list that leaves none out.
    whole = unread if request.is_all_unread else None
    return ActivityResult(
        outcome=ActivityOutcome.LISTED,
        notice=notice_for(line.kind for line in page.lines),
        lines=tuple(line_view(line, people, now) for line in page.lines),
        next=None if page.next is None else page.next.to_text(),
        marker=None if unread is None else unread.answers.marker,
        cases_marker=None if unread is None else unread.cases.marker,
        unread_count=None if unread is None else unread.count,
        read_through=None if whole is None else whole.answers.highest,
        cases_read_through=None if whole is None else whole.cases.highest,
    )


def _filter(
    transaction: Transaction, request: ActivityRequest
) -> ActivityFilter | _Unknown:
    if request.program is not None:
        unknown = unknown_program_problem(transaction, request.program)
        if unknown is not None:
            return _Unknown(ActivityRejection.UNKNOWN_PROGRAM, unknown)
    member_id = None
    if request.member is not None:
        member = find_member_for_removal(transaction, request.member)
        if member is None:
            return _Unknown(
                ActivityRejection.UNKNOWN_MEMBER,
                f"no member has the name or id {request.member!r}; "
                "a removed member is found by its id only",
            )
        member_id = member.settings.project_id
    if request.machine is not None and not machine_is_known(
        transaction, request.machine
    ):
        return _Unknown(
            ActivityRejection.UNKNOWN_MACHINE,
            f"no machine is registered as {request.machine!r}, "
            "and nothing kept names it",
        )
    return ActivityFilter(
        kind=request.kind,
        program=request.program,
        member=member_id,
        machine=request.machine,
        unread=None if request.unread is None else unread_records(transaction),
    )
