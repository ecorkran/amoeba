"""The one table that names every step (262 D3).

A step is written in two places only: its handle (name, request, reply, whether it
writes and needs config) in a ``models_*`` module, listed here, and its function in
``dispatch``. No request model holds a field of a date or time type: the hub stamps
every time with its own clock (D2), and a test walks this table to say so. The runs
document alone carries times, the calls log's, which are shown and never compared; the
rules document's are text.
"""

from __future__ import annotations

from typing import Any, Final

from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.operations.steps.models_cases import (
    CASE_DECLINE,
    CASE_OPEN,
    CASE_SETTLE,
)
from amoeba.operations.steps.models_mandates import (
    MANDATE_GIVE,
    MANDATE_LOOK,
    MANDATE_NEXT,
    MANDATE_TERMS,
)
from amoeba.operations.steps.models_pause import (
    PAUSE_BEGIN,
    PAUSE_SOURCES,
    QUESTION_CLAIM_HELD,
    QUESTION_HOLD,
    QUESTION_INSERT,
    QUESTION_REPLACE_CLAIM,
    QUESTION_SETTLE,
    QUESTION_WAIT,
)
from amoeba.operations.steps.models_report import SESSION_REPORT
from amoeba.operations.steps.models_report_machine import MACHINE_REPORT
from amoeba.operations.steps.models_resume import (
    RESUME_CLAIM,
    RESUME_READ,
    RESUME_RECORD,
    ClaimStatus,
    ResumeClaimPayload,
    ResumeClaimReply,
    ResumeClaimRequest,
    ResumeReadReply,
    ResumeReadRequest,
    ResumeRecordReply,
    ResumeRecordRequest,
)
from amoeba.operations.steps.models_rules import MACHINE_RULES, RULES_TO_READ
from amoeba.operations.steps.models_runs import OPEN_RUNS
from amoeba.operations.steps.models_said import SAID_RECORD
from amoeba.operations.steps.models_session import SESSION_END, SESSION_TICK
from amoeba.operations.steps.models_view import VIEW_CODE, VIEW_SIGN_OUT_ALL
from amoeba.operations.steps.models_wake import WAKE_FINISH, WAKE_READ, WAKE_SET_PID
from amoeba.operations.steps.models_work import CLAIM_WORK

__all__ = [
    "CASE_DECLINE",
    "CASE_OPEN",
    "CASE_SETTLE",
    "CLAIM_WORK",
    "MACHINE_REPORT",
    "MACHINE_RULES",
    "MANDATE_GIVE",
    "MANDATE_LOOK",
    "MANDATE_NEXT",
    "MANDATE_TERMS",
    "OPEN_RUNS",
    "WAKE_FINISH",
    "WAKE_READ",
    "WAKE_SET_PID",
    "PAUSE_BEGIN",
    "PAUSE_SOURCES",
    "QUESTION_CLAIM_HELD",
    "QUESTION_HOLD",
    "QUESTION_INSERT",
    "QUESTION_REPLACE_CLAIM",
    "QUESTION_SETTLE",
    "QUESTION_WAIT",
    "RESUME_CLAIM",
    "RESUME_READ",
    "RESUME_RECORD",
    "RULES_TO_READ",
    "SAID_RECORD",
    "SESSION_END",
    "SESSION_REPORT",
    "SESSION_TICK",
    "STEP_MODELS",
    "VIEW_CODE",
    "VIEW_SIGN_OUT_ALL",
    "ClaimStatus",
    "ResumeClaimPayload",
    "ResumeClaimReply",
    "ResumeClaimRequest",
    "ResumeReadReply",
    "ResumeReadRequest",
    "ResumeRecordReply",
    "ResumeRecordRequest",
    "Step",
    "StepModel",
]

#: The one table from a step's name to the step.
STEP_MODELS: Final[dict[str, Step[Any, Any]]] = {
    step.name: step
    for step in (
        RESUME_CLAIM,
        RESUME_READ,
        RESUME_RECORD,
        QUESTION_INSERT,
        QUESTION_HOLD,
        QUESTION_CLAIM_HELD,
        QUESTION_REPLACE_CLAIM,
        QUESTION_WAIT,
        QUESTION_SETTLE,
        PAUSE_SOURCES,
        PAUSE_BEGIN,
        WAKE_READ,
        WAKE_SET_PID,
        WAKE_FINISH,
        OPEN_RUNS,
        CLAIM_WORK,
        SESSION_TICK,
        SESSION_END,
        SESSION_REPORT,
        MACHINE_REPORT,
        RULES_TO_READ,
        MACHINE_RULES,
        SAID_RECORD,
        CASE_OPEN,
        CASE_SETTLE,
        CASE_DECLINE,
        MANDATE_TERMS,
        MANDATE_GIVE,
        MANDATE_LOOK,
        MANDATE_NEXT,
        VIEW_CODE,
        VIEW_SIGN_OUT_ALL,
    )
}
