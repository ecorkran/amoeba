"""What each served operation runs and what each needs gathered (slice 261, D5, D12).

Each runner takes the store, the document, the edges and the client's parsed values and
returns the operation's result. This module imports nothing from ``operations.here``,
``naming``, ``run_gather`` or ``add_gather``: the hub runs it. Split from ``served``
to keep it under its size."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from pydantic import ValidationError

from amoeba.operations import list_view as list_view_module
from amoeba.operations import rm as rm_module
from amoeba.operations import said as said_module
from amoeba.operations.activity import activity
from amoeba.operations.add import AddRequest, add, names_no_member
from amoeba.operations.answer import record_answer
from amoeba.operations.answer_case import is_for_case
from amoeba.operations.cancel import cancel
from amoeba.operations.carry_stop import carry_stop
from amoeba.operations.changes import changes
from amoeba.operations.deadline import check_within_deadline
from amoeba.operations.decisions import decisions
from amoeba.operations.dismiss import dismiss
from amoeba.operations.here_document import (
    HereCaller,
    HereCheckout,
    HereNotAProject,
)
from amoeba.operations.inbox import inbox
from amoeba.operations.list_view import list_view
from amoeba.operations.mark_read import mark_read
from amoeba.operations.names import OperationName
from amoeba.operations.needs_you import needs_you
from amoeba.operations.reply import reply
from amoeba.operations.report_release import report_release_swept
from amoeba.operations.retract import retract
from amoeba.operations.rm import rm
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.send import send
from amoeba.operations.served_types import (
    CALLER_GATHER,
    DOOR_GATHER,
    NOTHING_GATHERED,
    SEND_GATHER,
    SESSION_GATHER,
    ClientValues,
    Gather,
    HereKind,
    ServedEdges,
    ServedResult,
)
from amoeba.operations.session_view import session
from amoeba.operations.standing import standing
from amoeba.operations.status import status
from amoeba.operations.steps.limits import resume_claim_seconds
from amoeba.operations.withdraw import withdraw
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from amoeba.wire.times import MCP_CALL_DEADLINE_SECONDS


def gather_caller_always(document: object) -> Gather:
    return CALLER_GATHER


def gather_caller_and_session(document: object) -> Gather:
    return SESSION_GATHER


def gather_status(document: object) -> Gather:
    return Gather(here=HereKind.CALLER, runs=True)


def gather_add(document: object) -> Gather:
    try:
        request = AddRequest.model_validate(document)
    except ValidationError:
        # Not a valid request: add rejects it as malformed, and needs no gather.
        return NOTHING_GATHERED
    return Gather(here=HereKind.CHECKOUT if names_no_member(request) else None)


def gather_rm(document: object) -> Gather:
    return CALLER_GATHER if rm_module.needs_here(document) else NOTHING_GATHERED


def gather_list(document: object) -> Gather:
    return CALLER_GATHER if list_view_module.needs_here(document) else NOTHING_GATHERED


def gather_said(document: object) -> Gather:
    return CALLER_GATHER if said_module.needs_here(document) else NOTHING_GATHERED


type Runner = Callable[[Store, object, ServedEdges, ClientValues], ServedResult]


def _caller(values: ClientValues) -> HereCaller | HereNotAProject:
    here = values.here
    if isinstance(here, HereCaller | HereNotAProject):
        return here
    raise AssertionError("the operation needs the gathered caller; none was parsed")


def _runs(values: ClientValues) -> RunsDocument:
    if values.runs is None:
        raise AssertionError("the operation needs the gathered runs; none was parsed")
    return values.runs


def run_decisions(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return decisions(store, document, now=edges.clock())


def run_mark_read(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return mark_read(store, document)


def run_dismiss(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return dismiss(
        store,
        edges.load_config(),
        document,
        clock=edges.clock,
        via=_door(OperationName.DISMISS, values),
        door_version=edges.door_version,
    )


def run_retract(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return retract(store, document, clock=edges.clock)


def run_standing(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return standing(
        store,
        document,
        max_chars=edges.load_config().passages_max_chars,
        now=edges.clock(),
    )


def run_withdraw(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return withdraw(store, document, now=edges.clock())


def run_add(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    here = values.here
    if here is not None and not isinstance(here, HereCheckout | HereNotAProject):
        raise AssertionError("add was given the caller, not the checkout")
    return add(store, edges.load_config(), document, here=here)


def run_rm(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    here = values.here
    if here is not None and not isinstance(here, HereCaller | HereNotAProject):
        raise AssertionError("rm was given a checkout, not the caller")
    return rm(store, edges.load_config(), document, here=here)


def run_list(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    here = values.here
    if here is not None and not isinstance(here, HereCaller | HereNotAProject):
        raise AssertionError("list was given a checkout, not the caller")
    return list_view(
        store,
        edges.load_config(),
        document,
        here=here,
        clock=edges.clock,
        door_version=edges.door_version,
    )


def run_status(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return status(
        store,
        edges.load_config(),
        document,
        here=_caller(values),
        runs=_runs(values),
        clock=edges.clock,
        door_version=edges.door_version,
    )


def run_inbox(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return inbox(
        store,
        document,
        here=_caller(values),
        clock=edges.clock,
        stale_seconds=edges.load_config().session_stale_seconds,
        session_id=values.session_id,
    )


def run_send(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return send(
        store,
        edges.load_config(),
        document,
        here=_caller(values),
        clock=edges.clock,
        logs_dir=_logs_dir(edges, values),
        door_version=edges.door_version,
    )


def _logs_dir(edges: ServedEdges, values: ClientValues) -> Path:
    """The calling machine's logs directory: its own with no client file, the one the
    client sent through the door (262 D8)."""
    if edges.local is not None:
        return edges.local.logs_dir
    if values.logs_dir is None:
        raise AssertionError("send needs the gathered logs directory; none was parsed")
    return values.logs_dir


def gather_send(document: object) -> Gather:
    return SEND_GATHER


def gather_door(document: object) -> Gather:
    return DOOR_GATHER


def _door(name: OperationName, values: ClientValues) -> Door:
    if values.via is None:
        raise AssertionError(f"{name} needs the door it came through; none was parsed")
    return values.via


def run_answer(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    """The hub part of ``answer`` (262 D7); the client part runs the resume."""
    via = _door(OperationName.ANSWER, values)
    config = edges.load_config()
    resumes = not is_for_case(document)
    if resumes and edges.local is None and via is Door.MCP:
        # On the hub: the MCP door's call must outlast the whole of an answer, the
        # claim's life included, so the check comes before anything is recorded (D9).
        check_within_deadline(
            config,
            resume_claim_seconds(config),
            MCP_CALL_DEADLINE_SECONDS,
            config_in=" in the hub's config.yaml",
        )
    return record_answer(
        store,
        config,
        document,
        now=edges.clock(),
        via=via,
        door_version=edges.door_version,
    )


def run_reply(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return reply(
        store,
        edges.load_config(),
        document,
        here=_caller(values),
        clock=edges.clock,
        session_id=values.session_id,
    )


def run_cancel(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return cancel(
        store, edges.load_config(), document, here=_caller(values), clock=edges.clock
    )


def run_changes(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return changes(store, document, here=_caller(values))


def run_report_release(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return report_release_swept(
        store, edges.load_config(), document, here=_caller(values), clock=edges.clock
    )


def run_said(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    here = values.here
    if not isinstance(here, HereCaller | HereNotAProject):
        here = None  # only the bare form gathers the caller
    return said_module.said(store, document, here, edges.clock)


def run_session(
    store: Store, document: object, edges: ServedEdges, _values: ClientValues
) -> ServedResult:
    return session(
        store, document, edges.load_config(), edges.clock, edges.door_version
    )


def run_needs_you(
    store: Store, document: object, edges: ServedEdges, _values: ClientValues
) -> ServedResult:
    return needs_you(
        store, document, edges.load_config(), edges.clock, edges.door_version
    )


def run_activity(
    store: Store, document: object, edges: ServedEdges, _values: ClientValues
) -> ServedResult:
    return activity(
        store,
        document,
        edges.clock,
        stale_seconds=edges.load_config().session_stale_seconds,
    )


def run_carry_stop(
    store: Store, document: object, edges: ServedEdges, values: ClientValues
) -> ServedResult:
    return carry_stop(
        store,
        edges.load_config(),
        document,
        now=edges.clock(),
        via=_door(OperationName.CARRY_STOP, values),
    )
