"""The session's record of the user's words as the ``stand-in`` hook shows it, and the
quote the hook adds (slice 271, D7). The records come with the case's terms (320, D2).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from amoeba.operations.pm_requests import PmMessage, pm_message_uuids
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import Judgement
from amoeba.operations.stand_in_said import dialog_section, numbers_beside, said_quote


@dataclass(frozen=True)
class SessionSaid:
    """The record of one session, as the prompt shows it."""

    #: Beside each shown message, oldest first: its record's number, or ``None``.
    numbers: tuple[int | None, ...]
    #: The dialog answers' section.
    dialogs: str
    #: Every record whose number the prompt shows.
    shown: Mapping[int, SaidRecordView]


@dataclass(frozen=True)
class SaidQuote:
    """The record a verdict names, when it was shown: its number and the quote."""

    number: int | None
    #: Added to the decision; empty when the verdict names no shown record.
    text: str


def session_said(
    records: Sequence[SaidRecordView],
    messages: Sequence[PmMessage],
    newest_first: Sequence[str],
) -> SessionSaid:
    """What the prompt shows of ``records``, newest first: the numbers beside the shown
    ``messages``, and the dialog answers."""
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
