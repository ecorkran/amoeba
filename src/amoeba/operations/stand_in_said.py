"""The record of the user's words as the stand-in uses it (slice 271, D7). Pure.

The stand-in is shown a number beside each of the user's messages that has a record,
and the session's dialog answers, each with its number. When its verdict names one of
those numbers, the quote is built here, from the record and never from the model's
text.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC
from typing import Final

from amoeba.operations.names import OperationName
from amoeba.operations.pm_requests import PmMessage, pm_message_uuids
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS, SaidRecordView
from amoeba.operations.stand_in import Judgement
from amoeba.store.vocabulary import SaidSource

#: The most the prompt's list of dialog answers holds.
DIALOGS_MAX_CHARS: Final = 20_000


@dataclass(frozen=True)
class DialogSection:
    """The prompt's list of the session's dialog answers, and the numbers in it."""

    text: str
    numbers: frozenset[int]


def numbers_beside(
    messages: Sequence[PmMessage], records: Sequence[SaidRecordView]
) -> tuple[int | None, ...]:
    """For each message, the number of its record, or ``None``."""
    by_uuid = {record.entry_uuid: record.id for record in records}
    return tuple(
        None if message.entry_uuid is None else by_uuid.get(message.entry_uuid)
        for message in messages
    )


def dialog_section(
    records: Sequence[SaidRecordView], message_uuids: frozenset[str]
) -> DialogSection:
    """The records of ``records`` (newest first) that are no message of the
    transcript's, up to the bound: a record left out is not in ``numbers``."""
    blocks: list[str] = []
    numbers: set[int] = set()
    length = 0
    for record in records:
        if record.entry_uuid in message_uuids:
            continue
        block = _dialog_block(record)
        length += len(block) + 1
        if length > DIALOGS_MAX_CHARS:
            break
        blocks.append(block)
        numbers.add(record.id)
    return DialogSection("\n".join(blocks), frozenset(numbers))


def _dialog_block(record: SaidRecordView) -> str:
    lines = [f"- said {record.id}"]
    if record.question is not None:
        lines.append(f"  the agent had asked (the agent's text): {record.question}")
    lines.append(f"  the user's answer: {record.text}")
    return "\n".join(lines)


def said_quote(record: SaidRecordView) -> str:
    """The sentences that let an agent check the words a decision rests on."""
    how = (
        f"quoted as recorded, cut at {SAID_TEXT_MAX_CHARS:,} characters"
        if record.text_cut
        else "quoted in full"
    )
    when = f"{record.written_at.astimezone(UTC):%Y-%m-%d %H:%M} UTC"
    check = f"amoeba {OperationName.SAID.cli_name} {record.id}"
    where = (
        "on Amoeba's page"
        if record.source is SaidSource.PAGE
        else f"in `{record.directory}` on `{record.machine}`"
    )
    return (
        f" This rests on the user's words, record {record.id}, given {when} {where}, "
        f"{how}: "
        f'"{record.text}" It is the hub\'s record of their words; check it with '
        f"`{check}`."
    )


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
