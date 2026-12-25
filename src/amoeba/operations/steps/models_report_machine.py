"""``machine_report``'s models: a machine's own report of its runs (383 D6, D7)."""

from __future__ import annotations

from enum import StrEnum
from typing import Final

from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.steps.model_base import Step, StepModel


class MachineReportOutcome(StrEnum):
    """Whether the report was taken."""

    STORED = "stored"
    #: The claim is no longer the machine's: a newer claim or ``status`` came first.
    SUPERSEDED = "superseded"


class MachineReportRequest(StepModel):
    """The claim the runs were read under, and the document ``status`` sends. The times
    in it are the calls log's, on the machine's own clock."""

    claim_id: str
    runs: RunsDocument


class MachineReportReply(StepModel):
    """``stored`` for a document that holds only a problem too."""

    outcome: MachineReportOutcome


#: Keeps no result: a repeat is ``superseded``, which is harmless.
MACHINE_REPORT: Final = Step(
    "machine_report",
    MachineReportRequest,
    MachineReportReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
