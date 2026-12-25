"""``amoeba report-machine CLAIM_ID``: internal, started by the after-step (slice 383,
D6). It reads this machine's Squadron runs and sends them in one ``machine_report``.
CLI only: no operation, no tool."""

from __future__ import annotations

import argparse
from typing import Any

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.help_format import add_command
from amoeba.config.home import StateLayout
from amoeba.operations.deps import Deps
from amoeba.operations.run_gather import gather_report_runs
from amoeba.operations.steps.models import MACHINE_REPORT, OPEN_RUNS
from amoeba.operations.steps.models_report_machine import (
    MachineReportOutcome,
    MachineReportRequest,
)
from amoeba.operations.steps.models_runs import OpenRunsReply, OpenRunsRequest
from amoeba.operations.store_steps import Steps
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.wiring import default_deps, load_config
from amoeba.wiring_door import steps_for
from amoeba.wiring_steps import LastReply


def register_report_machine(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        REPORT_MACHINE_COMMAND,
        "internal: report this machine's runs (started by Amoeba, not for people)",
        listed=False,
    )
    parser.set_defaults(cli_only=REPORT_MACHINE_COMMAND)
    parser.add_argument("claim_id", help="the report claim's id, from claim_work")
    return parser


def run_report_machine(layout: StateLayout, claim_id: str) -> int:
    """Report the runs; 0 whether the report was stored or superseded.

    Raises:
        StoreError: The store cannot be used.
        HubUnreachableError, HubRefusedError, StepReplyError: A door step failed.
    """
    deps = default_deps(layout)
    # It runs no after-step, as ``resume-run`` runs none.
    with steps_for(layout, LastReply(), load_config) as steps:
        report_machine(steps, deps, claim_id)
    return EXIT_OK


def report_machine(steps: Steps, deps: Deps, claim_id: str) -> MachineReportOutcome:
    """Read the runs under ``claim_id`` and send them; whether they were taken."""

    def open_runs() -> OpenRunsReply:
        return steps.run(OPEN_RUNS, OpenRunsRequest())

    runs = gather_report_runs(deps, open_runs)
    reply = steps.run(
        MACHINE_REPORT, MachineReportRequest(claim_id=claim_id, runs=runs)
    )
    return reply.outcome
