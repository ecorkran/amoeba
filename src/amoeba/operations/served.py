"""The operations the door serves, run by one function (slice 260, D11; 261, D5, D12).

``run_served`` is used by the local way (``wiring``) and by the hub, so the two never
differ in what an operation does. What an operation reads from outside the store is in
``ServedEdges``: the clock, the config and, only with no client file, the machine's own
edges. Names and member references are store reads (slice 261, D6).

An operation that needs values only the client can read (the caller's project, the
machine's runs) takes them as ``ClientValues``. With no client file the placement
passes them in process; through the door the hub reads them from the body keys ``here``
and ``runs`` with :func:`client_values_from_body`, which refuses a missing or bad one.
This module imports nothing from ``operations.here``, ``naming``, ``run_gather`` or
``add_gather``: it is the hub's, and the hub never runs ``cf``, ``git`` or ``sq``.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, is_dataclass
from pathlib import Path
from typing import Final

from pydantic import BaseModel, TypeAdapter

from amoeba.operations.activity_models import ActivityResult
from amoeba.operations.answer import AnswerRecorded
from amoeba.operations.changes_models import ChangesResult
from amoeba.operations.decisions import DecisionsResult
from amoeba.operations.dismiss import DismissResult
from amoeba.operations.errors import MALFORMED_CALL, CallRefused
from amoeba.operations.here_document import (
    HERE_KEY,
    parse_here,
)
from amoeba.operations.list_registry import (
    DependenciesView,
    MachinesView,
    MembersView,
    ProgramsView,
    StandingView,
)
from amoeba.operations.list_rules import RulesView
from amoeba.operations.list_sessions import SessionsView
from amoeba.operations.list_view import DefaultListView, ListRequest, ListSubject
from amoeba.operations.mandate_models import CarryStopResult, MandatesView
from amoeba.operations.mark_read import MarkReadResult
from amoeba.operations.message_results import (
    CancelResult,
    InboxResult,
    ReplyResult,
    SendResult,
)
from amoeba.operations.names import OperationName
from amoeba.operations.needs_you_models import NeedsYouResult
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.report_release_models import ReportReleaseResult
from amoeba.operations.retract import RetractResult
from amoeba.operations.runs_document import RUNS_KEY, parse_runs
from amoeba.operations.said_models import SaidResult
from amoeba.operations.served_runners import (
    Runner,
    gather_add,
    gather_caller_always,
    gather_caller_and_session,
    gather_door,
    gather_list,
    gather_rm,
    gather_said,
    gather_send,
    gather_status,
    run_activity,
    run_add,
    run_answer,
    run_cancel,
    run_carry_stop,
    run_changes,
    run_decisions,
    run_dismiss,
    run_inbox,
    run_list,
    run_mark_read,
    run_needs_you,
    run_reply,
    run_report_release,
    run_retract,
    run_rm,
    run_said,
    run_send,
    run_session,
    run_standing,
    run_status,
    run_withdraw,
)
from amoeba.operations.served_types import (
    LOGS_DIR_KEY,
    NOTHING_GATHERED,
    SESSION_KEY,
    VIA_KEY,
    ClientValues,
    Gather,
    HereKind,
    ServedEdges,
    ServedResult,
)
from amoeba.operations.session_models import SessionResult
from amoeba.operations.set_up_models import SetUpResult
from amoeba.operations.standing_models import StandingResult, WithdrawResult
from amoeba.operations.status import StatusOutcome, StatusResult
from amoeba.store.store import Store
from amoeba.store.vocabulary import MACHINE_DOORS, Door
from amoeba.wire.protocol import HUB_OLDER_MESSAGE, is_session_id


@dataclass(frozen=True)
class ServedOperation:
    """What the door needs to know about one served operation: how to run it, what it
    needs gathered, and how its result document is read back."""

    run: Runner
    #: The type the result document is read as; for ``list`` the request's subject
    #: decides, so ``result_for`` is used instead.
    result_type: type[ServedResult]
    #: Whether the operation reads ``config.yaml``; the hub loads it before the call
    #: scope, so a missing file is a refusal that costs no write lock.
    needs_config: bool = False
    #: What the client must gather for this ``document`` (D5).
    gathers: Callable[[object], Gather] = lambda document: NOTHING_GATHERED


#: The one registry: each served operation's name to its runner and result type.
#: To serve a new operation, add (1) its name to ``wire.protocol.SERVED_OPERATIONS``,
#: and to ``WRITING_CALLS`` and ``UNKNOWN_ADVICE`` there when it writes, and (2) an
#: entry here. ``tests/operations/test_served.py`` and ``tests/wire/test_protocol.py``
#: fail, naming what is missing, when they disagree.
SERVED: Final[dict[str, ServedOperation]] = {
    OperationName.DECISIONS: ServedOperation(run_decisions, DecisionsResult),
    OperationName.MARK_READ: ServedOperation(run_mark_read, MarkReadResult),
    OperationName.DISMISS: ServedOperation(
        run_dismiss, DismissResult, needs_config=True, gathers=gather_door
    ),
    OperationName.RETRACT: ServedOperation(run_retract, RetractResult),
    OperationName.STANDING: ServedOperation(
        run_standing, StandingResult, needs_config=True
    ),
    OperationName.WITHDRAW: ServedOperation(run_withdraw, WithdrawResult),
    OperationName.ADD: ServedOperation(
        run_add, SetUpResult, needs_config=True, gathers=gather_add
    ),
    OperationName.RM: ServedOperation(
        run_rm, SetUpResult, needs_config=True, gathers=gather_rm
    ),
    OperationName.LIST: ServedOperation(
        run_list, DefaultListView, needs_config=True, gathers=gather_list
    ),
    OperationName.STATUS: ServedOperation(
        run_status, StatusResult, needs_config=True, gathers=gather_status
    ),
    OperationName.INBOX: ServedOperation(
        run_inbox, InboxResult, needs_config=True, gathers=gather_caller_and_session
    ),
    OperationName.SEND: ServedOperation(
        run_send, SendResult, needs_config=True, gathers=gather_send
    ),
    OperationName.ANSWER: ServedOperation(
        run_answer, AnswerRecorded, needs_config=True, gathers=gather_door
    ),
    OperationName.REPLY: ServedOperation(
        run_reply, ReplyResult, needs_config=True, gathers=gather_caller_and_session
    ),
    OperationName.CANCEL: ServedOperation(
        run_cancel, CancelResult, needs_config=True, gathers=gather_caller_always
    ),
    OperationName.CHANGES: ServedOperation(
        run_changes, ChangesResult, gathers=gather_caller_always
    ),
    OperationName.REPORT_RELEASE: ServedOperation(
        run_report_release,
        ReportReleaseResult,
        needs_config=True,
        gathers=gather_caller_always,
    ),
    OperationName.SAID: ServedOperation(run_said, SaidResult, gathers=gather_said),
    OperationName.SESSION: ServedOperation(
        run_session, SessionResult, needs_config=True
    ),
    OperationName.NEEDS_YOU: ServedOperation(
        run_needs_you, NeedsYouResult, needs_config=True
    ),
    OperationName.ACTIVITY: ServedOperation(
        run_activity, ActivityResult, needs_config=True
    ),
    OperationName.CARRY_STOP: ServedOperation(
        run_carry_stop, CarryStopResult, needs_config=True, gathers=gather_door
    ),
}


def _served(name: str) -> ServedOperation:
    operation = SERVED.get(name)
    if operation is None:
        raise ValueError(f"{name} is not a served operation")
    return operation


def gather_needed(name: str, document: object) -> Gather:
    """What the client part must gather for the served operation ``name`` on
    ``document``: the placement and the hub both ask this, so they never differ."""
    return _served(name).gathers(document)


def client_values_from_body(
    name: str, document: object, body: Mapping[str, object]
) -> ClientValues:
    """The gathered values the call's body carries, parsed, for what ``name`` needs.

    A key the call does not need is ignored. A needed one that is missing or does not
    parse is a refusal, and nothing has run. The session id alone may be missing: a
    command has none.

    Raises:
        CallRefused: ``malformed_call``: ``here`` or ``runs`` is missing, is not
            usable, or (for ``here``) holds an ``origin`` that is not in reduced form;
            or ``session`` is not a session id.
    """
    needed = gather_needed(name, document)
    here = (
        None
        if needed.here is None
        else parse_here(body.get(HERE_KEY), checkout=needed.here is HereKind.CHECKOUT)
    )
    runs = parse_runs(body.get(RUNS_KEY)) if needed.runs else None
    via = _parse_via(body.get(VIA_KEY)) if needed.via else None
    logs_dir = _parse_logs_dir(body.get(LOGS_DIR_KEY)) if needed.logs_dir else None
    session_id = _parse_session(body) if needed.session else None
    return ClientValues(here, runs, via=via, logs_dir=logs_dir, session_id=session_id)


def _parse_via(value: object) -> Door:
    """The door of ``answer``, ``dismiss`` or ``carry_stop`` from the body, or
    ``malformed_call``: only the hub's page handler may say ``page`` (383 D5)."""
    if isinstance(value, str) and value in MACHINE_DOORS:
        return Door(value)
    raise CallRefused(
        MALFORMED_CALL, f"{VIA_KEY!r} must be one of the doors a machine may send"
    )


def _parse_logs_dir(value: object) -> Path:
    """``send``'s logs directory from the body, or ``malformed_call``: an absolute
    path, because the claimed wake's log stem is made from it."""
    if isinstance(value, str) and Path(value).is_absolute():
        return Path(value)
    raise CallRefused(MALFORMED_CALL, f"{LOGS_DIR_KEY!r} must be an absolute path")


def _parse_session(body: Mapping[str, object]) -> str | None:
    """The calling session's id, ``None`` when the body names none, or
    ``malformed_call``."""
    if SESSION_KEY not in body:
        return None
    value = body[SESSION_KEY]
    if isinstance(value, str) and is_session_id(value):
        return value
    raise CallRefused(MALFORMED_CALL, f"{SESSION_KEY!r} must be a session id")


def run_served(
    name: str,
    store: Store,
    document: object,
    edges: ServedEdges,
    values: ClientValues = ClientValues(),  # noqa: B008  frozen, no state to share
) -> ServedResult:
    """Run the served operation ``name`` on ``document``.

    Raises:
        ValueError: ``name`` is not a served operation.
    """
    return _served(name).run(store, document, edges, values)


def result_from_document(
    name: str, document: dict[str, object], request: object = None
) -> ServedResult:
    """The typed result of the served operation ``name``, rebuilt from its
    ``result_document`` form: the door's reply becomes the value the local way
    returns, so the CLI's renderers and exit codes need no second path.

    ``request`` is the document the call was made with, needed by ``list``, whose
    result type follows its subject.

    Raises:
        ValueError: ``name`` is not a served operation, or ``document`` is not that
            operation's result (pydantic's ``ValidationError`` is a ``ValueError``).
    """
    operation = _served(name)
    if name == OperationName.LIST:
        return _list_result(document, request)
    return TypeAdapter(operation.result_type).validate_python(document)


_LIST_VIEWS: Final[dict[ListSubject, type[ServedResult]]] = {
    ListSubject.PROGRAMS: ProgramsView,
    ListSubject.MEMBERS: MembersView,
    ListSubject.DEPENDENCIES: DependenciesView,
    ListSubject.STANDING: StandingView,
    ListSubject.MACHINES: MachinesView,
    ListSubject.SESSIONS: SessionsView,
    ListSubject.RULES: RulesView,
    ListSubject.MANDATES: MandatesView,
}


def _list_result(document: dict[str, object], request: object) -> ServedResult:
    """A rejected ``list`` is a rejected ``status`` result, whatever was asked (and the
    request may be what was rejected); any other reply follows the request's subject."""
    if document.get("outcome") == StatusOutcome.REJECTED:
        return _list_rejection(document, request)
    subject = ListRequest.model_validate(request).subject
    view = DefaultListView if subject is None else _LIST_VIEWS[subject]
    return TypeAdapter(view).validate_python(document)


def _list_rejection(document: dict[str, object], request: object) -> StatusResult:
    """The rejection, with ``HUB_OLDER_MESSAGE`` after the hub's own problems when
    the request was ``sessions`` or ``rules`` with nothing it does not take: a hub of
    this release never rejects that as malformed, so an older hub did."""
    rejected = StatusResult.model_validate(document)
    if rejected.rejection is not RejectCode.MALFORMED:
        return rejected
    try:
        asked = ListRequest.model_validate(request)
    except ValueError:
        # A request that does not parse is the caller's mistake, not an older hub's.
        return rejected
    takes_program = asked.subject is ListSubject.RULES
    known = asked.subject in (ListSubject.SESSIONS, ListSubject.RULES)
    if not known or asked.all or (asked.program is not None and not takes_program):
        return rejected
    problems = (*rejected.problems, HUB_OLDER_MESSAGE)
    return rejected.model_copy(update={"problems": problems})


def result_document(result: object) -> dict[str, object]:
    """``result`` as the JSON document both doors give: enums are strings."""
    if isinstance(result, DefaultListView):
        return result.document()
    if isinstance(result, BaseModel):
        return result.model_dump(mode="json")
    if is_dataclass(result) and not isinstance(result, type):
        # A pydantic dump, not ``asdict``: ``answer``'s hub part holds a step model.
        document: dict[str, object] = TypeAdapter(type(result)).dump_python(
            result, mode="json"
        )
        return document
    raise TypeError(f"not a result: {type(result).__name__}")
