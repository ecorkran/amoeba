"""What the PM last asked a session for, read from its transcript.

The stand-in is shown these, so it settles only what blocks work the PM asked for,
and what the agent said just before his last message, so it knows what a "yes" answers.

It reads a Claude Code session transcript (JSONL, one entry per line, each content
block its own entry) and imports only the standard library, because the stand-in hook
runs at every turn's end and the start gate before shell commands, and both must start
fast.

``transcript_newest_first`` is the one reader of the file; it splits on ``\\n`` only,
never ``splitlines()``, which also breaks on U+2028 inside a JSON string.
``recent_pm_requests``, ``agent_words_before_last_request`` and ``last_agent_words``
take its lines; ``last_pm_entry_id`` (slice 268) takes the path.

Shapes read, as Claude Code wrote them on 2026-11-21. The format has no published
contract, so an entry in any other shape is passed over:

- A PM prompt that starts a turn:
  ``{"type": "user", "uuid": ..., "origin": {"kind": "human"}, ...}``.
- A PM message sent while the agent works:
  ``{"type": "attachment", "uuid": ..., "attachment": {"type": "queued_command",
  "origin": {"kind": "human"}, ...}}``.
- Text the agent wrote:
  ``{"type": "assistant", "message": {"content": [{"type": "text", ...}]}}``.

Not the PM's: tool results, hook feedback, task notifications and peer messages (their
``origin.kind`` is not ``human``, or they have no ``origin``), and text blocks the
harness wrote (an opened file, a reminder).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any, Final, cast

ENTRY_USER: Final = "user"
ENTRY_ATTACHMENT: Final = "attachment"
ENTRY_ASSISTANT: Final = "assistant"
ORIGIN_HUMAN: Final = "human"
ATTACHMENT_QUEUED_MESSAGE: Final = "queued_command"
BLOCK_TEXT: Final = "text"
BLOCK_IMAGE: Final = "image"
LINE_END: Final = b"\n"
#: Shown to the stand-in for a message that is an image and no text, so it knows the
#: user sent something after their last typed request.
IMAGE_ONLY_WORDS: Final = "[an image, no text]"
#: A text block that opens with a tag the harness wrote (an opened file, a reminder,
#: tool instructions) and not a command the PM ran: not his words.
HARNESS_BLOCK: Final = re.compile(r"\s*<(?!command-)[a-z][a-z_-]*[\s>]")


def _dict(value: object) -> dict[str, Any]:
    """``value`` as a dict, or an empty one for any other shape."""
    return cast("dict[str, Any]", value) if isinstance(value, dict) else {}


def transcript_newest_first(path: Path) -> list[str]:
    """The transcript's lines, newest first.

    Lines end at ``\\n`` only. A line that is not UTF-8 (a last line cut inside a
    multi-byte character) is dropped; a last line cut anywhere else is not JSON and is
    passed over by the functions that parse the lines.

    Raises:
        OSError: The file could not be read.
    """
    lines: list[str] = []
    for raw in path.read_bytes().split(LINE_END):
        try:
            lines.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            continue  # cut mid-character while being written; earlier lines count
    lines.reverse()
    return lines


def _entries(newest_first: Iterable[str]) -> Iterator[dict[str, Any]]:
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


def last_pm_entry_id(path: Path) -> str | None:
    """The ``uuid`` of the PM's newest message, an image with no text included.

    ``None`` when the transcript holds no message of the PM's, or the newest one has
    no ``uuid``.

    Raises:
        OSError: The file could not be read.
    """
    for entry in _entries(transcript_newest_first(path)):
        if _pm_words(entry) is not None:
            uuid = entry.get("uuid")
            return uuid if isinstance(uuid, str) else None
    return None


def recent_pm_requests(newest_first: Iterable[str], limit: int) -> list[str]:
    """The PM's last ``limit`` messages and slash commands, oldest first."""
    requests: list[str] = []
    for entry in _entries(newest_first):
        words = _pm_words(entry)
        if words is not None:
            requests.append(words)
            if len(requests) == limit:
                break
    requests.reverse()
    return requests


def _agent_words(entry: dict[str, Any]) -> str | None:
    """The text the agent wrote in this entry; ``None`` when it holds none."""
    if entry.get("type") != ENTRY_ASSISTANT:
        return None
    content = _dict(entry.get("message")).get("content")
    words = [text.strip() for text in _text_blocks(content) if text.strip()]
    return "\n".join(words) or None


def _newest_agent_words(entries: Iterable[dict[str, Any]]) -> str | None:
    """The text of the first entry in ``entries`` in which the agent wrote any."""
    return next(filter(None, map(_agent_words, entries)), None)


def last_agent_words(newest_first: Iterable[str]) -> str | None:
    """What the agent said last, past any newer entry with no text (a tool call);
    ``None`` when it has said nothing."""
    return _newest_agent_words(_entries(newest_first))


def agent_words_before_last_request(newest_first: Iterable[str]) -> str | None:
    """What the agent last said before the PM's last message: the thing a short
    "yes" or "go ahead" answers. ``None`` when he has sent nothing, or the agent had
    said nothing before it."""
    entries = _entries(newest_first)
    for entry in entries:
        if _pm_words(entry) is not None:
            return _newest_agent_words(entries)  # the entries older than his message
    return None
