"""What the PM last asked a session for, read from its transcript.

The stand-in is shown these, so it settles only what blocks work the PM asked for,
and what the agent said just before his last message, so it knows what a "yes" answers.

It reads the lines of a Claude Code session transcript (JSONL, one entry per line, each
content block its own entry) and imports only the standard library, because the stand-in
hook runs at every turn's end and must start fast.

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
from typing import Any, Final, cast

ENTRY_USER: Final = "user"
ENTRY_ATTACHMENT: Final = "attachment"
ENTRY_ASSISTANT: Final = "assistant"
ORIGIN_HUMAN: Final = "human"
ATTACHMENT_QUEUED_MESSAGE: Final = "queued_command"
BLOCK_TEXT: Final = "text"
#: A text block that opens with a tag the harness wrote (an opened file, a reminder,
#: tool instructions) and not a command the PM ran: not his words.
HARNESS_BLOCK: Final = re.compile(r"\s*<(?!command-)[a-z][a-z_-]*[\s>]")


def _dict(value: object) -> dict[str, Any]:
    """``value`` as a dict, or an empty one for any other shape."""
    return cast("dict[str, Any]", value) if isinstance(value, dict) else {}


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


def _pm_words(entry: dict[str, Any]) -> str | None:
    """What the PM typed or ran in this entry; ``None`` when the entry is not his."""
    kind = entry.get("type")
    if kind == ENTRY_ATTACHMENT:
        attachment = _dict(entry.get("attachment"))
        if attachment.get("type") != ATTACHMENT_QUEUED_MESSAGE:
            return None
        if not _from_human(attachment):
            return None
        content = attachment.get("prompt")
    elif kind == ENTRY_USER and _from_human(entry):
        content = _dict(entry.get("message")).get("content")
    else:
        return None
    words = [
        text.strip()
        for text in _text_blocks(content)
        if text.strip() and not HARNESS_BLOCK.match(text)
    ]
    return "\n".join(words) or None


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


def agent_words_before_last_request(newest_first: Iterable[str]) -> str | None:
    """What the agent last said before the PM's last message: the thing a short
    "yes" or "go ahead" answers. ``None`` when he has sent nothing, or the agent had
    said nothing before it."""
    past_last_request = False
    for entry in _entries(newest_first):
        if not past_last_request:
            past_last_request = _pm_words(entry) is not None
            continue
        words = _agent_words(entry)
        if words is not None:
            return words
    return None
