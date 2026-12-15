"""What the ``stand-in`` hook reads of the session's record of the user's words, and
the quote it adds (slice 271, D7).

Read through ``wiring.invoke`` as ``amoeba said --session`` is, so a joined machine
reads the hub's and any other machine its own store, with one try and no retry
(``TICK_TIMES``). Records that cannot be read cost the numbers and a line in the
prompt, never the judgement.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from amoeba.config.home import AmoebaHomeError
from amoeba.operations.names import OperationName
from amoeba.operations.pm_requests import pm_message_uuids, recent_pm_messages
from amoeba.operations.said_models import SaidOutcome, SaidRecordView, SaidResult
from amoeba.operations.stand_in import PM_REQUESTS_SHOWN, Judgement
from amoeba.operations.stand_in_said import dialog_section, numbers_beside, said_quote
from amoeba.operations.status_models import StatusResult
from amoeba.store.vocabulary import Door
from amoeba.wire.times import TICK_TIMES
from amoeba.wiring import OPERATIONAL_ERRORS, invoke

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SessionSaid:
    """The record of one session, as the prompt shows it."""

    #: Beside each shown message, oldest first: its record's number, or ``None``.
    numbers: tuple[int | None, ...]
    #: The dialog answers' section, or the line saying why none could be read.
    dialogs: str
    #: Every record whose number the prompt shows.
    shown: Mapping[int, SaidRecordView]


@dataclass(frozen=True)
class SaidQuote:
    """The record a verdict names, when it was shown: its number and the quote."""

    number: int | None
    #: Added to the decision; empty when the verdict names no shown record.
    text: str


def gather_said(
    session_id: object, newest_first: Sequence[str], cwd: Path
) -> SessionSaid:
    """The numbers and dialog answers of the hook's session.

    Raises:
        AmoebaHomeError: There is no home, so no store to read.
    """
    messages = recent_pm_messages(newest_first, PM_REQUESTS_SHOWN)
    records = _session_records(session_id, cwd)
    if isinstance(records, str):
        return SessionSaid((None,) * len(messages), records, {})
    numbers = numbers_beside(messages, records)
    dialogs = dialog_section(records, pm_message_uuids(newest_first))
    shown = {number for number in numbers if number is not None} | dialogs.numbers
    return SessionSaid(
        numbers,
        dialogs.text,
        {record.id: record for record in records if record.id in shown},
    )


def choose_quote(judgement: Judgement, said: SessionSaid) -> SaidQuote:
    """The quote for ``judgement``: none unless it names a number that was shown."""
    record = None if judgement.said is None else said.shown.get(judgement.said)
    if record is None:
        return SaidQuote(None, "")
    return SaidQuote(record.id, said_quote(record))


def _session_records(session_id: object, cwd: Path) -> tuple[SaidRecordView, ...] | str:
    """The session's newest records, newest first, or a line saying why none could
    be read."""
    if not isinstance(session_id, str) or not session_id:
        return _unread("the hook gave no session id")
    try:
        result = invoke(
            OperationName.SAID,
            {"session": session_id},
            cwd,
            Door.CLI,
            after_step=False,
            door_times=TICK_TIMES,
        )
    except AmoebaHomeError:
        raise  # no home, no log and no store: fail before the model is asked
    except OPERATIONAL_ERRORS as error:
        logger.exception("stand-in could not read the user's recorded words")
        return _unread(str(error))
    if isinstance(result, SaidResult) and result.outcome is SaidOutcome.LISTED:
        return result.records
    # A rejection, or a result of another kind: both are the line, never a raise.
    if isinstance(result, SaidResult | StatusResult) and result.problems:
        problems = "; ".join(result.problems)
    else:
        problems = f"said gave a {type(result).__name__}"
    logger.error("stand-in could not read the user's recorded words: %s", problems)
    return _unread(problems)


def _unread(reason: str) -> str:
    return f"(the record of the user's words could not be read: {reason})"
