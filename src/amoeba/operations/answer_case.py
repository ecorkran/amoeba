"""What ``answer`` and ``dismiss`` do for a case (slice 324, D4, D5).

Each runs in the caller's write transaction and sweeps the cases first, so a judgement
that never came back can be answered and a case that aged cannot. Only what the user
types on Amoeba's page is recorded as their words and sent to the session as such. An
answer through any other door closes the case, and the session is told by a notice.

A case about a mandate is answered on the page alone, and the user's own words to one
that is held leave its case open: they are read at the end of the session's turn (325,
D7).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Final, cast
from uuid import uuid4

from amoeba.operations.answer_mandate import (
    held_by_case,
    lift_with,
    page_only_problems,
    waits_problems,
)
from amoeba.operations.case_recommendation import recommendation_of, taken_words
from amoeba.operations.shown_commands import case_command
from amoeba.operations.sweep_times import sweep_times
from amoeba.operations.user_message_models import Writing
from amoeba.operations.user_words import record_words, send_words
from amoeba.operations.writing import writing_to
from amoeba.store.case_ends import CaseEnding, close_answered, close_dismissed
from amoeba.store.case_sessions import live_session_of
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import CaseClosedReason, CaseState
from amoeba.store.cases import Case, get_case
from amoeba.store.mandate_waits import mandate_waiting_for
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.sessions import session_machine_names
from amoeba.store.user_messages import NewUserMessage
from amoeba.store.vocabulary import Door, NoticeEvent

if TYPE_CHECKING:
    from amoeba.config.user_config import UserConfig
    from amoeba.store.models import Session
    from amoeba.store.store import Transaction


class CaseRefusal(StrEnum):
    """Why a case was not answered or dismissed."""

    NO_SUCH_CASE = "no_such_case"
    #: It is not the user's now.
    NOT_OPEN = "not_open"
    #: ``recommended``, and there is none that an answer can take whole.
    NO_RECOMMENDATION = "no_recommendation"
    #: It is about a mandate, and the answer did not come from the page.
    PAGE_ONLY = "page_only"
    #: A mandate waits for it, so it cannot be dismissed.
    MANDATE_WAITS = "mandate_waits"


@dataclass(frozen=True)
class CaseRefused:
    why: CaseRefusal
    #: Each is a line of its own.
    problems: tuple[str, ...]


@dataclass(frozen=True)
class AnsweredCase:
    """A case that this call answered, or whose session it told what the user wrote."""

    number: int
    #: The record of the user's words; ``None`` unless typed on the page.
    said: int | None
    words: str
    #: Whether its session is told, and when it sees it.
    writing: Writing
    #: What tells the session: the user's message or Amoeba's notice.
    message: str | None
    #: Whether the case still waits: the user's own words to a held mandate do not
    #: close it by themselves.
    stays_open: bool


@dataclass(frozen=True)
class ClosedCase:
    """A case that ``dismiss`` found closed, or closed."""

    number: int
    closed: CaseClosedReason
    words: str | None


@dataclass(frozen=True)
class CaseCall:
    """What every call on a case is made with."""

    config: UserConfig
    now: datetime
    door: Door
    hub_door_version: int


#: The key that names a case in a request.
_CASE_KEY: Final = "case"
#: With these the session gets to read what is sent to it.
_TOLD: Final = frozenset({Writing.TOLD_AT_ONCE, Writing.WHEN_IT_CHECKS})
#: What became of a case that is closed.
CLOSED_WORDS: Final = {
    CaseClosedReason.HE_WROTE: "you wrote in that session",
    CaseClosedReason.AGED: "it waited too long",
    CaseClosedReason.ANSWERED: "it was answered",
    CaseClosedReason.DISMISSED: "it was dismissed",
    CaseClosedReason.MOVED_ON: "what it asked about is over",
}


def is_for_case(document: object) -> bool:
    """Whether a request that is not validated yet names a case. A case resumes no run,
    so what bounds a resume does not apply to it."""
    if not isinstance(document, dict):
        return False
    return cast("dict[object, object]", document).get(_CASE_KEY) is not None


def answer_case(
    transaction: Transaction, call: CaseCall, number: int, text: str | None
) -> AnsweredCase | CaseRefused:
    """Answer the case with ``text``, or with its recommendation when that is ``None``,
    and tell its session when it can be told. That closes the case, but for a ``text``
    to a mandate that is held. A refusal writes nothing but the sweep.

    Raises:
        StoreError: The store cannot be used.
    """
    case = _case_that_waits(transaction, call, number)
    if isinstance(case, CaseRefused):
        return case
    if case.mandate_id is not None and call.door is not Door.PAGE:
        problems = page_only_problems(case, case.mandate_id)
        return CaseRefused(CaseRefusal.PAGE_ONLY, problems)
    words = _recommended(case) if text is None else text
    if isinstance(words, CaseRefused):
        return words
    # What the list shows, so what the words answer (D4).
    question = case.question or case.opening.asked
    by_user = call.door is Door.PAGE
    key = str(uuid4())
    said = None
    if by_user:
        said = record_words(transaction, call.config, words, question, key, call.now)
    stays_open = not _close(transaction, call, case, words, said, took=text is None)
    session = live_session_of(
        transaction,
        case.opening.conversation_id,
        call.now,
        call.config.session_stale_seconds,
    )
    writing = writing_to(session, call.hub_door_version)
    message = None
    if session is not None and writing in _TOLD:
        answer = _Answer(number, question, words, said, key)
        message = _tell(transaction, call, session, answer)
    return AnsweredCase(number, said, words, writing, message, stays_open)


def _close(  # noqa: PLR0913 - the case, the answer, and how it came
    transaction: Transaction,
    call: CaseCall,
    case: Case,
    words: str,
    said: int | None,
    *,
    took: bool,
) -> bool:
    """Close the case with its answer. False, with nothing changed, for the user's own
    words to a held mandate: the end of the session's turn reads them."""
    took = took and said is not None
    held = held_by_case(transaction, case)
    if held is None:
        if not close_answered(
            transaction,
            case.case_id,
            words,
            said=said,
            door=call.door,
            took=took,
            now=call.now,
        ):
            raise AssertionError(f"case {case.case_id} waited and was not closed")
        return True
    if took:
        how = CaseEnding(CaseClosedReason.ANSWERED, said, words, call.door, took)
        lift_with(transaction, held, how, call.now, call.config.case_open_days)
    return took


def dismiss_case(
    transaction: Transaction, call: CaseCall, number: int, reason: str | None
) -> tuple[bool, ClosedCase] | CaseRefused:
    """Close the case with no answer, telling nobody; whether this call closed it, and
    how it is closed.

    Raises:
        StoreError: The store cannot be used.
    """
    case = _swept_case(transaction, call, number)
    if isinstance(case, CaseRefused):
        return case
    if case.status.closed_reason is not None:
        return False, ClosedCase(number, case.status.closed_reason, case.closed_words)
    if case.status.state is not CaseState.FOR_PM:
        return _not_open(case)
    mandate = mandate_waiting_for(transaction, case)
    if mandate is not None:
        problems = waits_problems(case, mandate)
        return CaseRefused(CaseRefusal.MANDATE_WAITS, problems)
    if not close_dismissed(transaction, number, reason, door=call.door, now=call.now):
        raise AssertionError(f"case {number} waited on the user and was not closed")
    return True, ClosedCase(number, CaseClosedReason.DISMISSED, reason)


def _swept_case(
    transaction: Transaction, call: CaseCall, number: int
) -> Case | CaseRefused:
    sweep_cases(transaction, call.now, sweep_times(call.config))
    case = get_case(transaction, number, call.now)
    if case is None:
        problem = f"no case has the number {number}"
        return CaseRefused(CaseRefusal.NO_SUCH_CASE, (problem,))
    return case


def _case_that_waits(
    transaction: Transaction, call: CaseCall, number: int
) -> Case | CaseRefused:
    case = _swept_case(transaction, call, number)
    if isinstance(case, CaseRefused) or case.status.state is CaseState.FOR_PM:
        return case
    return _not_open(case)


def _not_open(case: Case) -> CaseRefused:
    """Says what became of the case, and holds none of its text."""
    match case.status.state:
        case CaseState.JUDGING:
            became = "Amoeba is still judging it"
        case CaseState.SETTLED:
            became = "Amoeba settled it"
        case _:
            if case.status.closed_reason is None:
                raise AssertionError(f"case {case.case_id} is closed for no reason")
            became = CLOSED_WORDS[case.status.closed_reason]
    return CaseRefused(
        CaseRefusal.NOT_OPEN,
        (
            f"case {case.case_id} does not wait on you: {became}. See "
            f"`{case_command(case.case_id)}`",
        ),
    )


def _recommended(case: Case) -> str | CaseRefused:
    reason = case.status.reason
    if reason is None:
        raise AssertionError(f"case {case.case_id} is the user's for no reason")
    recommendation = recommendation_of(
        reason, decision=case.decision, recommendation=case.recommendation
    )
    if recommendation is None:
        return CaseRefused(
            CaseRefusal.NO_RECOMMENDATION,
            (f"Amoeba recommends nothing for case {case.case_id}: give a text",),
        )
    words = taken_words(recommendation)
    if words is None:
        return CaseRefused(
            CaseRefusal.NO_RECOMMENDATION,
            (
                f"what Amoeba recommends for case {case.case_id} is too long for an "
                "answer, which is never cut: give a text",
            ),
        )
    return words


@dataclass(frozen=True)
class _Answer:
    """What the session is told."""

    number: int
    question: str
    words: str
    #: The record of the words, and the key that proves which it is.
    said: int | None
    key: str


def _tell(
    transaction: Transaction, call: CaseCall, session: Session, answer: _Answer
) -> str:
    """Send the session the user's own words as their message, or Amoeba's notice of
    words that have no record; its id."""
    machine = session_machine_names(transaction)[session.session_id]
    if answer.said is None:
        notice = NewNotice(
            case_id=answer.number,
            event=NoticeEvent.ANSWERED,
            member_id=session.member_id,
            session_id=session.session_id,
            machine=machine,
            question=answer.question,
            words=answer.words,
        )
        return write_notice(transaction, notice, call.now)
    new = NewUserMessage(
        said_id=answer.said,
        key=answer.key,
        member_id=session.member_id,
        session_id=session.session_id,
        machine=machine,
        text=answer.words,
        question=answer.question,
        case_id=answer.number,
    )
    return send_words(transaction, call.config, new, call.now)
