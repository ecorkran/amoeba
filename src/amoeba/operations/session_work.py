"""The questions and runs of a running session's checkout (slice 382, D3, D4).

They are the checkout's and not the session's: two sessions of one member in one
checkout have the same ones. Both come from the session's own machine.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from amoeba.operations.list_sessions import SessionRow
from amoeba.operations.same_checkout import same_checkout
from amoeba.operations.session_models import SESSION_LIST_LIMIT, SessionQuestion
from amoeba.operations.status_machine_models import MachineRunLine
from amoeba.operations.status_machines import reported_run_lines
from amoeba.store.answers import latest_answer
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.machine_runs import get_machine_runs
from amoeba.store.questions import member_questions_on_machine
from amoeba.store.sessions import session_machine_id
from amoeba.store.store import Transaction


@dataclass(frozen=True)
class CheckoutWork:
    """``SessionResult``'s fields of the same names. An ended session has none of it:
    the row that held its directory is gone."""

    questions: tuple[SessionQuestion, ...] = ()
    questions_more: bool = False
    runs: tuple[MachineRunLine, ...] = ()
    runs_reported_at: datetime | None = None
    runs_problem: str | None = None


def checkout_work(transaction: Transaction, row: SessionRow) -> CheckoutWork:
    """The work in the checkout the session of ``row`` runs in."""
    machine_id = session_machine_id(transaction, row.session_id)
    if machine_id is None:
        raise AssertionError("a listed session has a row in the same read")
    registered = tuple(
        checkout.path for checkout in checkouts_on_machine(transaction, machine_id)
    )

    def is_here(path: str) -> bool:
        return same_checkout(path, row.directory, registered)

    records = [
        record
        for record in member_questions_on_machine(
            transaction, row.member_id, machine_id
        )
        if is_here(record.checkout)
    ]
    questions = tuple(
        SessionQuestion.from_record(record, latest_answer(transaction, record.key))
        for record in records[:SESSION_LIST_LIMIT]
    )
    questions_more = len(records) > SESSION_LIST_LIMIT
    report = get_machine_runs(transaction, machine_id)
    if report is None:
        return CheckoutWork(questions, questions_more)
    lines, problem = reported_run_lines(report)
    return CheckoutWork(
        questions,
        questions_more,
        runs=tuple(
            line
            for line in lines
            if line.directory is not None and is_here(line.directory)
        ),
        runs_reported_at=report.reported_at,
        runs_problem=problem,
    )
