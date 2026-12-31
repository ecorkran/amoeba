"""The cases of the stand-in: each question an agent handed to the user (slice 320).

A case opens as ``judging``, or as the user's when nothing is judged, and
``case_ends`` holds how it ends. ``status_at`` is the one rule for what a case is at a
moment (D4): a judgement past its time is the user's, and one that waited too long is
closed, whether or not the sweep has recorded it. Every read here applies it.

Nothing here reads a clock or the config, and no error holds a case's texts.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_cases
from amoeba.store.case_values import (
    BasisKind,
    CaseClosedReason,
    CaseEntryPoint,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.errors import StoreRowError
from amoeba.store.machines import acting_machine_name
from amoeba.store.row_values import (
    decode_mapping_list,
    decode_string_list,
    decode_timestamp,
    encode_string_list,
    encode_timestamp,
    integer,
    optional_integer,
    optional_real,
    optional_text,
    optional_timestamp,
    optional_vocabulary,
    text,
    vocabulary,
)
from amoeba.store.vocabulary import Door

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


@dataclass(frozen=True)
class CaseRequest:
    """One of the user's messages, as the judge was shown it."""

    #: ``None`` when the transcript's entry has none.
    entry_uuid: str | None
    text: str
    cut: bool


@dataclass(frozen=True)
class CaseBasis:
    """One thing a decision rests on, with its words copied in."""

    kind: BasisKind
    #: The standing answer's or the record's number, or the look-up's in its case.
    #: ``None`` for what is no record: a rule, and Amoeba's own judgment.
    number: int | None
    given_at: datetime
    #: Empty for a rules file that was named with none of its words.
    text: str
    #: What the user answered; only for recorded words, and only when there was one.
    question: str | None
    #: The rules file's path; only for a rule.
    path: str | None = None


@dataclass(frozen=True)
class NewCase:
    """What the hook knows of a case before it has a number."""

    entry_point: CaseEntryPoint
    #: ``None`` for a directory in no member's checkout.
    member_id: str | None
    directory: str
    conversation_id: str
    asked: str
    message: str
    message_cut: bool
    #: Oldest first.
    requests: tuple[CaseRequest, ...]
    #: The user's entries the transcript already held (D5).
    seen_entries: tuple[str, ...]


@dataclass(frozen=True)
class MandateCase:
    """What Amoeba asks the user about a mandate (325, D7). No agent's message and no
    judgement is behind it."""

    mandate_id: int
    member_id: str
    #: The mandate's, whichever machine's call opens the case.
    machine: str
    directory: str
    conversation_id: str
    needs: CaseNeeds
    question: str
    recommendation: str | None


@dataclass(frozen=True)
class CaseStatus:
    """What a case is, why, and since when."""

    state: CaseState
    #: Set exactly for a case that is the user's or closed.
    reason: CaseReason | None
    #: Set exactly for a closed case.
    closed_reason: CaseClosedReason | None
    changed_at: datetime


@dataclass(frozen=True)
class Case:
    """A stored case: every column but the owner, with its status at the read's time."""

    case_id: int
    opening: NewCase
    #: The machine's name when opened; not a reference.
    machine: str
    status: CaseStatus
    #: What failed, or the agent's message when it declined.
    detail: str | None
    opened_at: datetime
    #: ``None`` for a case that was never to be judged.
    judge_by: datetime | None
    judged_at: datetime | None
    closes_at: datetime
    expires_at: datetime
    #: The judge's text: what it decided, or why it left the case to the user.
    decision: str | None
    based_on: tuple[CaseBasis, ...]
    #: Set once, when settled.
    decision_no: int | None
    model: str | None
    #: The model that checks what a decision orders (slice 323).
    check_model: str | None
    cost_usd: float | None
    seconds: float | None
    #: What the judge says the question needs of the user (324, D3); ``None`` for
    #: another verdict, and for a case from before slice 324.
    needs: CaseNeeds | None
    #: The question in one sentence, and what Amoeba would do.
    question: str | None
    recommendation: str | None
    closed_said: int | None
    #: The user's own words when there is a ``closed_said``, else the text that came
    #: through ``closed_via``.
    closed_words: str | None
    #: The door an answer, a dismissal or a message from the page came through.
    closed_via: Door | None
    #: Whether the answer was "Do this" on the page.
    took_recommendation: bool
    #: The mandate it is about; only for a case that Amoeba opened for one.
    mandate_id: int | None


def status_at(
    stored: CaseStatus, judge_by: datetime | None, closes_at: datetime, now: datetime
) -> CaseStatus:
    """What a case with the ``stored`` status is at ``now`` (D4). At the very moment
    a time falls due the later state holds, and it holds since that moment."""
    status = stored
    if status.state is CaseState.JUDGING and judge_by is not None and judge_by <= now:
        status = CaseStatus(CaseState.FOR_PM, CaseReason.NO_REPLY, None, judge_by)
    if status.state is CaseState.FOR_PM and closes_at <= now:
        status = CaseStatus(
            CaseState.CLOSED, status.reason, CaseClosedReason.AGED, closes_at
        )
    return status


def open_judging(  # noqa: PLR0913 - the case, its model, and one for each time
    transaction: Transaction,
    new: NewCase,
    model: str,
    *,
    check_model: str,
    now: datetime,
    judge_by: datetime,
    closes_at: datetime,
    expires_at: datetime,
) -> int:
    """The number of a new case that ``model`` is to judge before ``judge_by``, with
    ``check_model`` to check what it decides."""
    opening = (CaseState.JUDGING.value, None, model, check_model)
    times = (now, now, judge_by, closes_at, expires_at)
    return _insert(transaction, new, opening, times)


def open_for_pm(  # noqa: PLR0913 - the case, its reason, and one for each time
    transaction: Transaction,
    new: NewCase,
    reason: CaseReason,
    *,
    now: datetime,
    closes_at: datetime,
    expires_at: datetime,
) -> int:
    """The number of a new case nobody judges: it is the user's from the start."""
    opening = (CaseState.FOR_PM.value, reason.value, None, None)
    times = (now, now, None, closes_at, expires_at)
    return _insert(transaction, new, opening, times)


def open_mandate_case(  # noqa: PLR0913 - the case, its reason, and one for each time
    transaction: Transaction,
    new: MandateCase,
    reason: CaseReason,
    *,
    now: datetime,
    closes_at: datetime,
    expires_at: datetime,
) -> int:
    """The number of a new case about a mandate: the user's from the start, with the
    question and what Amoeba recommends."""
    opened = NewCase(
        entry_point=CaseEntryPoint.MANDATE,
        member_id=new.member_id,
        directory=new.directory,
        conversation_id=new.conversation_id,
        asked=new.question,
        message="",
        message_cut=False,
        requests=(),
        seen_entries=(),
    )
    opening = (CaseState.FOR_PM.value, reason.value, None, None)
    times = (now, now, None, closes_at, expires_at)
    asks = (new.needs.value, new.question, new.recommendation, new.mandate_id)
    return _insert(transaction, opened, opening, times, machine=new.machine, asks=asks)


def get_case(transaction: Transaction, case_id: int, now: datetime) -> Case | None:
    """The case with this number, as it is at ``now``."""
    row = transaction.execute(sql_cases.SELECT_CASE, (case_id,)).fetchone()
    return None if row is None else case_from_row(row, now)


def decided_cases(
    transaction: Transaction,
    now: datetime,
    *,
    after_no: int | None = None,
    since: str | None = None,
    program: str | None = None,
) -> tuple[Case, ...]:
    """The cases that were settled, those declined since too, by ``decision_no``: above
    ``after_no`` or decided at or after ``since`` (UTC text). ``program`` narrows to
    that program's members, a removed one by the rows it kept.

    Raises:
        ValueError: Not exactly one of ``after_no`` and ``since`` was given.
    """
    if (after_no is None) == (since is None):
        raise ValueError("give exactly one of after_no and since")
    statement = (
        sql_cases.SELECT_DECIDED_AFTER
        if after_no is not None
        else sql_cases.SELECT_DECIDED_SINCE
    )
    parameters: list[object] = [after_no if after_no is not None else since]
    if program is not None:
        statement += sql_cases.DECIDED_PROGRAM_CLAUSE
        parameters.append(program)
    rows = transaction.execute(
        statement + sql_cases.DECIDED_ORDER, parameters
    ).fetchall()
    return tuple(case_from_row(row, now) for row in rows)


def _insert(  # noqa: PLR0913 - the columns, in the groups their writers fill
    transaction: Transaction,
    new: NewCase,
    opening: tuple[str, str | None, str | None, str | None],
    times: tuple[datetime | None, ...],
    *,
    machine: str | None = None,
    asks: tuple[object, ...] = (None, None, None, None),
) -> int:
    """``machine`` is the acting one when none is given. ``asks`` is what
    the case needs, its question, what is recommended, and its mandate: null until a
    judgement says the first three."""
    # Asked for first, so a store with no caller names this table.
    owner_id = transaction.owner_for("cases")
    cursor = transaction.execute(
        sql_cases.INSERT_CASE,
        (
            new.entry_point.value,
            new.member_id,
            acting_machine_name(transaction) if machine is None else machine,
            new.directory,
            new.conversation_id,
            new.asked,
            new.message,
            int(new.message_cut),
            _encode_requests(new.requests),
            encode_string_list(new.seen_entries),
            *opening,
            *(None if time is None else encode_timestamp(time) for time in times),
            *asks,
            owner_id,
        ),
    )
    return integer(cursor.lastrowid, "cases.case_id")


def status_from(
    *, state: object, reason: object, closed_reason: object, changed_at: object
) -> CaseStatus:
    """The stored status, from the four columns that hold it."""
    return CaseStatus(
        state=vocabulary(state, CaseState, "cases.state"),
        reason=optional_vocabulary(reason, CaseReason, "cases.reason"),
        closed_reason=optional_vocabulary(
            closed_reason, CaseClosedReason, "cases.closed_reason"
        ),
        changed_at=decode_timestamp(changed_at, "cases.state_changed_at"),
    )


def case_from_row(row: Sequence[object], now: datetime) -> Case:
    """The case of a row selected as ``sql_cases.CASE_COLUMNS``, as it is at ``now``."""
    stored = status_from(
        state=row[11], reason=row[12], closed_reason=row[26], changed_at=row[14]
    )
    judge_by = optional_timestamp(row[16], "cases.judge_by")
    closes_at = decode_timestamp(row[18], "cases.closes_at")
    return Case(
        case_id=integer(row[0], "cases.case_id"),
        opening=_new_from_row(row),
        machine=text(row[3], "cases.machine"),
        status=status_at(stored, judge_by, closes_at, now),
        detail=optional_text(row[13], "cases.detail"),
        opened_at=decode_timestamp(row[15], "cases.opened_at"),
        judge_by=judge_by,
        judged_at=optional_timestamp(row[17], "cases.judged_at"),
        closes_at=closes_at,
        expires_at=decode_timestamp(row[19], "cases.expires_at"),
        decision=optional_text(row[20], "cases.decision"),
        based_on=_decode_basis(row[21]),
        decision_no=optional_integer(row[22], "cases.decision_no"),
        model=optional_text(row[23], "cases.model"),
        check_model=optional_text(row[29], "cases.check_model"),
        cost_usd=optional_real(row[24], "cases.cost_usd"),
        seconds=optional_real(row[25], "cases.seconds"),
        closed_said=optional_integer(row[27], "cases.closed_said"),
        closed_words=optional_text(row[28], "cases.closed_words"),
        needs=optional_vocabulary(row[30], CaseNeeds, "cases.needs"),
        question=optional_text(row[31], "cases.question"),
        recommendation=optional_text(row[32], "cases.recommendation"),
        closed_via=optional_vocabulary(row[33], Door, "cases.closed_via"),
        took_recommendation=bool(integer(row[34], "cases.took_recommendation")),
        mandate_id=optional_integer(row[35], "cases.mandate_id"),
    )


def _new_from_row(row: Sequence[object]) -> NewCase:
    return NewCase(
        entry_point=vocabulary(row[1], CaseEntryPoint, "cases.entry_point"),
        member_id=optional_text(row[2], "cases.member_id"),
        directory=text(row[4], "cases.directory"),
        conversation_id=text(row[5], "cases.conversation_id"),
        asked=text(row[6], "cases.asked"),
        message=text(row[7], "cases.message"),
        message_cut=bool(integer(row[8], "cases.message_cut")),
        requests=tuple(
            CaseRequest(
                entry_uuid=optional_text(item.get("entry_uuid"), "cases.requests"),
                text=text(item.get("text"), "cases.requests"),
                cut=bool(item.get("cut")),
            )
            for item in _items(row[9], "cases.requests")
        ),
        seen_entries=decode_string_list(row[10], "cases.seen_entries"),
    )


def _items(value: object, column: str) -> tuple[Mapping[str, object], ...]:
    try:
        return decode_mapping_list(value, column)
    except StoreRowError:
        # The shared reader quotes the value, which here is what the user and an
        # agent wrote.
        raise StoreRowError(f"{column} is not a JSON list of objects") from None


def _encode_requests(requests: tuple[CaseRequest, ...]) -> str:
    return json.dumps(
        [
            {"entry_uuid": item.entry_uuid, "text": item.text, "cut": item.cut}
            for item in requests
        ]
    )


def encode_basis(based_on: tuple[CaseBasis, ...]) -> str:
    """The JSON text stored for ``based_on``."""
    return json.dumps(
        [
            {
                "kind": item.kind.value,
                "number": item.number,
                "given_at": encode_timestamp(item.given_at),
                "text": item.text,
                "question": item.question,
                "path": item.path,
            }
            for item in based_on
        ]
    )


def _decode_basis(value: object) -> tuple[CaseBasis, ...]:
    column = "cases.based_on"
    return tuple(
        CaseBasis(
            kind=vocabulary(item.get("kind"), BasisKind, column),
            number=optional_integer(item.get("number"), column),
            given_at=decode_timestamp(item.get("given_at"), column),
            text=text(item.get("text"), column),
            question=optional_text(item.get("question"), column),
            path=optional_text(item.get("path"), column),  # none before slice 323
        )
        for item in _items(value, column)
    )
