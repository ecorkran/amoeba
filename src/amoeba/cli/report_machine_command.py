"""``amoeba report-machine CLAIM_ID``: internal, started by the after-step (slice 383,
D6). It reads this machine's Squadron runs and sends them in one ``machine_report``, and
beside them the rules files of its checkouts in one ``machine_rules`` (slice 385, D3).
CLI only: no operation, no tool."""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK
from amoeba.cli.help_format import add_command
from amoeba.config.home import StateLayout
from amoeba.operations.deps import Deps
from amoeba.operations.errors import stderr_text
from amoeba.operations.rules_gather import gather_rules
from amoeba.operations.run_gather import gather_report_runs
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models import (
    MACHINE_REPORT,
    MACHINE_RULES,
    OPEN_RUNS,
    RULES_TO_READ,
)
from amoeba.operations.steps.models_report_machine import (
    MachineReportOutcome,
    MachineReportRequest,
)
from amoeba.operations.steps.models_rules import (
    MachineRulesOutcome,
    MachineRulesRequest,
    RulesToReadRequest,
)
from amoeba.operations.steps.models_runs import OpenRunsReply, OpenRunsRequest
from amoeba.operations.store_steps import Steps
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.wiring import OPERATIONAL_ERRORS, default_deps, load_config
from amoeba.wiring_door import steps_for
from amoeba.wiring_steps import LastReply


def register_report_machine(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        REPORT_MACHINE_COMMAND,
        "internal: report this machine's runs and rules (started by Amoeba)",
        listed=False,
    )
    parser.set_defaults(cli_only=REPORT_MACHINE_COMMAND)
    parser.add_argument("claim_id", help="the report claim's id, from claim_work")
    return parser


def run_report_machine(layout: StateLayout, claim_id: str) -> int:
    """Report the runs, and the rules beside them in a second thread (385 D3).

    Neither part stops the other. A part that cannot be reported is one line on stderr,
    and the exit code says so; a part whose claim came too late has nothing to say.
    Any other exception leaves the command, once both parts have ended.
    """
    deps = default_deps(layout)
    with ThreadPoolExecutor(max_workers=1) as pool:
        rules = pool.submit(
            _reported,
            "rules",
            layout,
            lambda steps: report_rules(steps, deps, claim_id),
        )
        try:
            runs_reported = _reported(
                "runs", layout, lambda steps: report_machine(steps, deps, claim_id)
            )
        finally:
            # Also when the runs raised: an exception of both parts is then chained.
            rules_reported = rules.result()
    return EXIT_OK if runs_reported and rules_reported else EXIT_ERROR


def _reported(
    part: str, layout: StateLayout, report: Callable[[Steps], object]
) -> bool:
    """Run one part on steps of its own; whether it ended as it should."""
    try:
        # It runs no after-step, as ``resume-run`` runs none.
        with steps_for(layout, LastReply(), load_config) as steps:
            report(steps)
    except (StepDocumentError, *OPERATIONAL_ERRORS) as error:
        # This part's expected failures: the other one goes on, and the next report
        # does this one again. One write, so the two parts' lines never mix.
        reason = " ".join(stderr_text(error).split())
        sys.stderr.write(f"error: the {part} were not reported: {reason}\n")
        return False
    return True


def report_machine(steps: Steps, deps: Deps, claim_id: str) -> MachineReportOutcome:
    """Read the runs under ``claim_id`` and send them; whether they were taken."""

    def open_runs() -> OpenRunsReply:
        return steps.run(OPEN_RUNS, OpenRunsRequest())

    runs = gather_report_runs(deps, open_runs)
    reply = steps.run(
        MACHINE_REPORT, MachineReportRequest(claim_id=claim_id, runs=runs)
    )
    return reply.outcome


def report_rules(steps: Steps, deps: Deps, claim_id: str) -> MachineRulesOutcome:
    """Ask which checkouts to read, read their rules files and send what they are;
    whether that was taken."""
    asked = steps.run(RULES_TO_READ, RulesToReadRequest())
    document = gather_rules(
        asked.checkouts, asked.passages_max_chars, deps.cf_run, time.monotonic
    )
    reply = steps.run(
        MACHINE_RULES,
        MachineRulesRequest(claim_id=claim_id, checkouts=document.checkouts),
    )
    return reply.outcome
