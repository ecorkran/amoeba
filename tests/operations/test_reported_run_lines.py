"""The run lines of a machine's stored report (slice 382, D3)."""

from __future__ import annotations

from store.message_support import NOW

from amoeba.operations.runs_document import (
    PAUSED_STATUS,
    LookupKind,
    OpenRun,
    RunCheckpoint,
    RunLookup,
    RunsDocument,
)
from amoeba.operations.status_machine_models import MachineRunLine
from amoeba.operations.status_machines import reported_run_lines
from amoeba.store.machine_runs import MachineRuns


def _report(document: str) -> MachineRuns:
    return MachineRuns(1, "alpha", NOW, document)


def test_each_open_run_is_a_line() -> None:
    checkpoint = RunCheckpoint(kind="gate", paused_at="p", question="Ship?")
    run = OpenRun(
        run_id="run-1",
        pipeline="slice",
        status=PAUSED_STATUS,
        working_directory="/work/alpha",
        checkpoint=checkpoint,
        lookup=RunLookup(kind=LookupKind.NOT_A_PROJECT),
    )

    lines, problem = reported_run_lines(
        _report(RunsDocument(open_runs=(run,)).model_dump_json())
    )

    assert problem is None
    assert lines == (
        MachineRunLine(
            run_id="run-1",
            pipeline="slice",
            status=PAUSED_STATUS,
            directory="/work/alpha",
            checkpoint=checkpoint,
        ),
    )


def test_a_report_that_does_not_parse_is_no_line_and_a_problem() -> None:
    lines, problem = reported_run_lines(_report('{"open_runs": "none"}'))

    assert lines == ()
    assert problem is not None
    assert "open_runs" in problem
