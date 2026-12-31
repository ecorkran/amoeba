"""``list``: what is registered (slice 229, D3; slice 269, D5).

With no subject it is every member, from any directory, with the caller's place and the
members of the caller's programs first; ``program`` narrows it, and ``all`` adds the
questions that settled within ``prune_after_days`` (``settled``). It reads no run and
sweeps nothing. The subjects ``programs``, ``members`` and ``dependencies`` give the
registered views of ``list_registry``, and ``standing`` the standing answers (slice 230,
D4), with ``all`` adding withdrawn ones. ``machines`` is every machine that may call,
and ``sessions`` every live session of an active member (380 D7). ``rules`` is the rules
files each machine last reported (385 D1), and ``mandates`` what the user told sessions
to carry on with, with ``all`` the ended ones too (325). A rejected ``list`` is a
rejected ``status`` result.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any, Final, Literal

from pydantic import ValidationError, field_validator

from amoeba.config.user_config import NonBlank, UserConfig
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.list_mandates import list_mandates
from amoeba.operations.list_registry import (
    DependenciesView,
    MachinesView,
    MemberRow,
    MembersView,
    ProgramsView,
    StandingView,
    dependencies_view,
    machines_view,
    members_view,
    programs_view,
    standing_view,
)
from amoeba.operations.list_rules import RulesView, rules_view
from amoeba.operations.list_sessions import SessionsView, list_sessions
from amoeba.operations.mandate_models import MandatesView
from amoeba.operations.reject_codes import (
    RejectCode,
    unknown_program_problem,
    validation_problems,
)
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.status import here_entry, here_member_id
from amoeba.operations.status_models import HereEntry, StatusOutcome, StatusResult
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.errors import StoreRowError
from amoeba.store.programs import get_member_any, list_programs
from amoeba.store.settled import SettledQuestion, settled_since
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ClosedReason


class ListSubject(StrEnum):
    """What ``list`` shows besides the default view."""

    PROGRAMS = "programs"
    MEMBERS = "members"
    DEPENDENCIES = "dependencies"
    STANDING = "standing"
    MACHINES = "machines"
    SESSIONS = "sessions"
    RULES = "rules"
    MANDATES = "mandates"


#: The singular forms the CLI and the tool also take; each names one subject.
SUBJECT_ALIASES: Final[Mapping[str, ListSubject]] = {
    "program": ListSubject.PROGRAMS,
    "member": ListSubject.MEMBERS,
    "dependency": ListSubject.DEPENDENCIES,
    "machine": ListSubject.MACHINES,
    "session": ListSubject.SESSIONS,
    "rule": ListSubject.RULES,
    "mandate": ListSubject.MANDATES,
}
#: The subjects ``all`` does not apply to.
ALL_NOT_ACCEPTED: Final = frozenset(
    {
        ListSubject.MEMBERS,
        ListSubject.DEPENDENCIES,
        ListSubject.MACHINES,
        ListSubject.SESSIONS,
        ListSubject.RULES,
    }
)
#: The subjects ``program`` does not apply to: a standing answer of reach ``all``
#: reaches every program, so no program narrows the list honestly; and a machine is
#: not a program's; nor is a session (it lists every active member's) or a mandate.
PROGRAM_NOT_ACCEPTED: Final = frozenset(
    {
        ListSubject.STANDING,
        ListSubject.MACHINES,
        ListSubject.SESSIONS,
        ListSubject.MANDATES,
    }
)


class ListRequest(FrozenModel):
    subject: ListSubject | None = None
    #: Default view: add what settled. ``programs``: add programs with no members.
    all: bool = False
    program: NonBlank | None = None

    @field_validator("subject", mode="before")
    @classmethod
    def _singular_names_the_same_subject(cls, value: Any) -> Any:
        if isinstance(value, str) and value in SUBJECT_ALIASES:
            return SUBJECT_ALIASES[value]
        return value


class SettledEntry(FrozenModel):
    """A question that settled recently, for the PM's own review."""

    #: Every program the member's rows name, sorted (267 D7).
    programs: tuple[str, ...]
    member_id: str
    #: Null when Context Forge no longer lists the member.
    member_name: str | None
    run_id: str
    paused_at: str
    question: str
    #: ``pm`` or ``answerer`` for an answer; a closed reason otherwise.
    ended: AnsweredBy | ClosedReason
    settled_at: datetime


class DefaultListView(FrozenModel):
    """``list`` with no subject: where the caller is, and every member, those of the
    caller's programs first; ``--program`` alone narrows it."""

    outcome: Literal[StatusOutcome.LISTED]
    here: HereEntry
    #: The id of the member in ``here``, which its row is matched on: a name is a label.
    here_id: str | None
    #: Every program, or ``--program``'s, those with no members included.
    programs: tuple[str, ...]
    members: tuple[MemberRow, ...]
    #: ``None`` when ``all`` was not given.
    settled: tuple[SettledEntry, ...] | None = None

    def document(self) -> dict[str, object]:
        """The JSON document; ``settled`` is in it only with ``all``."""
        absent = {"settled"} if self.settled is None else set[str]()
        return self.model_dump(mode="json", exclude=absent)


type ListOutcome = (
    DefaultListView
    | StatusResult
    | ProgramsView
    | MembersView
    | DependenciesView
    | StandingView
    | MachinesView
    | SessionsView
    | RulesView
    | MandatesView
)


def _rejected(code: RejectCode, problems: tuple[str, ...]) -> StatusResult:
    return StatusResult(
        outcome=StatusOutcome.REJECTED, rejection=code, problems=problems
    )


def list_view(
    store: Store,
    config: UserConfig,
    document: object,
    *,
    here: HereCaller | HereNotAProject | None,
    clock: Callable[[], datetime],
    door_version: int,
) -> ListOutcome:
    """Apply the ``list`` request ``document``, which is validated here.

    ``here`` is the caller's gathered project, needed by the default view only
    (``needs_here`` says when).

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        request = ListRequest.model_validate(document)
    except ValidationError as error:
        return _rejected(RejectCode.MALFORMED, validation_problems(error))
    subject = request.subject
    if request.all and subject is not None and subject in ALL_NOT_ACCEPTED:
        return _rejected(
            RejectCode.MALFORMED,
            (f"all does not apply to {subject.value}",),
        )
    if request.program is not None:
        if subject is not None and subject in PROGRAM_NOT_ACCEPTED:
            return _rejected(
                RejectCode.MALFORMED,
                (f"program does not apply to {subject.value}",),
            )
        with store.read() as transaction:
            unknown = unknown_program_problem(transaction, request.program)
        if unknown is not None:
            return _rejected(RejectCode.UNKNOWN_PROGRAM, (unknown,))
    match subject:
        case None:
            return _default_view(store, config, request, here, clock)
        case ListSubject.PROGRAMS:
            return programs_view(store, program=request.program, show_empty=request.all)
        case ListSubject.MEMBERS:
            return members_view(store, config, program=request.program)
        case ListSubject.DEPENDENCIES:
            return dependencies_view(store, program=request.program)
        case ListSubject.STANDING:
            return standing_view(store, include_withdrawn=request.all)
        case ListSubject.MACHINES:
            return machines_view(store, door_version)
        case ListSubject.SESSIONS:
            return list_sessions(store, config, clock, door_version)
        case ListSubject.RULES:
            return rules_view(store, program=request.program)
        case ListSubject.MANDATES:
            return list_mandates(store, config, clock(), include_ended=request.all)


def _default_view(
    store: Store,
    config: UserConfig,
    request: ListRequest,
    here: HereCaller | HereNotAProject | None,
    clock: Callable[[], datetime],
) -> DefaultListView:
    if here is None:
        raise ValueError("the default list view needs the gathered caller")
    caller = here_entry(store, here)
    with store.read() as transaction:
        known = tuple(entry.program_id for entry in list_programs(transaction))
    programs = known if request.program is None else (request.program,)
    own = set(caller.programs)
    rows = members_view(store, config, program=request.program).members
    return DefaultListView(
        outcome=StatusOutcome.LISTED,
        here=caller,
        here_id=here_member_id(store, here),
        # Both sorts are stable: the caller's own come first, the rest as they were.
        programs=tuple(sorted(programs, key=lambda each: each not in own)),
        members=tuple(sorted(rows, key=lambda row: own.isdisjoint(row.programs))),
        settled=_settled(store, config, request.program, clock())
        if request.all
        else None,
    )


def _settled(
    store: Store, config: UserConfig, program: str | None, now: datetime
) -> tuple[SettledEntry, ...]:
    """What settled within ``prune_after_days``; ``program`` (``--program``) alone
    narrows it, so a member checkout still sees every program's."""
    since = now - timedelta(days=config.prune_after_days)
    with store.read() as transaction:
        settled = settled_since(transaction, since)
        names = {
            item.member_id: _stored_name(transaction, item.member_id)
            for item in settled
        }
    return tuple(_entry(item, names) for item in settled if _in_scope(item, program))


def _stored_name(transaction: Transaction, member_id: str) -> str:
    """The name the store holds for a member, removed members included."""
    member = get_member_any(transaction, member_id)
    if member is None:
        raise StoreRowError(f"settled question of {member_id!r}, a member not in store")
    return member.name


def needs_here(document: object) -> bool:
    """Whether the gathered caller is needed: the default view (no subject) only.

    A document that does not parse needs nothing; ``list_view`` rejects it."""
    try:
        request = ListRequest.model_validate(document)
    except ValidationError:
        # Not a valid request: list_view returns the malformed rejection, no caller.
        return False
    return request.subject is None


def _in_scope(item: SettledQuestion, program: str | None) -> bool:
    return program is None or program in item.programs


def _entry(item: SettledQuestion, names: Mapping[str, str]) -> SettledEntry:
    return SettledEntry(
        programs=item.programs,
        member_id=item.member_id,
        member_name=names[item.member_id],
        run_id=item.key.run_id,
        paused_at=item.key.paused_at,
        question=item.question,
        ended=item.ended,
        settled_at=item.settled_at,
    )
