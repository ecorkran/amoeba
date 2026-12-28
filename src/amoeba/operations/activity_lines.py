"""A stored activity line as a caller sees it: names, programs, cut texts and what has
become of its record (slice 384, API Contracts)."""

from __future__ import annotations

from datetime import datetime
from typing import Final

from amoeba.operations.activity_models import ActivityLineView, LineState
from amoeba.operations.decisions_models import MemberName
from amoeba.store.activity_lines import (
    ActivityLine,
    AnswerFacts,
    CaseFacts,
    MessageFacts,
    QuestionFacts,
    ReleaseFacts,
    ReportFacts,
    RequestFacts,
    StandingFacts,
    WakeFacts,
)
from amoeba.store.activity_position import key_text
from amoeba.store.cases import status_at
from amoeba.store.errors import StoreRowError
from amoeba.store.memberships import programs_of
from amoeba.store.messages import state_at
from amoeba.store.programs import get_member_any
from amoeba.store.row_values import decode_timestamp
from amoeba.store.sql_activity_columns import LINE_TEXT_MAX_CHARS
from amoeba.store.store import Transaction
from amoeba.store.user_messages import state_of
from amoeba.store.vocabulary import ActivityEvent, ActivityKind

#: Where the rest of a cut text was.
CUT_MARK: Final = "…"

#: A state and the reason that goes with it.
type _State = tuple[str | None, str | None]


class People:
    """Names and programs of members, each member read once a call."""

    def __init__(self, transaction: Transaction) -> None:
        self._transaction = transaction
        self._known: dict[str, tuple[MemberName, tuple[str, ...]]] = {}

    def name(self, member_id: str | None) -> MemberName | None:
        return None if member_id is None else self._read(member_id)[0]

    def programs(self, member_id: str | None) -> tuple[str, ...]:
        """The member's programs, those a removed one was in too."""
        return () if member_id is None else self._read(member_id)[1]

    def _read(self, member_id: str) -> tuple[MemberName, tuple[str, ...]]:
        if member_id not in self._known:
            member = get_member_any(self._transaction, member_id)
            if member is None:
                raise StoreRowError(f"the member {member_id!r} is not in the store")
            self._known[member_id] = (
                MemberName(id=member_id, name=member.name),
                programs_of(self._transaction, member_id),
            )
        return self._known[member_id]


def line_view(line: ActivityLine, people: People, now: datetime) -> ActivityLineView:
    text, text_cut = _start(line.text)
    # Recorded words answer the end of what the agent wrote before them.
    cut_about = _end if line.kind is ActivityKind.SAID else _start
    about, about_cut = cut_about(line.about)
    state, detail = _state(line, now)
    programs = {
        *people.programs(line.member_id),
        *people.programs(line.to_member_id),
        *(() if line.program_id is None else (line.program_id,)),
    }
    return ActivityLineView(
        event=line.event,
        kind=line.kind,
        id=key_text(line.kind, line.position.key),
        at=decode_timestamp(line.position.at, f"the time of {line.event}"),
        member=people.name(line.member_id),
        to=people.name(line.to_member_id),
        to_program=line.program_id,
        programs=tuple(sorted(programs)),
        machine=line.machine,
        session=line.session_id,
        text=text,
        about=about,
        text_cut=text_cut or about_cut,
        state=state,
        detail=_start(detail)[0],
    )


def _start(text: str | None) -> tuple[str | None, bool]:
    """The text's start, and whether it was cut."""
    if text is None or len(text) <= LINE_TEXT_MAX_CHARS:
        return text, False
    return text[:LINE_TEXT_MAX_CHARS] + CUT_MARK, True


def _end(text: str | None) -> tuple[str | None, bool]:
    if text is None or len(text) <= LINE_TEXT_MAX_CHARS:
        return text, False
    return CUT_MARK + text[-LINE_TEXT_MAX_CHARS:], True


def _state(line: ActivityLine, now: datetime) -> _State:
    match line.facts:
        case RequestFacts(state=state, expires_at=expires_at):
            return state_at(state, expires_at, now).value, None
        case QuestionFacts(state=state, reason=reason):
            return state.value, None if reason is None else reason.value
        case AnswerFacts() as answer:
            return _answer_state(answer)
        case StandingFacts(withdrawn=withdrawn, withdraw_reason=reason):
            state = LineState.WITHDRAWN if withdrawn else LineState.ACTIVE
            return state.value, reason
        case ReleaseFacts(version=version):
            state = LineState.UNVERSIONED if version is None else LineState.VERSIONED
            return state.value, version
        case WakeFacts() as wake:
            return _wake_state(wake, now)
        case ReportFacts(state=state):
            return state.value, None
        case MessageFacts(state=stored, reason=reason) as message:
            state = state_of(
                stored,
                session_live=message.session_live,
                expires_at=message.expires_at,
                now=now,
            )
            return state.value, reason
        case CaseFacts() as case:
            return _case_state(line.event, case, now)
        case None:
            return None, None


def _answer_state(answer: AnswerFacts) -> _State:
    if answer.retracted:
        return LineState.RETRACTED.value, answer.retract_reason
    if answer.resume_outcome is None:
        return LineState.NOT_HANDED_BACK.value, answer.resume_detail
    return answer.resume_outcome.value, answer.resume_detail


def _case_state(event: ActivityEvent, case: CaseFacts, now: datetime) -> _State:
    """The state now and why the case is the user's; its closing line says how it
    closed (320 D7)."""
    status = status_at(case.stored, case.judge_by, case.closes_at, now)
    closing = event is ActivityEvent.CASE_CLOSED
    why = status.closed_reason if closing else status.reason
    return status.state.value, None if why is None else why.value


def _wake_state(wake: WakeFacts, now: datetime) -> _State:
    if wake.outcome is None:
        # As ``sql_wakes.LIVE_WAKE``: at its deadline a wake is no longer live.
        live = wake.deadline_at > now
        return (LineState.RUNNING if live else LineState.OVERDUE).value, None
    if wake.detail is not None:
        return wake.outcome.value, wake.detail
    if wake.exit_code is not None:
        return wake.outcome.value, f"exit code {wake.exit_code}"
    return wake.outcome.value, None
