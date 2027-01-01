"""A store with what ``needs_you`` lists (slice 383): questions, sessions and stored
reports on the machines ``local`` and ``beta`` of ``work_support``'s rig, each written
through the store functions."""

from __future__ import annotations

from datetime import datetime, timedelta

from hub.call_support import CLIENT_VERSION
from store.case_support import case_row, insert_case_row
from store.question_support import MEMBER_ID, NOW, waiting_question
from store.seed import insert_checkout

from amoeba.operations.needs_you import needs_you
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouMachine,
    NeedsYouOutcome,
    NeedsYouResult,
)
from amoeba.operations.runs_document import (
    PAUSED_STATUS,
    LookupKind,
    OpenRun,
    RunCheckpoint,
    RunFileFacts,
    RunLookup,
    RunsDocument,
)
from amoeba.store.answers import add_pm_answer, record_resume
from amoeba.store.case_values import CaseState
from amoeba.store.machine_removal import close_machine_work
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.machines import (
    ActingMachine,
    machine_id_by_name,
    remove_machine,
)
from amoeba.store.models import QuestionKey, Session
from amoeba.store.questions import insert_question
from amoeba.store.row_values import encode_timestamp
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.vocabulary import Door, ReportSource, ResumeOutcome, SessionState
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from amoeba.wire.times import DOOR_VERSION
from operations.work_support import CONFIG, AnyRig, Rig, seed_as

PAUSED_AT = "2026-11-10T09:00:00+00:00"
DIRECTORY = "/work/a"
CF_ID = "cf-member-a"
REFUSED_DETAIL = "the run is not paused"
CONVERSATION = "conversation-1"
SESSION = "a" * 32
ASKED = "Which one should I take?"
CASE_WAITS = timedelta(days=7)


def result_in(rig: AnyRig) -> NeedsYouResult:
    result = needs_you(rig.store, {}, CONFIG, lambda: rig.now, DOOR_VERSION)
    assert result.outcome is NeedsYouOutcome.LISTED
    return result


def entries_in(rig: AnyRig) -> tuple[NeedsYouEntry, ...]:
    return result_in(rig).entries


def machine_in(rig: Rig, name: str) -> NeedsYouMachine:
    (found,) = [each for each in result_in(rig).machines if each.name == name]
    return found


def wait_on_pm(
    rig: Rig,
    key: QuestionKey,
    *,
    machine: ActingMachine | None = None,
    member_id: str = MEMBER_ID,
    at: datetime = NOW,
) -> None:
    """A question that waits on the PM, whose run is on ``machine``."""

    def seed() -> None:
        with rig.store.write() as transaction:
            new = waiting_question(key, member_id=member_id)
            assert insert_question(transaction, new, now=at)

    seed_as(rig, rig.local if machine is None else machine, seed)


def answer_it(
    rig: Rig, key: QuestionKey, outcome: ResumeOutcome | None = None, text: str = "teal"
) -> int:
    """The PM's answer, with ``outcome`` recorded for its resume when one is given."""
    with rig.store.write() as transaction:
        seq = add_pm_answer(transaction, key, text, now=rig.now, via=Door.CLI)
        if outcome is not None:
            assert record_resume(
                transaction,
                seq,
                outcome,
                detail=REFUSED_DETAIL,
                log=None,
                at=rig.now,
                claim_id=None,
            )
    return seq


def session_says(
    rig: Rig,
    session_id: str,
    state: SessionState,
    line: str | None = None,
    *,
    machine: ActingMachine | None = None,
    member_id: str = MEMBER_ID,
    conversation: str | None = None,
    door_version: int = DOOR_VERSION,
    push_confirmed_at: datetime | None = None,
) -> None:
    """A live session that has just reported ``state``, by its hook when a
    ``conversation`` is given."""

    by_hook = conversation is not None

    def seed() -> None:
        session = Session(
            session_id=session_id,
            member_id=member_id,
            client="claude-code",
            directory=DIRECTORY,
            started_at=NOW,
            heartbeat_at=rig.now,
            push_confirmed_at=push_confirmed_at,
            client_version=CLIENT_VERSION,
            door_version=door_version,
        )
        with rig.store.write() as transaction:
            upsert_session(transaction, session)
            add_report(
                transaction,
                session,
                state=state,
                line=line,
                source=ReportSource.HOOK if by_hook else ReportSource.AGENT,
                hook_order=1 if by_hook else None,
                conversation_id=conversation,
                now=rig.now,
            )

    seed_as(rig, rig.local if machine is None else machine, seed)


def asks(
    rig: Rig,
    conversation: str = CONVERSATION,
    state: CaseState = CaseState.FOR_PM,
    **columns: object,
) -> int:
    """A case of the conversation, the user's since now unless a test says otherwise;
    its number. A member, an option or a time is given as its column."""
    now = encode_timestamp(rig.now)
    row: dict[str, object] = {
        "member_id": MEMBER_ID,
        "directory": DIRECTORY,
        "conversation_id": conversation,
        "asked": ASKED,
        "state_changed_at": now,
        "opened_at": now,
        "judge_by": now,
        "closes_at": encode_timestamp(rig.now + CASE_WAITS),
        "expires_at": encode_timestamp(rig.now + 2 * CASE_WAITS),
        **columns,
    }
    with rig.store.write() as transaction:
        return insert_case_row(transaction, case_row(state, **row))


def remove_the_machine(rig: Rig, name: str) -> None:
    """What ``amoeba hub rm`` does in its one transaction (``hub.admin.rm_machine``)."""
    with rig.store.write() as transaction:
        machine_id = machine_id_by_name(transaction, name)
        assert machine_id is not None
        close_machine_work(transaction, machine_id, name, rig.now)
        assert remove_machine(transaction, name, rig.now)


# --- a machine's stored report ----------------------------------------------------


def in_project(cf_id: str = CF_ID) -> RunLookup:
    return RunLookup(kind=LookupKind.PROJECT, project_id=cf_id)


def paused_run(  # noqa: PLR0913 - what a paused run can hold, each optional
    run_id: str = "run-1",
    *,
    kind: str | None = CheckpointKind.AGENT_QUESTION,
    question: str | None = "Which color?",
    paused_at: str | None = PAUSED_AT,
    directory: str | None = DIRECTORY,
    lookup: RunLookup | None = None,
    stopped_because: str | None = None,
    execution_mode: str = "sdk",
    run_file_problem: str | None = None,
) -> OpenRun:
    """A run paused on an agent's question in member ``member-a``'s checkout, unless a
    test says otherwise."""
    facts = RunFileFacts(
        params={}, execution_mode=execution_mode, working_directory=directory
    )
    return OpenRun(
        run_id=run_id,
        pipeline="slice",
        status=PAUSED_STATUS,
        working_directory=directory,
        checkpoint=RunCheckpoint(kind=kind, paused_at=paused_at, question=question),
        lookup=in_project() if lookup is None else lookup,
        run_file=facts if run_file_problem is None else None,
        run_file_problem=run_file_problem,
        stopped_because=stopped_because,
    )


def has_checkout(
    rig: Rig,
    machine: ActingMachine,
    member_id: str = MEMBER_ID,
    cf_id: str = CF_ID,
    path: str = DIRECTORY,
) -> None:
    def seed() -> None:
        with rig.store.write() as transaction:
            insert_checkout(
                transaction,
                member_id=member_id,
                cf_project_id=cf_id,
                path=path,
                now=NOW,
            )

    seed_as(rig, machine, seed)


def reports(rig: Rig, machine: ActingMachine, *runs: OpenRun) -> None:
    """``machine``'s report now holds ``runs``."""
    reports_text(rig, machine, RunsDocument(open_runs=runs).model_dump_json())


def reports_text(rig: Rig, machine: ActingMachine, document: str) -> None:
    def seed() -> None:
        with rig.store.write() as transaction:
            put_machine_runs(transaction, document, rig.now)

    seed_as(rig, machine, seed)


def session_waits(rig: Rig, conversation: str | None = CONVERSATION) -> None:
    """The session waits, having asked in the conversation."""
    session_says(
        rig, SESSION, SessionState.WAITING, "Say the word.", conversation=conversation
    )
