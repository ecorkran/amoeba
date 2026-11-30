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
from importlib.metadata import PackageNotFoundError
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


def _refuses(call: _ShellCall, path: Path) -> bool:
    """Whether the call is refused under the marker at ``path``. Ends the marker when
    the user has typed since it was written.

    Raises:
        MarkerError: The marker file is bad.
        OSError: The marker or the transcript could not be read or removed.
    """
    marker = read_marker(path)
    if marker is None or not is_start_command(call.command):
        return False
    newest = last_pm_entry_id(Path(call.transcript_path))
    # No message found, or a newest one with no uuid, counts as nothing newer: the
    # marker holds (D1's dead end).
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


def _remove_bad_marker(path: Path, bad: MarkerError) -> str:
    """Remove a file that is not a marker; what to report about it."""
    try:
        delete_marker(path)
    except OSError as error:
        # Handled: both causes go on the one line, so neither hides the other.
        return f"{bad}; the file could not be deleted: {error}"
    return f"{bad}; the file was deleted"


def _failed(reason: object) -> int:
    """Report the gate's failure on stderr; the exit code that lets the command run."""
    sys.stderr.write(f"{PROGRAM_NAME}: {reason}\n")
    return EXIT_FAILED


def main() -> int:
    """Read the hook's input and refuse or pass the command; the process exit code."""
    try:
        call = _read_call(sys.stdin.read())
        path = marker_path(state_home(), call.session_id)
        try:
            refused = _refuses(call, path)
        except MarkerError as bad:
            # Handled, not re-raised: a file that is not a marker gates nothing, so
            # it is removed (no later call fails on it) and reported once.
            return _failed(_remove_bad_marker(path, bad))
    except (ValueError, OSError, AmoebaHomeError, PackageNotFoundError) as error:
        # The process boundary: report once; Claude Code then runs the command.
        return _failed(error)
    if refused:
        sys.stdout.write(json.dumps(_refusal(call.command)))
    return EXIT_OK
