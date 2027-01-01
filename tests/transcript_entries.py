"""Claude Code session transcript entries, for tests of code that reads a transcript.

Each carries the fields Claude Code wrote in a real session transcript on 2026-11-21
(one JSON object per line, each content block its own entry).
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from amoeba.operations.mandate_texts import STEP_PREFIX
from amoeba.operations.stand_in import REASON_PREFIX, REASON_SUFFIX, reason_for


def stamp(when: datetime) -> str:
    """``when`` as Claude Code writes a ``timestamp``."""
    return when.astimezone(UTC).isoformat(timespec="milliseconds")[:-6] + "Z"


def _timed(entry: dict[str, Any], timestamp: datetime | None) -> dict[str, Any]:
    """``entry`` with the ``timestamp`` and ``promptId`` of a written one, when a
    time is given."""
    if timestamp is None:
        return entry
    return {
        **entry,
        "timestamp": stamp(timestamp),
        "promptId": f"prompt-of-{entry['uuid']}",
    }


def pm_prompt(
    text: str, uuid: str, timestamp: datetime | None = None
) -> dict[str, Any]:
    """A message the PM typed that starts a turn."""
    entry: dict[str, Any] = {
        "type": "user",
        "uuid": uuid,
        "isSidechain": False,
        "promptSource": "sdk",
        "turnOrigin": "human",
        "origin": {"kind": "human"},
        "message": {"role": "user", "content": [{"type": "text", "text": text}]},
    }
    return _timed(entry, timestamp)


def pm_mid_turn(
    text: str, uuid: str, timestamp: datetime | None = None
) -> dict[str, Any]:
    """A message the PM sent while the agent was working."""
    entry: dict[str, Any] = {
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
    return _timed(entry, timestamp)


def instructions(
    files: dict[str, str],
    uuid: str,
    timestamp: datetime,
    *,
    kind: str = "Project",
    **more: object,
) -> dict[str, Any]:
    """The rules and memory files a session was given, by path, as Claude Code 2.1.357
    wrote them. ``more`` are keys some entries also have: ``changed``, ``reason``."""
    listed = [
        {"path": path, "type": kind, "content": content}
        for path, content in files.items()
    ]
    return {
        "parentUuid": None,
        "isSidechain": False,
        "attachment": {"type": "instructions", "files": listed, **more},
        "type": "attachment",
        "uuid": uuid,
        "timestamp": stamp(timestamp),
        "rendered": [
            {"type": "text", "text": "The instructions as the model had them."}
        ],
        "renderedRole": "user",
        "userType": "external",
        "entrypoint": "cli",
        "cwd": "/repo",
        "sessionId": "s1",
        "version": "2.1.357",
        "gitBranch": "main",
    }


def dialog_question(
    question: str, *options: tuple[str, str], multi_select: bool = False
) -> dict[str, Any]:
    """One question of a dialog; each option is ``(label, description)``."""
    return {
        "question": question,
        "header": "Choose",
        "options": [
            {"label": label, "description": description}
            for label, description in options
        ],
        "multiSelect": multi_select,
    }


def dialog_answer(
    questions: list[dict[str, Any]],
    answers: dict[str, str],
    uuid: str,
    timestamp: datetime,
    *,
    annotations: dict[str, dict[str, str]] | None = None,
    response: str | None = None,
    afk_timeout_ms: int | None = None,
    decision: str = "accept",
    source: str | None = "user_temporary",
) -> dict[str, Any]:
    """An answered question dialog, as Claude Code wrote 11 of them on 2026-12-14.
    ``annotations``, ``response`` and ``afkTimeoutMs`` are as Claude Code 2.1.325's
    program names them. ``source=None`` leaves the source out."""
    result: dict[str, Any] = {"questions": questions, "answers": answers}
    for key, value in (
        ("annotations", annotations),
        ("response", response),
        ("afkTimeoutMs", afk_timeout_ms),
    ):
        if value is not None:
            result[key] = value
    permission = {"decision": decision}
    if source is not None:
        permission["source"] = source
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": stamp(timestamp),
        "isSidechain": False,
        "message": {
            "role": "user",
            "content": [
                {"type": "tool_result", "tool_use_id": "t-ask", "content": "answered"}
            ],
        },
        "permissionDecision": permission,
        "toolUseResult": result,
    }


def agent(block: dict[str, Any]) -> dict[str, Any]:
    """One content block the agent produced."""
    return {
        "type": "assistant",
        "isSidechain": False,
        "message": {"role": "assistant", "content": [block]},
    }


def agent_said(text: str, uuid: str, timestamp: datetime) -> dict[str, Any]:
    """Text the agent wrote, with its time, as a written entry has it."""
    said = agent({"type": "text", "text": text})
    return {**said, "uuid": uuid, "timestamp": stamp(timestamp)}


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


def hook_feedback(reason: str) -> dict[str, Any]:
    """A ``Stop`` hook's reason as Claude Code gave it to the agent on 2026-12-07."""
    return {
        "type": "user",
        "isMeta": True,
        "isSidechain": False,
        "rowSource": "hook",
        "message": {"role": "user", "content": f"Stop hook feedback:\n{reason}"},
    }


def stand_in_feedback(decision: str, case_id: int | None = None) -> dict[str, Any]:
    """The stand-in's decision as the agent is given it. With no ``case_id`` it is one
    of the release before cases (320)."""
    reason = (
        f"{REASON_PREFIX}{decision}{REASON_SUFFIX}"
        if case_id is None
        else reason_for(decision, case_id)
    )
    return hook_feedback(reason)


def step_feedback(rest: str = "The next step of initiative 100.") -> dict[str, Any]:
    """A step of a mandate as the hook gives it to the agent (slice 325)."""
    return hook_feedback(f"{STEP_PREFIX}{rest}")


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
