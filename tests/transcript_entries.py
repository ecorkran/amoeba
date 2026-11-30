"""Claude Code session transcript entries, for tests of code that reads a transcript.

Each carries the fields Claude Code wrote in a real session transcript on 2026-11-21
(one JSON object per line, each content block its own entry).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def pm_prompt(text: str, uuid: str) -> dict[str, Any]:
    """A message the PM typed that starts a turn."""
    return {
        "type": "user",
        "uuid": uuid,
        "isSidechain": False,
        "promptSource": "sdk",
        "turnOrigin": "human",
        "origin": {"kind": "human"},
        "message": {"role": "user", "content": [{"type": "text", "text": text}]},
    }


def pm_mid_turn(text: str, uuid: str) -> dict[str, Any]:
    """A message the PM sent while the agent was working."""
    return {
        "type": "attachment",
        "uuid": uuid,
        "isSidechain": False,
        "attachment": {
            "type": "queued_command",
            "prompt": [{"type": "text", "text": text}],
            "commandMode": "prompt",
            "origin": {"kind": "human"},
        },
    }


def agent(block: dict[str, Any]) -> dict[str, Any]:
    """One content block the agent produced."""
    return {
        "type": "assistant",
        "isSidechain": False,
        "message": {"role": "assistant", "content": [block]},
    }


TEXT = agent({"type": "text", "text": "Here is the answer."})
TOOL_USE = agent({"type": "tool_use", "id": "t1", "name": "Bash", "input": {}})
TOOL_RESULT: dict[str, Any] = {
    "type": "user",
    "isSidechain": False,
    "message": {
        "role": "user",
        "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}],
    },
}
HOOK_FEEDBACK: dict[str, Any] = {
    "type": "user",
    "isMeta": True,
    "message": {"role": "user", "content": "Stop hook feedback: carry on."},
}
PEER_MESSAGE: dict[str, Any] = {
    "type": "user",
    "isMeta": True,
    "turnOrigin": "peer",
    "origin": {"kind": "peer", "name": "sq"},
    "message": {"role": "user", "content": "Another Claude session sent a message"},
}
TASK_NOTIFICATION: dict[str, Any] = {
    "type": "user",
    "turnOrigin": "task_notification",
    "origin": {"kind": "task-notification"},
    "message": {"role": "user", "content": "<task-notification>done"},
}
#: ``/sq:summary --restore`` as Claude Code wrote it on 2026-11-22: the command tags
#: in one string, from the PM. The command's instructions follow in an ``isMeta`` entry.
SUMMARY_RESTORE: dict[str, Any] = {
    "type": "user",
    "uuid": "slash-2",
    "isSidechain": False,
    "origin": {"kind": "human"},
    "message": {
        "role": "user",
        "content": (
            "<command-message>sq:summary</command-message>\n"
            "<command-name>/sq:summary</command-name>\n"
            "<command-args>--restore</command-args>"
        ),
    },
}
SLASH_COMMAND_INSTRUCTIONS: dict[str, Any] = {
    "type": "user",
    "isMeta": True,
    "isSidechain": False,
    "message": {
        "role": "user",
        "content": [{"type": "text", "text": "Generate a clipboard summary."}],
    },
}


def pm_prompt_from_the_ide(text: str, uuid: str) -> dict[str, Any]:
    """A PM message with the text blocks the IDE and the browser tools add to it."""
    entry = pm_prompt(text, uuid)
    entry["message"]["content"] = [
        {
            "type": "text",
            "text": "<ide_opened_file>The user opened the file /a/b.toml in the IDE. "
            "This may or may not be related to the current task.</ide_opened_file>",
        },
        {"type": "text", "text": "<browser_instruction># Browser automation"},
        {"type": "text", "text": text},
    ]
    return entry


def pm_image_only(uuid: str) -> dict[str, Any]:
    """A message from the PM that is a pasted image and no text."""
    entry = pm_prompt("", uuid)
    entry["message"]["content"] = [
        {
            "type": "image",
            "source": {"type": "base64", "media_type": "image/png", "data": "iVBORw0K"},
        }
    ]
    return entry


def pm_harness_only(uuid: str) -> dict[str, Any]:
    """An entry with human origin that holds only a block the IDE wrote."""
    return pm_prompt(
        "<ide_opened_file>The user opened /a/b.toml in the IDE.</ide_opened_file>",
        uuid,
    )


def transcript_lines(*entries: dict[str, Any]) -> list[str]:
    """``entries`` as transcript lines, oldest first, in Claude Code's compact form:
    characters outside ASCII are written raw."""
    return [
        json.dumps(entry, separators=(",", ":"), ensure_ascii=False)
        for entry in entries
    ]


def newest_first(*entries: dict[str, Any]) -> list[str]:
    """``entries`` (given oldest first) as transcript lines, newest first."""
    return list(reversed(transcript_lines(*entries)))


def write_transcript(path: Path, *entries: dict[str, Any], tail: bytes = b"") -> Path:
    """Write ``entries`` (oldest first) as the transcript file at ``path``; ``tail`` is
    a last line still being written."""
    lines = [line.encode("utf-8") for line in transcript_lines(*entries)]
    path.write_bytes(b"\n".join([*lines, tail] if tail else lines))
    return path


def _cut_line(text: str, before: str, keep: int) -> bytes:
    """A PM prompt's line cut ``keep`` bytes into ``before``, part of its ``text``."""
    [line] = transcript_lines(pm_prompt(text, "cut-1"))
    raw = line.encode("utf-8")
    return raw[: raw.index(before.encode("utf-8")) + keep]


#: A PM message's line cut short in the middle of its text.
CUT_SHORT_LINE: bytes = _cut_line("run the whole review", "whole", 2)
#: The same, cut after the first of the three bytes of an em dash.
CUT_MID_CHARACTER: bytes = _cut_line("go \u2014 now", "\u2014", 1)
