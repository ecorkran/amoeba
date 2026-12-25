"""``machine_report``: store a machine's own report, then close what it shows is over
(slice 383, D6, D7).

The report is taken only while its claim is still the machine's, so a slow child never
replaces what ``status`` or a later child stored. A document that holds only a problem
keeps the last good report and its time.

After a stored report the machine's open questions of every member are judged as
``status`` judges its scope's. Only those last changed before the claim: the runs were
read after it, so a question recorded meanwhile is never closed by a listing from before
its pause. Both times are the hub's.
"""

from __future__ import annotations

from amoeba.operations.question_judge import judge_in
from amoeba.operations.question_sweep_scope import run_fates
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_report_machine import (
    MachineReportOutcome,
    MachineReportReply,
    MachineReportRequest,
)
from amoeba.store.machine_runs import (
    put_machine_runs,
    record_report_problem,
    report_claim_of,
)
from amoeba.store.machines import acting_machine_id
from amoeba.store.question_closing import open_rows_of_machine


def machine_report(
    context: StepContext, request: MachineReportRequest
) -> MachineReportReply:
    config = context.require_config()
    transaction = context.transaction
    machine_id = acting_machine_id(transaction)
    claim = report_claim_of(transaction, machine_id)
    if claim is None or claim.claim_id != request.claim_id:
        return MachineReportReply(outcome=MachineReportOutcome.SUPERSEDED)
    runs = request.runs
    if runs.listing_problem is not None:
        record_report_problem(transaction, machine_id, runs.listing_problem)
        return MachineReportReply(outcome=MachineReportOutcome.STORED)
    put_machine_runs(transaction, runs.model_dump_json(), context.now)
    before_the_claim = [
        row
        for row in open_rows_of_machine(transaction, machine_id)
        if row.updated_at < claim.claimed_at
    ]
    judge_in(transaction, config, run_fates(before_the_claim, runs), context.now)
    return MachineReportReply(outcome=MachineReportOutcome.STORED)
