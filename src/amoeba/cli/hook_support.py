"""What Amoeba's quiet Claude Code hooks share (``record-said``, ``report-turn``): their
input, the log paths of the child each starts, and the reason a failure is logged with.

Such a hook never fails the user's turn: a failure is one line in its day log, which
never quotes the hook's input.
"""

from __future__ import annotations

import json
import secrets
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Final, cast

from amoeba.operations.answering_run import STDERR_LOG_SUFFIX, STDOUT_LOG_SUFFIX
from amoeba.operations.errors import stderr_text
from amoeba.operations.resume import LOG_STAMP_FORMAT
from amoeba.upstream.squadron.launch import LaunchLogs
from amoeba.wiring import OPERATIONAL_ERRORS

#: Under a hook's day log directory: what its children wrote.
CHILD_LOG_DIR_NAME: Final = "children"

HOOK_EXIT_OK: Final = 0
HOOK_EXIT_FAILED: Final = 1


class HookError(Exception):
    """The hook's input cannot be used, or its child did not start; the message never
    quotes the input."""


def read_hook_input() -> dict[str, Any]:
    """The hook's JSON object on stdin.

    Raises:
        HookError: It is something else.
    """
    try:
        value = json.loads(sys.stdin.read())
    except ValueError as error:
        raise HookError("the hook's input is not JSON") from error
    if not isinstance(value, dict):
        raise HookError("the hook's input is not a JSON object")
    return cast("dict[str, Any]", value)


def named_text(hook_input: dict[str, Any], key: str) -> str:
    """The text the hook's input has under ``key``.

    Raises:
        HookError: It has none.
    """
    value = hook_input.get(key)
    if not isinstance(value, str) or not value:
        raise HookError(f"the hook's input has no {key}")
    return value


def logged_reason(error: Exception) -> str:
    """How a failure is written in the day log. An unexpected error's text could hold
    the user's words or a report's line, so only its class name is."""
    if isinstance(error, (*OPERATIONAL_ERRORS, HookError)):
        return stderr_text(error)
    return type(error).__name__


def child_logs(directory: Path, now: datetime) -> LaunchLogs:
    """A fresh pair of log paths in ``directory``: ``start_child`` refuses a log that
    already exists."""
    stem = f"{now:{LOG_STAMP_FORMAT}}-{secrets.token_hex(4)}"
    return LaunchLogs(
        stdout=directory / f"{stem}{STDOUT_LOG_SUFFIX}",
        stderr=directory / f"{stem}{STDERR_LOG_SUFFIX}",
    )
