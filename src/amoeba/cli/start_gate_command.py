"""``amoeba-start-gate``: the ``PreToolUse`` hook on ``Bash`` (slice 268, D3).

Claude Code runs it before every shell command, with the hook's JSON on stdin. It
refuses a command that starts new work while the session's stand-in marker stands and
the user has typed nothing since: it prints a ``deny`` decision and exits 0. Otherwise
it prints nothing and exits 0.

A failure of the gate (bad input, an unreadable marker or transcript) is one line on
stderr and exit 1, which Claude Code shows while running the command.

It runs before every shell command, so it imports only the standard library and a few
small ``amoeba`` modules.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

from amoeba.config.home import AmoebaHomeError, state_home
from amoeba.operations.pm_requests import last_pm_entry_id
from amoeba.operations.start_gate import is_start_command
from amoeba.operations.start_marker import (
    MarkerError,
    delete_marker,
    marker_path,
    read_marker,
)

PROGRAM_NAME: Final = "amoeba-start-gate"
#: The command may run, or the refusal is on stdout.
EXIT_OK: Final = 0
#: The gate failed: Claude Code shows stderr and runs the command.
EXIT_FAILED: Final = 1

#: The hook input's fields.
SESSION_ID_INPUT: Final = "session_id"
TRANSCRIPT_PATH_INPUT: Final = "transcript_path"
TOOL_INPUT: Final = "tool_input"
COMMAND_INPUT: Final = "command"
#: The decision's fields and values.
HOOK_OUTPUT: Final = "hookSpecificOutput"
HOOK_EVENT_NAME: Final = "hookEventName"
PRE_TOOL_USE: Final = "PreToolUse"
PERMISSION_DECISION: Final = "permissionDecision"
PERMISSION_DENY: Final = "deny"
PERMISSION_REASON: Final = "permissionDecisionReason"

COMMAND_PLACEHOLDER: Final = "<command>"
REFUSAL_TEMPLATE: Final = (
    "Amoeba's start gate: `<command>` starts new work, and this turn is continuing "
    "on the stand-in's answer, not on the user's own words. Only the user's own words "
    "start work. Do not retry it or reach it another way. End your turn and say which "
    "command you were about to run."
)


@dataclass(frozen=True)
class _ShellCall:
    """The shell command the hook is asked about."""

    session_id: str
    transcript_path: str
    command: str


def _object(value: object, name: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} is not a JSON object")
    return cast("dict[str, object]", value)


def _string(fields: dict[str, object], name: str) -> str:
    value = fields.get(name)
    if not isinstance(value, str):
        raise ValueError(f"the hook input has no string {name}")
    return value


def _read_call(raw: str) -> _ShellCall:
    """The call in the hook's input.

    Raises:
        ValueError: The input is not JSON, or a field is missing or not a string.
    """
    fields = _object(json.loads(raw), "the hook input")
    tool_input = _object(fields.get(TOOL_INPUT), TOOL_INPUT)
    return _ShellCall(
        session_id=_string(fields, SESSION_ID_INPUT),
        transcript_path=_string(fields, TRANSCRIPT_PATH_INPUT),
        command=_string(tool_input, COMMAND_INPUT),
    )


def _refuses(call: _ShellCall) -> bool:
    """Whether the call is refused. Ends the marker when the user has typed since it
    was written.

    Raises:
        ValueError: The session id cannot name a marker, or the marker file is bad.
        OSError: The marker or the transcript could not be read or removed.
        AmoebaHomeError: ``AMOEBA_HOME`` cannot name the state home.
    """
    path = marker_path(state_home(), call.session_id)
    try:
        marker = read_marker(path)
    except MarkerError:
        delete_marker(path)  # a bad file is removed; the boundary still reports it
        raise
    if marker is None or not is_start_command(call.command):
        return False
    newest = last_pm_entry_id(Path(call.transcript_path))
    # No message found counts as nothing newer: the marker holds (D1's dead end).
    if newest is not None and newest != marker.pm_entry_id:
        delete_marker(path)
        return False
    return True


def _refusal(command: str) -> dict[str, object]:
    reason = REFUSAL_TEMPLATE.replace(COMMAND_PLACEHOLDER, command)
    return {
        HOOK_OUTPUT: {
            HOOK_EVENT_NAME: PRE_TOOL_USE,
            PERMISSION_DECISION: PERMISSION_DENY,
            PERMISSION_REASON: reason,
        }
    }


def main() -> int:
    """Read the hook's input and refuse or pass the command; the process exit code."""
    try:
        call = _read_call(sys.stdin.read())
        refused = _refuses(call)
    except (ValueError, OSError, AmoebaHomeError) as error:
        # The process boundary: report once; Claude Code then runs the command.
        sys.stderr.write(f"{PROGRAM_NAME}: {error}\n")
        return EXIT_FAILED
    if refused:
        sys.stdout.write(json.dumps(_refusal(call.command)))
    return EXIT_OK
