"""``decisions``: the answers recorded and the cases decided since the PM's markers or
a given time (slice 224, D5; slice 320, D6).

A case shows the user's words it rests on. It is shown to whoever asks and is never
precedent: no answering run is given one.

The request is validated here from a raw document, so the CLI and the MCP layer pass
their input through unchanged.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    StrictStr,
    ValidationError,
    field_validator,
)

from amoeba.config.user_config import NonBlank
from amoeba.operations.case_models import DecidedCase
from amoeba.operations.decisions_models import (
    AnswererBasis,
    CitedPassage,
    DecisionsOutcome,
    DecisionsRecord,
    DecisionsResult,
    PmBasis,
    ResumeRecord,
)
from amoeba.operations.member_name import MemberName
from amoeba.operations.quoted_data import notice_of
from amoeba.operations.reject_codes import (
    RejectCode,
    unknown_program_problem,
    validation_problems,
)
from amoeba.operations.since import parse_since
from amoeba.store.answer_values import (
    AnsweredBy,
    PassageKind,
    PassageRef,
    is_standing_source,
    normalized_citations,
)
from amoeba.store.cases import Case, decided_cases
from amoeba.store.decisions import (
    DecisionRow,
    answers_since,
    read_cases_marker,
    read_marker,
)
from amoeba.store.errors import StoreRowError
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_member_any
from amoeba.store.store import Store, Transaction

__all__ = [
    "DecisionsOutcome",
    "DecisionsRecord",
    "DecisionsRequest",
    "DecisionsResult",
    "decisions",
    "decisions_record",
    "names_of",
]


class DecisionsRequest(BaseModel):
    """What ``decisions`` is asked. Without ``since`` the listing starts after the
    markers; ``program`` narrows it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: ISO-8601 with a UTC offset in; the store's UTC text once validated.
    since: StrictStr | None = None
    program: NonBlank | None = None

    @field_validator("since")
    @classmethod
    def _utc_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return parse_since(value)


def decisions(store: Store, document: object, *, now: datetime) -> DecisionsResult:
    """The recorded answers and decided cases ``document`` asks for, each oldest first,
    a case in the state it has at ``now``.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = DecisionsRequest.model_validate(document)
    except ValidationError as error:
        return _rejected(RejectCode.MALFORMED, validation_problems(error))
    # One read transaction: the names come from the store in the same one (261 D13).
    with store.read() as transaction:
        if request.program is not None:
            unknown = unknown_program_problem(transaction, request.program)
            if unknown is not None:
                return _rejected(RejectCode.UNKNOWN_PROGRAM, (unknown,))
        marker = read_marker(transaction)
        rows = answers_since(
            transaction,
            after_seq=marker if request.since is None else None,
            since=request.since,
            program=request.program,
        )
        named = names_of(transaction, rows)
        cases_marker = read_cases_marker(transaction)
        decided = decided_cases(
            transaction,
            now,
            after_no=cases_marker if request.since is None else None,
            since=request.since,
            program=request.program,
        )
        cases = tuple(_decided_case(transaction, case) for case in decided)
    records = tuple(decisions_record(row, named) for row in rows)
    started_at_marker = request.since is None and request.program is None
    return DecisionsResult(
        outcome=DecisionsOutcome.LISTED,
        notice=notice_of(
            agents_text=bool(cases)
            or any(record.request_id is not None for record in records),
            users_words=bool(cases),
        ),
        records=records,
        read_through=records[-1].seq if records and started_at_marker else None,
        marker=marker,
        cases=cases,
        cases_read_through=(
            cases[-1].decision_no if cases and started_at_marker else None
        ),
        cases_marker=cases_marker,
    )


def _rejected(code: RejectCode, problems: tuple[str, ...]) -> DecisionsResult:
    return DecisionsResult(
        outcome=DecisionsOutcome.REJECTED, rejection=code, problems=problems
    )


def names_of(
    transaction: Transaction, rows: tuple[DecisionRow, ...]
) -> Mapping[str, str]:
    """The stored name of each listed member, removed members included: a decision
    keeps its member after the member is removed."""
    named: dict[str, str] = {}
    for row in rows:
        member_id = row.question.member_id
        if member_id not in named:
            named[member_id] = _member_name(transaction, member_id)
    return named


def _member_name(transaction: Transaction, member_id: str) -> str:
    member = get_member_any(transaction, member_id)
    if member is None:
        raise StoreRowError(f"the member {member_id!r} is not in the store")
    return member.name


def _decided_case(transaction: Transaction, case: Case) -> DecidedCase:
    member_id = case.opening.member_id
    if member_id is None:
        return DecidedCase.from_case(case, None, ())
    return DecidedCase.from_case(
        case,
        MemberName(id=member_id, name=_member_name(transaction, member_id)),
        programs_of(transaction, member_id),
    )


def decisions_record(row: DecisionRow, names: Mapping[str, str]) -> DecisionsRecord:
    """``row`` as it is shown; ``names`` is :func:`names_of` its member."""
    answer, question = row.answer, row.question
    name = names[question.member_id]
    return DecisionsRecord(
        seq=answer.seq,
        recorded_at=answer.recorded_at,
        programs=row.programs,
        member=MemberName(id=question.member_id, name=name),
        run_id=question.key.run_id,
        paused_at=question.key.paused_at,
        slice_label=question.slice_label,
        question=question.question,
        answered_by=answer.answered_by,
        via=answer.via,
        answer=answer.answer,
        prior_answer_seq=row.prior_answer_seq,
        based_on=_basis(row),
        resume=ResumeRecord(
            outcome=answer.resume_outcome,
            detail=answer.resume_detail,
            at=answer.resume_at,
        ),
        retracted_at=answer.retracted_at,
        retract_reason=answer.retract_reason,
        request_id=question.request_id,
    )


def _basis(row: DecisionRow) -> AnswererBasis | PmBasis | None:
    question = row.question
    if row.answer.answered_by is AnsweredBy.PM:
        if question.waiting_reason is None:
            return None
        return PmBasis(
            waiting_reason=question.waiting_reason,
            waiting_detail=question.waiting_detail,
        )
    evidence = question.evidence
    return AnswererBasis(
        cited=_cited(row),
        check_verdict=None if evidence is None else evidence.verdict,
        check_reason=None if evidence is None else evidence.reason,
    )


def _cited_kind(ref: PassageRef) -> str | None:
    """The kind a stored passage record shows, which holds no kind of its own.

    A PM answer carries its question id; a standing answer's source is exactly
    ``standing:<id>`` (230). Every other kind is null rather than guessed.
    """
    if ref.question_id is not None:
        return PassageKind.PM_ANSWER.value
    if is_standing_source(ref.source):
        return PassageKind.STANDING_ANSWER.value
    return None


def _cited(row: DecisionRow) -> tuple[CitedPassage, ...]:
    # The gate accepted the ids as ``normalized_citations`` reads them, while the
    # answer row keeps them as written, so they are matched the same way.
    offered: dict[str, PassageRef] = {
        ref.id.strip().upper(): ref for ref in row.question.passages or ()
    }
    passages: list[CitedPassage] = []
    for passage_id in dict.fromkeys(normalized_citations(row.answer.cited or ())):
        ref = offered.get(passage_id)
        if ref is None:
            raise StoreRowError(
                f"answer {row.answer.seq} cites {passage_id!r}, which the "
                f"question's passages do not hold"
            )
        passages.append(
            CitedPassage(
                id=ref.id,
                kind=_cited_kind(ref),
                source=ref.source,
                date=ref.date,
            )
        )
    return tuple(passages)
