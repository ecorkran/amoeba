"""One record of the activity list in full (slice 384, D5).

A record is looked up by its kind and id and not by an event's condition, so one whose
line gave way to another's still opens: a question Amoeba answered, say.
"""

from __future__ import annotations

from datetime import datetime
from typing import Final

from pydantic import BaseModel

from amoeba.operations.activity_lines import People
from amoeba.operations.activity_models import (
    VIEW_OF_KIND,
    ActivityQuestion,
    ActivityRecord,
    ActivityWake,
)
from amoeba.operations.case_models import CaseView
from amoeba.operations.decisions import decisions_record, names_of
from amoeba.operations.decisions_models import DecisionsRecord
from amoeba.operations.list_registry import standing_row
from amoeba.operations.message_results import NoteView, RequestView
from amoeba.operations.report_release_models import ReleaseReport
from amoeba.operations.said import attached_said
from amoeba.operations.said_models import AttachedState, SaidRecordView
from amoeba.operations.session_models import SessionReportLine
from amoeba.operations.user_message_models import user_message_view
from amoeba.store.activity import record_place
from amoeba.store.activity_position import ActivityKey, key_text, record_text
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.answers import answers_of
from amoeba.store.case_look_ups import look_ups_of
from amoeba.store.case_orders import orders_of
from amoeba.store.cases import get_case
from amoeba.store.decisions import decision_of
from amoeba.store.messages import get_message
from amoeba.store.models import QuestionKey
from amoeba.store.questions import get_question
from amoeba.store.releases import release_by_seq
from amoeba.store.said import get_said
from amoeba.store.session_reports import get_report
from amoeba.store.standing import get_standing
from amoeba.store.store import Transaction
from amoeba.store.user_messages import user_message
from amoeba.store.vocabulary import ActivityKind, MessageKind
from amoeba.store.wakes import get_wake

_KIND_OF_ANSWERER: Final[dict[AnsweredBy, ActivityKind]] = {
    AnsweredBy.ANSWERER: ActivityKind.AMOEBA_ANSWER,
    AnsweredBy.PM: ActivityKind.PM_ANSWER,
}
_KIND_OF_MESSAGE: Final[dict[MessageKind, ActivityKind]] = {
    MessageKind.REQUEST: ActivityKind.REQUEST,
    MessageKind.NOTE: ActivityKind.NOTE,
}


def record_of(
    transaction: Transaction,
    kind: ActivityKind,
    key: ActivityKey,
    now: datetime,
    stale_seconds: float,
) -> ActivityRecord | None:
    """The record, or ``None`` when nothing of this kind is kept under the key."""
    place = record_place(transaction, kind, key)
    if place is None:
        return None
    view = _view(transaction, kind, key, now, stale_seconds)
    if view is None:
        return None
    return ActivityRecord.model_validate(
        {
            "kind": kind,
            "id": key_text(kind, key),
            "member": People(transaction).name(place.member_id),
            "machine": place.machine,
            "session": place.session_id,
            VIEW_OF_KIND[kind]: view,
        }
    )


def shows_attached_words(record: ActivityRecord) -> bool:
    """Whether it is a message that shows the user's words it names."""
    message = record.request or record.note
    return (
        message is not None
        and message.said is not None
        and message.said.state is AttachedState.SHOWN
    )


def _view(
    transaction: Transaction,
    kind: ActivityKind,
    key: ActivityKey,
    now: datetime,
    stale_seconds: float,
) -> BaseModel | None:
    match key:
        case str():
            if kind is ActivityKind.WAKE:
                return _wake(transaction, key)
            if kind is ActivityKind.MESSAGE:
                written = user_message(transaction, key, now, stale_seconds)
                if written is None:
                    return None
                return user_message_view(transaction, written, now)
            return _message(transaction, kind, key, now)
        case int():
            return _numbered(transaction, kind, key, now)
        case (run_id, paused_at):
            return _question(transaction, QuestionKey(run_id, paused_at))


def _message(
    transaction: Transaction, kind: ActivityKind, message_id: str, now: datetime
) -> RequestView | NoteView | None:
    message = get_message(transaction, message_id)
    if message is None or _KIND_OF_MESSAGE[message.kind] is not kind:
        return None
    said = attached_said(transaction, message, now)
    if message.kind is MessageKind.NOTE:
        return NoteView.from_message(message, said)
    # Whoever reads it here is neither of its parties.
    return RequestView.from_message(message, now, None, said)


def _numbered(
    transaction: Transaction, kind: ActivityKind, number: int, now: datetime
) -> BaseModel | None:
    match kind:
        case ActivityKind.AMOEBA_ANSWER | ActivityKind.PM_ANSWER:
            return _answer(transaction, kind, number)
        case ActivityKind.STANDING:
            standing = get_standing(transaction, number)
            return None if standing is None else standing_row(transaction, standing)
        case ActivityKind.RELEASE:
            release = release_by_seq(transaction, number)
            return None if release is None else ReleaseReport.from_release(release)
        case ActivityKind.REPORT:
            report = get_report(transaction, number)
            return None if report is None else SessionReportLine.from_report(report)
        case ActivityKind.SAID:
            words = get_said(transaction, number, now)
            return None if words is None else SaidRecordView.from_record(words)
        case ActivityKind.CASE:
            return _case(transaction, number, now)
        case _:
            raise AssertionError(f"a {kind} has no number")


def _answer(
    transaction: Transaction, kind: ActivityKind, seq: int
) -> DecisionsRecord | None:
    row = decision_of(transaction, seq)
    if row is None or _KIND_OF_ANSWERER[row.answer.answered_by] is not kind:
        return None
    return decisions_record(row, names_of(transaction, (row,)))


def _case(transaction: Transaction, number: int, now: datetime) -> CaseView | None:
    case = get_case(transaction, number, now)
    if case is None:
        return None
    people, member_id = People(transaction), case.opening.member_id
    return CaseView.from_case(
        case,
        people.name(member_id),
        people.programs(member_id),
        look_ups_of(transaction, number),
        orders_of(transaction, number),
    )


def _question(transaction: Transaction, key: QuestionKey) -> ActivityQuestion | None:
    asked = get_question(transaction, key)
    if asked is None:
        return None
    return ActivityQuestion(
        run_id=key.run_id,
        paused_at=key.paused_at,
        slice_label=asked.slice_label,
        question=asked.question,
        state=asked.state,
        waiting_reason=asked.waiting_reason,
        waiting_detail=asked.waiting_detail,
        closed_reason=asked.closed_reason,
        closed_detail=asked.closed_detail,
        closed_at=asked.closed_at,
        asked_at=asked.claimed_at,
        request_id=asked.request_id,
        answers=tuple(
            record_text(_KIND_OF_ANSWERER[answer.answered_by], answer.seq)
            for answer in answers_of(transaction, key)
        ),
    )


def _wake(transaction: Transaction, wake_id: str) -> ActivityWake | None:
    wake = get_wake(transaction, wake_id)
    if wake is None:
        return None
    return ActivityWake(
        directory=wake.directory,
        started_at=wake.started_at,
        deadline_at=wake.deadline_at,
        ended_at=wake.ended_at,
        outcome=wake.outcome,
        exit_code=wake.exit_code,
        detail=wake.detail,
    )
