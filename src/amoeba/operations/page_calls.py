"""What a browser sign-in can reach (slices 380 and 383 to 386).

``PAGE_CALLS`` maps an operation's name to a test of its document and says whether it
writes. It is the one list: the reads are ``list`` for the subjects of
``_PAGE_SUBJECTS``, ``session`` (382 D2), ``needs_you`` and ``activity``; the writes are
``answer``, ``dismiss``, ``mark_read``, ``carry_stop`` (325, D7), ``write_to_session``,
``cancel_message`` and ``give_mandate`` (325, D3). The last three are the page's alone
(386 D1): no command, tool or machine call has them, so no agent is offered a way to
write as the user. This is no
guard against a program that runs ``amoeba view`` and signs in with its link: the calls
it makes then are the user's.
``list dependencies``, every step and every admin call is refused as ``not_served``
before the store is read for it.

``answer`` and ``dismiss`` name the pause or the case they are for, and are taken only
for what the page's list shows with a form: a question that waits on the PM or whose
last answer was refused, or a case that is the PM's (324). Any other is refused as
``not_waiting``, though a terminal may still answer a run's question. ``mark_read``
and ``carry_stop`` name no question and run as they do from a terminal.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Final, cast

from pydantic import BaseModel, ConfigDict, ValidationError

from amoeba.config.user_config import NonBlank
from amoeba.operations.cancel_message import cancel_message
from amoeba.operations.errors import (
    MALFORMED_CALL,
    NOT_SERVED,
    NOT_WAITING,
    CallRefused,
)
from amoeba.operations.list_view import SUBJECT_ALIASES, ListSubject
from amoeba.operations.names import OperationName
from amoeba.operations.page_mandate import give_mandate
from amoeba.operations.page_mandate_models import GiveMandateResult
from amoeba.operations.question_named import CaseNumber
from amoeba.operations.served import run_served
from amoeba.operations.served_types import ClientValues, ServedEdges, ServedResult
from amoeba.operations.user_message_models import (
    CancelMessageResult,
    WriteToSessionResult,
)
from amoeba.operations.write_to_session import write_to_session
from amoeba.store.case_values import CaseState
from amoeba.store.cases import get_case
from amoeba.store.models import QuestionKey
from amoeba.store.questions import get_question, latest_answer
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door, QuestionState, ResumeOutcome

#: The calls only the page has (386 D1), which are no ``OperationName``.
WRITE_TO_SESSION: Final = "write_to_session"
CANCEL_MESSAGE: Final = "cancel_message"
GIVE_MANDATE: Final = "give_mandate"

type PageResult = (
    ServedResult | WriteToSessionResult | CancelMessageResult | GiveMandateResult
)

#: The key every ``list`` document of a page holds.
_SUBJECT_KEY: Final = "subject"
#: The key only ``list programs`` may hold beside it, and only as true: the programs
#: with no members too (385).
_ALL_KEY: Final = "all"
_PAGE_SUBJECTS: Final = frozenset(
    {
        ListSubject.MACHINES,
        ListSubject.SESSIONS,
        ListSubject.PROGRAMS,
        ListSubject.MEMBERS,
        ListSubject.STANDING,
        ListSubject.RULES,
        ListSubject.MANDATES,
    }
)
#: Each name a page may give a subject: its own, and the singular that means the same.
_PAGE_SUBJECT_NAMES: Final[dict[str, ListSubject]] = {
    name: subject
    for name, subject in (
        *((subject.value, subject) for subject in ListSubject),
        *SUBJECT_ALIASES.items(),
    )
    if subject in _PAGE_SUBJECTS
}


def _is_page_list(document: object) -> bool:
    """``list`` of a subject a page may read, with no other key but ``all`` true for
    the programs."""
    if not isinstance(document, dict):
        return False
    others = cast("dict[str, object]", document).copy()
    name = others.pop(_SUBJECT_KEY, None)
    # A list or dict subject is unhashable: refuse it before the lookup.
    subject = _PAGE_SUBJECT_NAMES.get(name) if isinstance(name, str) else None
    if subject is None:
        return False
    if subject is ListSubject.PROGRAMS and others.get(_ALL_KEY) is True:
        del others[_ALL_KEY]
    return not others


def _is_empty(document: object) -> bool:
    return document == {}


def _is_any(_document: object) -> bool:
    """For an operation whose own request model refuses a document of another shape."""
    return True


class _NamedQuestion(BaseModel):
    """The part of a page write that says what it is for: a pause or a case."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    run_id: NonBlank | None = None
    paused_at: NonBlank | None = None
    case: CaseNumber | None = None


def _named_question(document: object) -> QuestionKey | int | None:
    """The pause, or the case's number."""
    try:
        named = _NamedQuestion.model_validate(document)
    except ValidationError:
        # Not a document that names one: the caller refuses the call and says so.
        return None
    if named.case is not None:
        return named.case if named.run_id is None else None
    if named.run_id is None or named.paused_at is None:
        return None
    return QuestionKey(named.run_id, named.paused_at)


@dataclass(frozen=True)
class PageCall:
    """One operation a page may run: which documents it takes, whether it writes, and
    how any other document is refused. ``run`` is the function of one that only the page
    has; any other is a served operation."""

    accepts: Callable[[object], bool]
    writes: bool = False
    refusal: str = NOT_SERVED
    message: str = "is not served to the page"
    run: Callable[[Store, object, ServedEdges], PageResult] | None = None
    #: The config is loaded before the store is opened, so a bad one holds up nothing.
    needs_config: bool = False


_NAMES_ITS_QUESTION: Final = PageCall(
    lambda document: _named_question(document) is not None,
    writes=True,
    refusal=MALFORMED_CALL,
    message="from the page needs the run_id and paused_at of its question, or its case",
)

PAGE_CALLS: Final[dict[str, PageCall]] = {
    OperationName.LIST: PageCall(_is_page_list),
    OperationName.SESSION: PageCall(_is_any),
    OperationName.NEEDS_YOU: PageCall(_is_empty),
    OperationName.ACTIVITY: PageCall(_is_any),
    OperationName.ANSWER: _NAMES_ITS_QUESTION,
    OperationName.DISMISS: _NAMES_ITS_QUESTION,
    OperationName.MARK_READ: PageCall(_is_any, writes=True),
    OperationName.CARRY_STOP: PageCall(_is_any, writes=True),
    WRITE_TO_SESSION: PageCall(
        _is_any, writes=True, run=write_to_session, needs_config=True
    ),
    CANCEL_MESSAGE: PageCall(
        _is_any, writes=True, run=cancel_message, needs_config=True
    ),
    GIVE_MANDATE: PageCall(_is_any, writes=True, run=give_mandate, needs_config=True),
}
#: The writes for one question, which must still wait on the PM.
QUESTION_WRITES: Final = frozenset(
    name for name, call in PAGE_CALLS.items() if call is _NAMES_ITS_QUESTION
)


def page_call(name: str, document: object) -> PageCall:
    """The entry of the operation ``name``, which a page may run on ``document``.

    Raises:
        CallRefused: ``not_served``: a page may not run it; ``malformed_call``: a
            write that does not name its question. The store has not been read.
    """
    call = PAGE_CALLS.get(name)
    if call is None:
        raise CallRefused(NOT_SERVED, f"{name} is not served to the page")
    if not call.accepts(document):
        raise CallRefused(call.refusal, f"{name} {call.message}")
    return call


def run_page_call(
    name: str, store: Store, document: object, edges: ServedEdges
) -> PageResult:
    """Run an operation a page may reach, a read or a write.

    Raises:
        CallRefused: As ``page_call``; ``not_waiting``: a write whose question does
            not wait on the PM, with nothing written.
    """
    if page_call(name, document).writes:
        return run_page_write(name, store, document, edges)
    return run_served(name, store, document, edges)


def run_page_write(
    name: str, store: Store, document: object, edges: ServedEdges
) -> PageResult:
    """Run a write for the page. One of ``QUESTION_WRITES`` runs in one transaction
    with the look at its question, so the question it goes on for is the one it writes
    to; any other runs as it is, and a ``rejected`` result is a done reply.

    Raises:
        CallRefused: ``malformed_call`` or ``not_waiting``; nothing was written.
    """
    run = page_call(name, document).run
    if run is not None:
        return run(store, document, edges)
    by_page = ClientValues(via=Door.PAGE)
    if name not in QUESTION_WRITES:
        return run_served(name, store, document, edges, by_page)
    question = _named_question(document)
    if question is None:
        raise CallRefused(MALFORMED_CALL, f"{name} {_NAMES_ITS_QUESTION.message}")
    with store.call_scope() as scope:
        if isinstance(question, int):
            waits = _case_waits(scope, question, edges)
            shown = f"case {question}"
        else:
            waits = _waits_on_pm(scope, question)
            shown = f"the question of {question.run_id} at {question.paused_at}"
        if not waits:
            raise CallRefused(
                NOT_WAITING,
                f"{shown} does not wait on you: it was answered or closed, or Amoeba "
                "is working on it",
            )
        return run_served(name, store, document, edges, by_page)


def _case_waits(transaction: Transaction, number: int, edges: ServedEdges) -> bool:
    """Whether the case is the PM's now, whether or not a sweep has recorded that."""
    case = get_case(transaction, number, edges.clock())
    return case is not None and case.status.state is CaseState.FOR_PM


def _waits_on_pm(transaction: Transaction, key: QuestionKey) -> bool:
    """Whether the page's list shows the question ``key`` with a form."""
    question = get_question(transaction, key)
    if question is None:
        return False
    if question.state is QuestionState.ANSWERED:
        latest = latest_answer(transaction, key)
        return latest is not None and latest.resume_outcome is ResumeOutcome.REFUSED
    return question.state is QuestionState.WAITING_ON_PM
