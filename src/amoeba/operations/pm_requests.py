"""What the PM last asked a session for, read from its transcript.

The stand-in is shown these, so it settles only what blocks work the PM asked for,
and what the agent said just before his last message, so it knows what a "yes" answers.

It reads a Claude Code session transcript (JSONL, one entry per line, each content
block its own entry) and imports only the standard library and ``pm_dialogs``, which
does the same, because the stand-in hook runs at every turn's end and must start fast.

``newest_lines`` is the one reader of the file; it splits on ``\\n`` only, never
``splitlines()``, which also breaks on U+2028 inside a JSON string.
``transcript_newest_first`` is its whole list. ``recent_pm_requests``,
``agent_words_before_last_request``, ``last_agent_words`` and ``fresh_user_entries``
take its lines.

``fresh_user_entries`` is what ``record-said`` records (slice 271): messages, and
answered question dialogs (``pm_dialogs``).

Shapes read, as Claude Code wrote them on 2026-11-21. The format has no published
contract, so an entry in any other shape is passed over:

- A PM prompt that starts a turn:
  ``{"type": "user", "uuid": ..., "origin": {"kind": "human"}, ...}``.
- A PM message sent while the agent works:
  ``{"type": "attachment", "uuid": ..., "attachment": {"type": "queued_command",
  "origin": {"kind": "human"}, ...}}``.
- Text the agent wrote:
  ``{"type": "assistant", "message": {"content": [{"type": "text", ...}]}}``.

Seen on 2026-12-14: each entry carries ``timestamp`` as ``2026-12-14T13:55:00.123Z``,
and an answered dialog is a ``user`` entry with no ``origin`` (``pm_dialogs``).

Not the PM's: tool results, hook feedback, task notifications and peer messages (their
``origin.kind`` is not ``human``, or they have no ``origin``), and text blocks the
harness wrote (an opened file, a reminder).
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from itertools import islice
from pathlib import Path
from typing import Any, Final, cast

from amoeba.operations.pm_dialogs import ENTRY_USER, dialog_answer_of
from amoeba.operations.pm_dialogs import as_dict as _dict

ENTRY_ATTACHMENT: Final = "attachment"
ENTRY_ASSISTANT: Final = "assistant"
ORIGIN_HUMAN: Final = "human"
ATTACHMENT_QUEUED_MESSAGE: Final = "queued_command"
BLOCK_TEXT: Final = "text"
BLOCK_IMAGE: Final = "image"
LINE_END: Final = b"\n"
#: How much of the file ``newest_lines`` reads at a time, from its end.
BLOCK_BYTES: Final = 64 * 1024
#: Before every entry: a search from here on finds all of the user's.
EVER: Final = datetime(2000, 1, 1, tzinfo=UTC)
#: Entries are not strictly in time order, so the search for fresh ones goes on until
#: one is this much older than the oldest wanted.
SCAN_MARGIN_SECONDS: Final = 60
#: Shown to the stand-in for a message that is an image and no text, so it knows the
#: user sent something after their last typed request.
IMAGE_ONLY_WORDS: Final = "[an image, no text]"
#: A text block that opens with a tag the harness wrote (an opened file, a reminder,
#: tool instructions) and not a command the PM ran: not his words.
HARNESS_BLOCK: Final = re.compile(r"\s*<(?!command-)[a-z][a-z_-]*[\s>]")


def _decoded(raw_lines: Iterable[bytes]) -> Iterator[str]:
    for raw in raw_lines:
        try:
            yield raw.decode("utf-8")
        except UnicodeDecodeError:
            continue  # cut mid-character while being written; earlier lines count


def newest_lines(path: Path, block_bytes: int = BLOCK_BYTES) -> Iterator[str]:
    """The transcript's lines, newest first, read in blocks from the file's end, so a
    caller that stops early has not read the rest.

    Lines end at ``\\n`` only. A line that is not UTF-8 (a last line cut inside a
    multi-byte character) is dropped; a last line cut anywhere else is not JSON and is
    passed over by the functions that parse the lines.

    Raises:
        OSError: The file could not be read.
    """
    with path.open("rb") as file:
        position = file.seek(0, os.SEEK_END)
        # The pieces of the line whose start is not read yet, its last piece first.
        pieces: list[bytes] = []
        while position > 0:
            size = min(block_bytes, position)
            position -= size
            file.seek(position)
            first, *rest = file.read(size).split(LINE_END)
            if not rest:
                pieces.append(first)
                continue
            rest[-1] += b"".join(reversed(pieces))
            yield from _decoded(reversed(rest))
            pieces = [first]
        yield from _decoded([b"".join(reversed(pieces))])


def transcript_newest_first(path: Path) -> list[str]:
    """Every line of ``newest_lines``.

    Raises:
        OSError: The file could not be read.
    """
    return list(newest_lines(path))


def session_entries(newest_first: Iterable[str]) -> Iterator[dict[str, Any]]:
    """The transcript's entries, without those of subagents' conversations."""
    for line in newest_first:
        try:
            entry = _dict(json.loads(line))
        except json.JSONDecodeError:
            continue  # a partly written last line; the entries before it still count
        if entry and not entry.get("isSidechain"):  # not a subagent's conversation
            yield entry


def _from_human(holder: dict[str, Any]) -> bool:
    return _dict(holder.get("origin")).get("kind") == ORIGIN_HUMAN


def _text_blocks(content: object) -> list[str]:
    """The texts in a message's content: the string itself, or its text blocks."""
    if isinstance(content, str):
        return [content]
    if not isinstance(content, list):
        return []
    texts = (_dict(block) for block in cast("list[object]", content))
    return [
        block["text"]
        for block in texts
        if block.get("type") == BLOCK_TEXT and isinstance(block.get("text"), str)
    ]


def _human_content(entry: dict[str, Any]) -> object:
    """The content of an entry the PM sent; ``None`` for any other entry."""
    kind = entry.get("type")
    if kind == ENTRY_ATTACHMENT:
        attachment = _dict(entry.get("attachment"))
        if attachment.get("type") != ATTACHMENT_QUEUED_MESSAGE:
            return None
        return attachment.get("prompt") if _from_human(attachment) else None
    if kind == ENTRY_USER and _from_human(entry):
        return _dict(entry.get("message")).get("content")
    return None


def _typed_texts(content: object) -> list[str]:
    """The texts in ``content`` that the PM wrote, not the harness."""
    return [
        text.strip()
        for text in _text_blocks(content)
        if text.strip() and not HARNESS_BLOCK.match(text)
    ]


def _holds_image(content: object) -> bool:
    if not isinstance(content, list):
        return False
    blocks = cast("list[object]", content)
    return any(_dict(block).get("type") == BLOCK_IMAGE for block in blocks)


def _pm_words(entry: dict[str, Any]) -> str | None:
    """What the PM typed or ran in this entry, ``IMAGE_ONLY_WORDS`` for an image with
    no text; ``None`` when the entry is not his."""
    content = _human_content(entry)
    typed = "\n".join(_typed_texts(content))
    if typed:
        return typed
    return IMAGE_ONLY_WORDS if _holds_image(content) else None


@dataclass(frozen=True)
class PmMessage:
    """One message or slash command of the user's."""

    #: The entry's ``uuid``; ``None`` for an entry that has none.
    entry_uuid: str | None
    words: str
    #: ``None`` for an entry with no readable time.
    written_at: datetime | None


def _pm_messages(newest_first: Iterable[str]) -> Iterator[PmMessage]:
    for entry in session_entries(newest_first):
        words = _pm_words(entry)
        if words is not None:
            uuid = entry.get("uuid")
            yield PmMessage(
                uuid if isinstance(uuid, str) else None, words, written_at(entry)
            )


def recent_pm_messages(newest_first: Iterable[str], limit: int) -> list[PmMessage]:
    """The user's last ``limit`` messages and slash commands, oldest first."""
    messages = list(islice(_pm_messages(newest_first), limit))
    messages.reverse()
    return messages


def pm_message_uuids(newest_first: Iterable[str]) -> frozenset[str]:
    """The ``uuid`` of every message of the user's in the transcript."""
    return frozenset(
        message.entry_uuid
        for message in _pm_messages(newest_first)
        if message.entry_uuid is not None
    )


def recent_pm_requests(newest_first: Iterable[str], limit: int) -> list[str]:
    """The PM's last ``limit`` messages and slash commands, oldest first."""
    return [message.words for message in recent_pm_messages(newest_first, limit)]


def agent_words(entry: dict[str, Any]) -> str | None:
    """The text the agent wrote in this entry; ``None`` when it holds none."""
    if entry.get("type") != ENTRY_ASSISTANT:
        return None
    content = _dict(entry.get("message")).get("content")
    words = [text.strip() for text in _text_blocks(content) if text.strip()]
    return "\n".join(words) or None


def _newest_agent_words(entries: Iterable[dict[str, Any]]) -> str | None:
    """The text of the first entry in ``entries`` in which the agent wrote any."""
    return next(filter(None, map(agent_words, entries)), None)


def last_agent_words(newest_first: Iterable[str]) -> str | None:
    """What the agent said last, past any newer entry with no text (a tool call);
    ``None`` when it has said nothing."""
    return _newest_agent_words(session_entries(newest_first))


def agent_words_before_last_request(newest_first: Iterable[str]) -> str | None:
    """What the agent last said before the PM's last message: the thing a short
    "yes" or "go ahead" answers. ``None`` when he has sent nothing, or the agent had
    said nothing before it."""
    entries = session_entries(newest_first)
    for entry in entries:
        if _pm_words(entry) is not None:
            return _newest_agent_words(entries)  # the entries older than his message
    return None


@dataclass(frozen=True)
class UserEntry:
    """One entry of the user's: what they typed or chose, and what it answers."""

    entry_uuid: str
    words: str
    #: The agent's text before a message, or the dialog's questions; ``None`` when
    #: the agent had said nothing.
    question: str | None
    written_at: datetime


def written_at(entry: dict[str, Any]) -> datetime | None:
    """When the entry was written; ``None`` when it says no readable time."""
    value = entry.get("timestamp")
    if not isinstance(value, str):
        return None
    try:
        when = datetime.fromisoformat(value)
    except ValueError:
        return None  # not a time: the format has no contract
    return when if when.tzinfo is not None else None


def fresh_user_entries(
    newest_first: Iterable[str],
    not_before: datetime,
    *,
    on_unreadable: Callable[[], None] | None = None,
) -> list[UserEntry]:
    """The user's entries written at or after ``not_before``, oldest first: each
    message ``recent_pm_requests`` would count, and each answered dialog. One with
    no ``uuid`` or no readable ``timestamp`` is passed over, and ``on_unreadable``
    is called for it. Words and questions are whole.
    """
    stop_before = not_before - timedelta(seconds=SCAN_MARGIN_SECONDS)
    found: list[UserEntry] = []
    #: Indexes in ``found`` of the messages still looking for the agent's words.
    asking: list[int] = []
    searching = True
    for entry in session_entries(newest_first):
        said = agent_words(entry)
        if said is not None:
            for index in asking:
                found[index] = replace(found[index], question=said)
            asking.clear()
        written = written_at(entry)
        if written is not None and written < stop_before:
            searching = False
        if not searching:
            if not asking:
                break
            continue
        if written is not None and written < not_before:
            continue
        words = _pm_words(entry)
        answer = None if words is not None else dialog_answer_of(entry)
        if words is None and answer is None:
            continue
        uuid = entry.get("uuid")
        if not isinstance(uuid, str) or written is None:
            if on_unreadable is not None:
                on_unreadable()
        elif words is not None:
            asking.append(len(found))
            found.append(UserEntry(uuid, words, None, written))
        elif answer is not None:
            found.append(UserEntry(uuid, answer.words, answer.question, written))
    found.reverse()
    return found
