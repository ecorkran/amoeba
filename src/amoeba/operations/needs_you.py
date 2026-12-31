"""``needs_you``: everything that waits on the PM, on every machine (slice 383, D1).

:func:`needs_you_in` is the one definition of what needs the PM. ``needs_you`` gives it
whole, to a terminal, a tool and the page; ``status`` gives it for its scope (D3). It
reads the store alone, in one transaction, and asks no machine anything: a machine's
runs are the ones it last reported.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.needs_you_cases import case_and_session_entries
from amoeba.operations.needs_you_members import ShownMembers
from amoeba.operations.needs_you_messages import message_entries
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouMachine,
    NeedsYouOutcome,
    NeedsYouPart,
    NeedsYouPeriod,
    NeedsYouRequest,
    NeedsYouResult,
    NeedsYouRun,
    Stalls,
    WaitingWork,
    WaitingWorkKind,
)
from amoeba.operations.needs_you_order import in_order
from amoeba.operations.needs_you_runs import (
    MachineReport,
    paused_run_entries,
    read_reports,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode, validation_problems
from amoeba.operations.shown_commands import (
    answer_command,
    dismiss_command,
    handle_pause_command,
)
from amoeba.operations.steps.limits import pause_claim_seconds, resume_claim_seconds
from amoeba.store.case_measure import case_measure
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    MachineRow,
    list_machines,
)
from amoeba.store.models import QuestionKey, QuestionRecord
from amoeba.store.questions import refused_questions, waiting_questions
from amoeba.store.store import Store, Transaction
from amoeba.store.work import dead_claim_work, resume_work


def needs_you(
    store: Store,
    document: object,
    config: UserConfig,
    clock: Callable[[], datetime],
    hub_door_version: int,
) -> NeedsYouResult:
    """Everything that waits on the PM.

    Raises:
        StoreError: The store cannot be used.
    """
    try:
        NeedsYouRequest.model_validate(document)
    except ValidationError as error:
        return NeedsYouResult(
            outcome=NeedsYouOutcome.REJECTED,
            rejection=RejectCode.MALFORMED,
            problems=validation_problems(error),
        )
    with store.read() as transaction:
        now = clock()
        entries, machines = needs_you_in(transaction, config, now, hub_door_version)
        measure = tuple(
            NeedsYouPeriod(**asdict(counts))
            for counts in case_measure(transaction, now)
        )
    return NeedsYouResult(
        outcome=NeedsYouOutcome.LISTED,
        notice=QUOTED_DATA_NOTICE if entries else None,
        entries=entries,
        machines=machines,
        measure=measure,
    )


def needs_you_in(
    transaction: Transaction, config: UserConfig, now: datetime, hub_door_version: int
) -> tuple[tuple[NeedsYouEntry, ...], tuple[NeedsYouMachine, ...]]:
    """Every entry, in order, and every machine that can call, by name."""
    rows = list_machines(transaction)
    reports = read_reports(transaction)
    members = ShownMembers(transaction)
    entries = [
        *_question_entries(transaction, rows, members),
        *case_and_session_entries(transaction, config, now, members, hub_door_version),
        *message_entries(transaction, config, now, members),
        *paused_run_entries(transaction, reports.values(), members, config, now),
    ]
    machines = tuple(
        _machine(transaction, row, reports.get(row.machine_id), config, now, members)
        for row in rows
        if _can_call(row)
    )
    return in_order(entries), machines


def _can_call(row: MachineRow) -> bool:
    """A joined machine, or the one machine of a store with no hub: what the owner's
    read of ``read_machines`` lists."""
    return row.has_token or row.name == LOCAL_MACHINE_NAME


# --- questions and refused resumes ---------------------------------------------


def _question_entries(
    transaction: Transaction, rows: list[MachineRow], members: ShownMembers
) -> list[NeedsYouEntry]:
    names = {row.machine_id: row.name for row in rows}
    waiting = [
        _question_entry(question, names, members)
        for question in waiting_questions(transaction)
    ]
    refused = [
        _question_entry(question, names, members).model_copy(
            update={
                "kind": NeedsYouKind.REFUSED_RESUME,
                "since": answer.resume_at,
                "commands": (
                    handle_pause_command(question.key.run_id, Path(question.checkout)),
                ),
                "run_on": _machine_name(question, names),
                "run": _question_run(question).model_copy(
                    update={
                        "answer": answer.answer,
                        "resume_detail": answer.resume_detail,
                    }
                ),
            }
        )
        for question, answer in refused_questions(transaction)
    ]
    return [*waiting, *refused]


def _question_entry(
    question: QuestionRecord, names: dict[int, str], members: ShownMembers
) -> NeedsYouEntry:
    member = members.of(question.member_id)
    return NeedsYouEntry(
        kind=NeedsYouKind.QUESTION,
        part=NeedsYouPart.DECIDE,
        stalls=Stalls.RUN,
        since=question.claimed_at,
        member=member.name,
        programs=member.programs,
        machine=_machine_name(question, names),
        text=question.question,
        commands=(answer_command(question.key), dismiss_command(question.key)),
        run_on=None,
        run=_question_run(question),
    )


def _question_run(question: QuestionRecord) -> NeedsYouRun:
    return NeedsYouRun(
        run_id=question.key.run_id,
        paused_at=question.key.paused_at,
        directory=question.checkout,
        slice_label=question.slice_label,
        waiting_reason=question.waiting_reason,
        waiting_detail=question.waiting_detail,
    )


def _machine_name(question: QuestionRecord, names: dict[int, str]) -> str | None:
    return None if question.machine_id is None else names[question.machine_id]


# --- machines ---------------------------------------------------------------------


def _machine(
    transaction: Transaction,
    row: MachineRow,
    report: MachineReport | None,
    config: UserConfig,
    now: datetime,
    members: ShownMembers,
) -> NeedsYouMachine:
    problem = row.report_problem
    if problem is None and report is not None:
        problem = report.problem
    return NeedsYouMachine(
        name=row.name,
        last_called_at=row.last_called_at,
        runs_reported_at=None if report is None else report.reported_at,
        runs_problem=problem,
        waiting_work=waiting_work_of(transaction, row.machine_id, config, now, members),
    )


def waiting_work_of(
    transaction: Transaction,
    machine_id: int,
    config: UserConfig,
    now: datetime,
    members: ShownMembers,
) -> tuple[WaitingWork, ...]:
    """The answers and the stopped claims the machine takes up at its next call: what
    the work flag is raised for, less what the PM has no command for."""
    answers = [
        _waiting(
            QuestionKey(work.run_id, work.paused_at),
            work.member_id,
            WaitingWorkKind.ANSWER,
            work.recorded_at,
            members,
        )
        for work in resume_work(
            transaction, machine_id, now, resume_claim_seconds(config)
        )
    ]
    claims = [
        _waiting(
            question.key,
            question.member_id,
            WaitingWorkKind.QUESTION,
            question.claimed_at,
            members,
        )
        for question in dead_claim_work(
            transaction,
            machine_id,
            now,
            pause_claim_seconds(config),
            float(config.answering_wait_seconds),
        )
    ]
    return (*answers, *claims)


def _waiting(
    key: QuestionKey,
    member_id: str,
    kind: WaitingWorkKind,
    since: datetime,
    members: ShownMembers,
) -> WaitingWork:
    return WaitingWork(
        run_id=key.run_id,
        paused_at=key.paused_at,
        member=members.of(member_id).name,
        kind=kind,
        since=since,
        commands=(dismiss_command(key),),
    )
