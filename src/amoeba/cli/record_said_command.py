"""``amoeba record-said``: the hooks that record what the user types or chooses (271,
D1, D2).

Claude Code runs it on ``UserPromptSubmit`` and after a question dialog. That hook
cannot wait, and its input does not say who sent the prompt, so it only starts a
detached child and exits. The child reads the transcript, where the entry says who
wrote it, and records each fresh entry of the user's.

Neither half prints into the session, where a ``UserPromptSubmit`` hook's output would
go. A failure is one line in ``<logs>/said/<day>.jsonl``, which never holds the user's
words, and exit 0; a state home that cannot be found or written is one stderr line and
exit 1. CLI-only: no ``OperationName``, no tool, no ``-j``.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final, cast

from amoeba.amoeba_script import resolve_amoeba_script
from amoeba.cli.day_log import append_day_line
from amoeba.cli.help_format import add_command
from amoeba.config.home import AmoebaHomeError, logs_dir, state_layout
from amoeba.operations.answering_run import STDERR_LOG_SUFFIX, STDOUT_LOG_SUFFIX
from amoeba.operations.errors import stderr_text
from amoeba.operations.here import CfRun, gather_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.pm_requests import UserEntry, fresh_user_entries, newest_lines
from amoeba.operations.processes import Spawner, start_child
from amoeba.operations.resume import LOG_STAMP_FORMAT
from amoeba.operations.said_models import (
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
)
from amoeba.operations.stand_in import CHILD_ENV_VAR
from amoeba.operations.steps.models import SAID_RECORD
from amoeba.operations.steps.models_said import SaidEntry, SaidRecordRequest
from amoeba.upstream.squadron.launch import LaunchError, LaunchLogs
from amoeba.wire.times import TICK_TIMES
from amoeba.wiring import OPERATIONAL_ERRORS, load_config
from amoeba.wiring_door import steps_for
from amoeba.wiring_steps import LastReply

RECORD_SAID_COMMAND: Final = "record-said"
#: The day log of failures, which ``amoeba status`` warns about.
SAID_LOG_NAME: Final = "said"
CHILD_LOG_DIR_NAME: Final = "children"

#: How often the child looks at the transcript, and for how long: Claude Code writes
#: the entry shortly after the hook starts.
ENTRY_POLL_SECONDS: Final = 0.2
ENTRY_WAIT_SECONDS: Final = 10.0
#: An entry written longer than this before the child started is not sent by it.
FRESH_SECONDS: Final = 10.0

EXIT_OK: Final = 0
EXIT_FAILED: Final = 1


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Waiting:
    """The child's clocks and how long it looks, so a test need not wait."""

    wait_seconds: float = ENTRY_WAIT_SECONDS
    poll_seconds: float = ENTRY_POLL_SECONDS
    clock: Callable[[], datetime] = _utc_now
    monotonic: Callable[[], float] = time.monotonic
    sleep: Callable[[float], None] = time.sleep


class RecordSaidInputError(Exception):
    """The hook's input or a transcript entry cannot be used; the message never
    quotes it."""


def register_record_said(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        RECORD_SAID_COMMAND,
        "internal: the hook that records what the user types in a session",
        listed=False,
    )
    parser.set_defaults(cli_only=RECORD_SAID_COMMAND)
    parser.add_argument("--session", help="the child's session id")
    parser.add_argument("--transcript", help="the child's transcript file")
    parser.add_argument("--directory", help="the child's session directory")
    return parser


def run_record_said(
    session: str | None,
    transcript: str | None,
    directory: str | None,
    *,
    spawner: Spawner = start_child,
    cf_run: CfRun = subprocess.run,
    waiting: Waiting = Waiting(),  # noqa: B008  frozen
) -> int:
    """The hook when no ``session`` is given, otherwise the child it started. Returns
    the process exit code: 0 after any failure that could be logged."""
    if os.environ.get(CHILD_ENV_VAR):
        return EXIT_OK  # the stand-in's own model call: nothing of the user's
    noted = session
    try:
        try:
            if session is None:
                hook_input = _hook_input()
                noted = _named(hook_input, "session_id")
                _start(hook_input, noted, spawner)
            else:
                if transcript is None or directory is None:
                    raise RecordSaidInputError(
                        "--session needs --transcript and --directory"
                    )
                _record(session, Path(transcript), directory, cf_run, waiting)
        except AmoebaHomeError:
            raise  # no state home: there is no log to write to
        except Exception as error:  # noqa: BLE001 - the process boundary
            # A hook must not fail the user's turn, and whatever went wrong is shown
            # by `amoeba status`. An unexpected error's text could hold the user's
            # words, so only its class name is written.
            append_day_line(
                SAID_LOG_NAME,
                {"session": noted, "reason": _reason(error)},
                waiting.clock(),
            )
    except (AmoebaHomeError, OSError) as error:
        sys.stderr.write(f"amoeba {RECORD_SAID_COMMAND}: {stderr_text(error)}\n")
        return EXIT_FAILED
    return EXIT_OK


def _reason(error: Exception) -> str:
    if isinstance(error, (*OPERATIONAL_ERRORS, RecordSaidInputError)):
        return stderr_text(error)
    return type(error).__name__


# --- the hook ---------------------------------------------------------------------


def _hook_input() -> dict[str, Any]:
    try:
        value = json.loads(sys.stdin.read())
    except ValueError as error:
        raise RecordSaidInputError("the hook's input is not JSON") from error
    if not isinstance(value, dict):
        raise RecordSaidInputError("the hook's input is not a JSON object")
    return cast("dict[str, Any]", value)


def _named(hook_input: dict[str, Any], key: str) -> str:
    value = hook_input.get(key)
    if not isinstance(value, str) or not value:
        raise RecordSaidInputError(f"the hook's input has no {key}")
    return value


def _start(hook_input: dict[str, Any], session: str, spawner: Spawner) -> None:
    """Start the child, detached. The prompt's text is not passed on."""
    transcript = _named(hook_input, "transcript_path")
    directory = _named(hook_input, "cwd")
    script = resolve_amoeba_script()
    logs = logs_dir() / SAID_LOG_NAME / CHILD_LOG_DIR_NAME
    stem = f"{_utc_now():{LOG_STAMP_FORMAT}}-{secrets.token_hex(4)}"
    started = spawner(
        [
            str(script),
            RECORD_SAID_COMMAND,
            f"--session={session}",
            f"--transcript={transcript}",
            f"--directory={directory}",
        ],
        Path(directory),
        LaunchLogs(
            stdout=logs / f"{stem}{STDOUT_LOG_SUFFIX}",
            stderr=logs / f"{stem}{STDERR_LOG_SUFFIX}",
        ),
    )
    if isinstance(started, LaunchError):
        raise RecordSaidInputError(f"the child did not start: {started.detail}")


# --- the child --------------------------------------------------------------------


def _record(
    session: str, transcript: Path, directory: str, cf_run: CfRun, waiting: Waiting
) -> None:
    """Send each fresh entry of the user's once, looking for the whole wait."""
    # Read before `cf` is asked, so a slow one does not age an entry out.
    not_before = waiting.clock() - timedelta(seconds=FRESH_SECONDS)
    here = gather_caller(Path(directory), cf_run)
    deadline = waiting.monotonic() + waiting.wait_seconds
    sent: set[str] = set()
    unreadable: list[None] = []
    seen: tuple[int, int] | None = None
    while True:
        state = _state_of(transcript)
        if state is not None and state != seen:
            seen = state
            for entry in fresh_user_entries(
                newest_lines(transcript),
                not_before,
                on_unreadable=lambda: unreadable.append(None),
            ):
                if entry.entry_uuid not in sent:
                    _send(_request(session, here, directory, entry), waiting)
                    sent.add(entry.entry_uuid)
        if waiting.monotonic() >= deadline:
            break
        waiting.sleep(waiting.poll_seconds)
    # Said once, after the whole wait: the readable entries are recorded first.
    if unreadable:
        raise RecordSaidInputError(
            "a message of the user's could not be read: no uuid or no timestamp"
        )


def _state_of(transcript: Path) -> tuple[int, int] | None:
    """The file's size and modification time, or ``None`` when it is not there yet,
    which is so for a session's first message."""
    try:
        found = transcript.stat()
    except FileNotFoundError:
        return None
    return found.st_size, found.st_mtime_ns


def _request(
    session: str,
    here: HereCaller | HereNotAProject,
    directory: str,
    entry: UserEntry,
) -> SaidRecordRequest:
    """The step's request: the words cut with their start kept, the question with its
    end kept, because the question closes the agent's message."""
    question = entry.question
    return SaidRecordRequest(
        session_id=session,
        here=here,
        directory=directory,
        entry=SaidEntry(
            entry_uuid=entry.entry_uuid,
            text=entry.words[:SAID_TEXT_MAX_CHARS],
            text_cut=len(entry.words) > SAID_TEXT_MAX_CHARS,
            question=None if question is None else question[-SAID_QUESTION_MAX_CHARS:],
            question_cut=question is not None
            and len(question) > SAID_QUESTION_MAX_CHARS,
        ),
    )


def _send(request: SaidRecordRequest, waiting: Waiting) -> None:
    """One ``said_record``, one attempt. The steps are opened for this call alone: the
    local store is not held through the wait, and a machine that joins or leaves a hub
    meanwhile is followed."""
    with steps_for(
        state_layout(), LastReply(), load_config, TICK_TIMES, clock=waiting.clock
    ) as steps:
        steps.run(SAID_RECORD, request)
