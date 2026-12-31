"""``said_record``: the hub side of recording one entry of the user's (271, D3).

The user's words also answer what waits for them in that session, so the step closes
those cases in the same transaction (320, D5).

The record's time and expiry are the clock of whoever runs the step, and its machine
is the one the call acts as.
"""

from __future__ import annotations

from datetime import timedelta

from amoeba.operations.here_document import HereCaller
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_said import SaidRecordReply, SaidRecordRequest
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_ends import close_cases
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.said import NewSaid, delete_expired_said, get_said, record_said


def said_record(context: StepContext, request: SaidRecordRequest) -> SaidRecordReply:
    """The step ``said_record``: sweep what is due, keep the entry, then close the
    conversation's cases with it. A repeat of an entry already kept answers with its
    number and closes no case opened since."""
    config = context.require_config()
    transaction, now = context.transaction, context.now
    # First, so a case that waited too long is closed as aged, not by these words.
    sweep_cases(transaction, now, sweep_times(config))
    delete_expired_said(transaction, now)
    here = request.here
    number = record_said(
        transaction,
        NewSaid(
            session_id=request.session_id,
            entry_uuid=request.entry.entry_uuid,
            project_id=here.project_id if isinstance(here, HereCaller) else None,
            directory=request.directory,
            text=request.entry.text,
            text_cut=request.entry.text_cut,
            question=request.entry.question,
            question_cut=request.entry.question_cut,
        ),
        now=now,
        expires_at=now + timedelta(days=config.said_keep_days),
    )
    record = get_said(transaction, number, now)
    if record is None:
        raise AssertionError("the entry just recorded is not there")
    close_cases(transaction, record, request.session_id, now, door=None)
    return SaidRecordReply(number=number)
