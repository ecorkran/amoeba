"""``status``: what is running, paused and waiting on the PM (slice 224, D2, D4, D8).

The flow: resolve the scope; read the store once; take the runs from the ``runs``
document (the client part read ``sq``, ``cf``, the run files and the calls log, 261
D11); place them; classify the paused ones; join the waiting questions. The store is
read first, so no subprocess runs inside a store transaction, and this module runs
none. The placement, classification and waiting-question steps are in
``status_placement``, ``status_runs`` and ``status_waiting``; the result models are in
``status_models`` and re-exported here.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    ValidationError,
)

from amoeba.config.user_config import NonBlank, UserConfig
from amoeba.operations.caller import NotAProject, NotInProgram, find_caller
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.message_sweep import sweep_messages
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.question_sweep_scope import sweep_scope
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import (
    RejectCode,
    unknown_program_problem,
    validation_problems,
)
from amoeba.operations.runs_document import (
    RunsDocument,
    standings,
)
from amoeba.operations.status_calls import attach_last_calls
from amoeba.operations.status_closed import closed_now_entries
from amoeba.operations.status_local import (
    file_problems,
    joined,
)
from amoeba.operations.status_machines import read_machines, store_calling_runs
from amoeba.operations.status_models import (
    HereEntry,
    HereKind,
    MemberStatus,
    ProgramStatus,
    SessionEntry,
    StatusOutcome,
    StatusResult,
    WakeStatus,
)
from amoeba.operations.status_needs_you import ScopedNeeds, read_scoped_needs
from amoeba.operations.status_placement import place_runs
from amoeba.operations.status_requests import MemberMessages, read_member_messages
from amoeba.operations.status_runs import (
    MemberRun,
    classify_runs,
    held_request_states,
)
from amoeba.operations.status_sessions import read_member_sessions
from amoeba.operations.status_waiting import MemberWaiting, waiting_entries
from amoeba.operations.steps.limits import pause_claim_seconds
from amoeba.operations.wake_status import read_member_wakes
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.errors import StoreRowError
from amoeba.store.machines import acting_machine_id, machines_called
from amoeba.store.memberships import programs_of
from amoeba.store.models import Member
from amoeba.store.programs import get_program, list_programs, members_of
from amoeba.store.question_closing import sweep_candidates_on_machine
from amoeba.store.questions import (
    latest_rows_by_run,
    open_questions,
)
from amoeba.store.store import Store, Transaction
from amoeba.upstream.squadron.errors import SquadronError

__all__ = [
    "ScopeRejected",
    "ScopedProgram",
    "StatusOutcome",
    "StatusRequest",
    "StatusResult",
    "resolve_scope",
    "status",
]


class StatusRequest(BaseModel):
    """What ``status`` is asked: optionally one program."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    program: NonBlank | None = None


@dataclass(frozen=True)
class ScopedProgram:
    """A program in scope with its members, possibly none."""

    program_id: str
    members: tuple[Member, ...]


@dataclass(frozen=True)
class ScopeRejected:
    """The scope could not be resolved from the request."""

    code: RejectCode
    problems: tuple[str, ...]


def resolve_scope(
    store: Store, here: HereCaller | HereNotAProject, program: str | None
) -> tuple[ScopedProgram, ...] | ScopeRejected:
    """The programs ``status`` covers (D2).

    ``program`` given: that program, or ``unknown_program`` listing the known ids.
    Otherwise the programs of the member whose checkout is ``here``, or every program
    when it is in none.
    """
    if program is not None:
        with store.read() as transaction:
            unknown = unknown_program_problem(transaction, program)
            if unknown is not None:
                return ScopeRejected(RejectCode.UNKNOWN_PROGRAM, (unknown,))
            return (_scoped(transaction, program),)
    with store.read() as transaction:
        resolved = find_caller(transaction, acting_machine_id(transaction), here)
        if isinstance(resolved, NotAProject | NotInProgram):
            return tuple(
                _scoped(transaction, entry.program_id)
                for entry in list_programs(transaction)
            )
        return tuple(
            _scoped(transaction, program_id)
            for program_id in programs_of(transaction, resolved.project_id)
        )


def here_member_id(store: Store, here: HereCaller | HereNotAProject) -> str | None:
    """The id of the member the calling directory is of, or ``None`` for no member."""
    with store.read() as transaction:
        resolved = find_caller(transaction, acting_machine_id(transaction), here)
    return resolved.project_id if isinstance(resolved, Member) else None


def here_entry(store: Store, here: HereCaller | HereNotAProject) -> HereEntry:
    """What the calling directory is, as ``cf status`` says of its own projects."""
    with store.read() as transaction:
        resolved = find_caller(transaction, acting_machine_id(transaction), here)
        match resolved:
            case NotAProject():
                return HereEntry(kind=HereKind.NOT_A_PROJECT)
            case NotInProgram():
                return HereEntry(kind=HereKind.NOT_IN_PROGRAM)
            case Member():
                return HereEntry(
                    kind=HereKind.MEMBER,
                    member=resolved.name,
                    programs=programs_of(transaction, resolved.project_id),
                )


def _scoped(transaction: Transaction, program_id: str) -> ScopedProgram:
    if get_program(transaction, program_id) is None:
        raise StoreRowError(f"program {program_id!r} vanished while it was read")
    return ScopedProgram(program_id, members_of(transaction, program_id))


def status(
    store: Store,
    config: UserConfig,
    document: object,
    *,
    here: HereCaller | HereNotAProject,
    runs: RunsDocument,
    clock: Callable[[], datetime],
    door_version: int,
) -> StatusResult:
    """What is running, paused and waiting on the PM, per program and member.

    ``here`` is the caller's gathered project and ``runs`` the machine's gathered runs.
    The close sweep judges only the calling machine's rows, from ``runs`` (it reads no
    disk, 262 D9); the pruning of scratch and logs is the client's, after this call.

    Raises:
        SquadronError: The document says ``sq runs list --json`` gave no usable
            listing.
        StoreError: The store cannot be used.
    """
    try:
        request = StatusRequest.model_validate(document)
    except ValidationError as error:
        return _rejected(RejectCode.MALFORMED, validation_problems(error))
    scope = resolve_scope(store, here, request.program)
    if isinstance(scope, ScopeRejected):
        return _rejected(scope.code, scope.problems)
    members = {m.project_id: m for entry in scope for m in entry.members}
    # Before the reads, so an expired request shows as recorded; a busy store is a
    # problem text, never a failure (the reads apply effective_state).
    message_problem = sweep_messages(store, config, clock())
    with store.read() as transaction:
        candidates = sweep_candidates_on_machine(
            transaction, list(members), acting_machine_id(transaction)
        )
        rows = latest_rows_by_run(transaction, list(members))
        requests = held_request_states(transaction, rows, clock())
    if runs.listing_problem is not None:
        raise SquadronError(
            "status needs `sq runs list --json` (Squadron with #303): "
            f"{runs.listing_problem}"
        )
    # The calling machine's report for the others to show (263 D11), after the listing
    # check so a call that fails there stores nothing.
    report_problem = store_calling_runs(store, runs, clock())
    # The listing is ``--all`` so the sweep can tell a finished run from an unknown
    # one; completed runs stay out of the per-member run lists, as before.
    with store.read() as transaction:
        by_checkout = _members_by_checkout(transaction, members)
    placement = place_runs(runs.open_runs, by_checkout)
    member_runs = classify_runs(
        placement.placed,
        rows,
        requests,
        pause_claim_seconds(config),
        clock(),
    )
    with_calls = attach_last_calls(member_runs, runs)
    member_runs = with_calls.runs
    names = _names(members)
    standing = standings(runs)
    swept = sweep_scope(store, config, candidates, runs, clock())
    # What is still open after the sweep. After a failed write that is everything,
    # shown as before the sweep.
    with store.read() as transaction:
        open_rows = open_questions(transaction, list(members))
        machines = machines_called(transaction)
        calling_machine = acting_machine_id(transaction)
        member_programs = {each: programs_of(transaction, each) for each in members}
    waiting = waiting_entries(open_rows, standing, machines, calling_machine)
    messages = read_member_messages(store, members, clock())
    sessions = read_member_sessions(
        store,
        members,
        clock(),
        stale_seconds=config.session_stale_seconds,
        silent_seconds=config.session_silent_seconds,
        hub_door_version=door_version,
    )
    wakes = read_member_wakes(store, members, clock(), config, door_version)
    where = here_entry(store, here)
    # With no program asked for and from outside any member, the whole list, members in
    # no program included (383 D3).
    everywhere = request.program is None and where.kind is not HereKind.MEMBER
    # After the report and the sweep, so it holds what is paused here now.
    needs = read_scoped_needs(
        store, config, clock(), door_version, None if everywhere else members
    )
    return StatusResult(
        outcome=StatusOutcome.LISTED,
        here=where,
        notice=QUOTED_DATA_NOTICE
        if _shows_others_text(messages, member_runs, waiting, sessions, needs)
        else None,
        needs_you=needs.entries,
        needs_you_elsewhere=needs.elsewhere,
        programs=tuple(
            _program_status(
                entry, names, member_runs, waiting, messages, sessions, wakes
            )
            for entry in scope
        ),
        unplaced_runs=placement.unplaced,
        closed_now=closed_now_entries(swept, member_programs, names),
        sweep_problem=joined(message_problem, report_problem, swept.problem),
        file_problems=file_problems(runs, with_calls.problems, ()),
        hub_door_version=door_version,
        machines=needs.beside(read_machines(store, door_version)),
    )


def _shows_others_text(
    messages: dict[str, MemberMessages],
    runs: list[MemberRun],
    waiting: list[MemberWaiting],
    sessions: dict[str, tuple[SessionEntry, ...]],
    needs: ScopedNeeds,
) -> bool:
    """Whether any entry shown came from another agent: a request, a rejected call,
    a held run, a waiting entry whose reason is its request's (242 D9), a session
    whose report has a line (381), or anything that needs the PM (383 D3)."""
    if needs.entries:
        return True
    if any(item.requests or item.rejected_calls for item in messages.values()):
        return True
    if any(item.entry.pause is PauseClass.WAITING_ON_REQUEST for item in runs):
        return True
    if any(
        entry.report is not None and entry.report.line is not None
        for entries in sessions.values()
        for entry in entries
    ):
        return True
    return any(item.entry.request_id is not None for item in waiting)


def _rejected(code: RejectCode, problems: tuple[str, ...]) -> StatusResult:
    return StatusResult(
        outcome=StatusOutcome.REJECTED, rejection=code, problems=problems
    )


def _members_by_checkout(
    transaction: Transaction, members: dict[str, Member]
) -> dict[str, Member]:
    """The members in scope by the Context Forge project id of each of their checkouts
    on this machine: a run is placed by its directory's project (261 D11)."""
    return {
        checkout.cf_project_id: members[checkout.member_id]
        for checkout in checkouts_on_machine(
            transaction, acting_machine_id(transaction)
        )
        if checkout.member_id in members
    }


def _names(members: dict[str, Member]) -> dict[str, str]:
    """The stored name of each member in scope (261 D13)."""
    return {project_id: member.name for project_id, member in members.items()}


def _program_status(
    entry: ScopedProgram,
    names: dict[str, str],
    runs: list[MemberRun],
    waiting: list[MemberWaiting],
    messages: dict[str, MemberMessages],
    sessions: dict[str, tuple[SessionEntry, ...]],
    wakes: dict[str, WakeStatus],
) -> ProgramStatus:
    return ProgramStatus(
        program=entry.program_id,
        members=tuple(
            MemberStatus(
                member=MemberName(id=member.project_id, name=names[member.project_id]),
                runs=tuple(
                    run.entry for run in runs if run.member_id == member.project_id
                ),
                waiting_on_pm=tuple(
                    item.entry
                    for item in waiting
                    if item.member_id == member.project_id
                ),
                requests=messages[member.project_id].requests,
                rejected_calls=messages[member.project_id].rejected_calls,
                sessions=sessions[member.project_id],
                wake=wakes.get(member.project_id),
            )
            for member in entry.members
        ),
    )
