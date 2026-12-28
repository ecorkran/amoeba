"""The hand-offs that the day logs and cases tell of, and each one's place in its
transcript (slice 321, D3)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Final

from pydantic import AwareDatetime, BaseModel, ConfigDict, JsonValue

from amoeba.config.home import LOGS_DIR_NAME, claude_home, installed_state_home
from amoeba.operations.pm_requests import (
    agent_words,
    fresh_user_entries,
    session_entries,
    transcript_newest_first,
    written_at,
)
from amoeba.operations.said_models import is_entry_id
from replay.records import HandOffRecord, LeftOut, Reply, Source
from replay.settings import MATCH_SECONDS, REPLIES_KEPT

#: Where the hook wrote its decisions until the release with cases.
OLD_LOG_DIR_NAME: Final = "stand-in"
#: Before every entry: all of the user's are asked for.
_EVER: Final = datetime(2000, 1, 1, tzinfo=UTC)
_ID_CHARS: Final = 16


# --- the day logs -----------------------------------------------------------------


class _LogLine(BaseModel):
    """What the match needs of a line. Its other keys are kept in the record."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    at: AwareDatetime
    cwd: str
    session: str
    message: str


@dataclass(frozen=True)
class DayLog:
    """One day's file of hand-offs."""

    path: Path
    #: The UTC day it is for.
    day: date
    records: tuple[HandOffRecord, ...]
    #: How many of its lines cannot be read.
    unreadable: int


def old_logs_directory() -> Path:
    return installed_state_home() / LOGS_DIR_NAME / OLD_LOG_DIR_NAME


def read_day_logs() -> list[DayLog]:
    """Every day file, oldest first. A file whose name is no day is not one of them.

    Raises:
        OSError: A file cannot be read.
    """
    found: list[DayLog] = []
    for path in sorted(old_logs_directory().glob("*.jsonl")):
        try:
            day = date.fromisoformat(path.stem)
        except ValueError:
            continue  # not a day's file, so not the hook's
        found.append(_day_log(path, day))
    return found


def _day_log(path: Path, day: date) -> DayLog:
    records: list[HandOffRecord] = []
    unreadable = 0
    for line in path.read_bytes().split(b"\n"):
        if not line.strip():
            continue
        try:
            records.append(_log_record(json.loads(line)))
        except ValueError:  # no JSON, not UTF-8, or a key that is missing
            unreadable += 1
    return DayLog(path, day, tuple(records), unreadable)


def _log_record(fields: dict[str, JsonValue]) -> HandOffRecord:
    line = _LogLine.model_validate(fields)
    return HandOffRecord(
        source=Source.LOG,
        session=line.session,
        at=line.at,
        cwd=line.cwd,
        message=line.message,
        fields=fields,
    )


def entry_id_of(record: HandOffRecord) -> str:
    """The id of a hand-off's entry: a hash of what was recorded of it, so it is the
    same each time and with no transcript."""
    named = [record.session, record.at.astimezone(UTC).isoformat(), record.message]
    return hashlib.sha256(json.dumps(named).encode("ascii")).hexdigest()[:_ID_CHARS]


# --- the transcripts --------------------------------------------------------------


@dataclass(frozen=True)
class AgentMessage:
    """One entry in which the agent wrote text."""

    #: Its place in the transcript's lines, newest first.
    index: int
    written_at: datetime
    words: str


@dataclass(frozen=True)
class Transcript:
    """A session's transcript, read once for all its hand-offs."""

    newest_first: Sequence[str]
    #: Newest first.
    messages: tuple[AgentMessage, ...]


@dataclass(frozen=True)
class FoundHandOff:
    """A hand-off's place in its transcript."""

    #: The closing message, whole.
    message: str
    #: The lines older than it, newest first.
    before: Sequence[str]
    replies: tuple[Reply, ...]


def read_transcripts(session: str) -> list[Transcript]:
    """The session's transcripts. A session that moved to another directory has one in
    each project folder.

    Raises:
        OSError: A file is there and cannot be read.
    """
    if not is_entry_id(session):
        return []  # no session of Claude Code's, so never part of a path
    paths = sorted(claude_home().glob(f"projects/*/{session}.jsonl"))
    return [transcript_of(transcript_newest_first(path)) for path in paths]


def transcript_of(newest_first: Sequence[str]) -> Transcript:
    messages: list[AgentMessage] = []
    for index, line in enumerate(newest_first):
        for entry in session_entries([line]):
            words, written = agent_words(entry), written_at(entry)
            if words is not None and written is not None:
                messages.append(AgentMessage(index, written, words))
    return Transcript(newest_first, tuple(messages))


def find_hand_off(
    record: HandOffRecord, transcripts: Iterable[Transcript]
) -> FoundHandOff | LeftOut:
    """The hand-off's closing message, what came before it and what he then said: the
    message that starts with the recorded text, nearest before the recorded time."""
    looked = False
    nearest: tuple[Transcript, AgentMessage] | None = None
    for transcript in transcripts:
        looked = True
        message = _closing_message(record, transcript)
        if message is not None and (
            nearest is None or message.written_at > nearest[1].written_at
        ):
            nearest = (transcript, message)
    if nearest is None:
        return LeftOut.NO_CLOSING_MESSAGE if looked else LeftOut.NO_TRANSCRIPT
    transcript, message = nearest
    lines = transcript.newest_first
    after = fresh_user_entries(lines[: message.index + 1], _EVER)
    return FoundHandOff(
        message=message.words,
        before=lines[message.index + 1 :],
        replies=tuple(
            Reply(
                words=entry.words, question=entry.question, written_at=entry.written_at
            )
            for entry in after[:REPLIES_KEPT]
        ),
    )


def _closing_message(
    record: HandOffRecord, transcript: Transcript
) -> AgentMessage | None:
    # The record may be cut inside a run of spaces, and the readers strip both ends.
    start = record.message.strip()
    oldest = record.at - timedelta(seconds=MATCH_SECONDS)
    fitting = (
        message
        for message in transcript.messages
        if oldest <= message.written_at <= record.at and message.words.startswith(start)
    )
    return max(fitting, key=lambda message: message.written_at, default=None)
