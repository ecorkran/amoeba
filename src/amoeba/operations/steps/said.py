"""``said_record``: the hub side of recording one entry of the user's (271, D3).

The record's time and expiry are the clock of whoever runs the step, and its machine
is the one the call acts as.
"""

from __future__ import annotations

from datetime import timedelta

from amoeba.operations.here_document import HereCaller
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_said import SaidRecordReply, SaidRecordRequest
from amoeba.store.said import NewSaid, delete_expired_said, record_said


def said_record(context: StepContext, request: SaidRecordRequest) -> SaidRecordReply:
    """The step ``said_record``: sweep what has expired, then keep the entry. A
    repeat of an entry already kept answers with its number and writes nothing."""
    config = context.require_config()
    transaction, now = context.transaction, context.now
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
    return SaidRecordReply(number=number)
