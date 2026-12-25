"""``amoeba report-turn``: the hooks that report what a session is doing (381, D2, D3,
D5).

Claude Code runs it on the events of ``turn_events``. The hook must not wait for the
hub, so it works out the report, finds the client process it was started by and starts
a detached child, which sends it. The stand-in, which owns the turn's end, starts the
same child with ``start_report_child``.

The report goes to the child in one environment variable, never on the command line,
which other users of the machine can read. Neither half prints into the session. A
report that failed or found no session is one line in ``<logs>/report/<day>.jsonl``, and
one sent without its conversation (382, D1) is another, whether or not it was recorded.
No line holds the report's own, and the exit is 0; a state home that cannot be found or
written is one stderr line and exit 1. CLI-only: no ``OperationName``, no tool, no
``-j``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

from amoeba.amoeba_script import resolve_amoeba_script
from amoeba.cli.day_log import append_day_line, child_log_day_dir, prune_child_logs
from amoeba.cli.help_format import add_command
from amoeba.cli.hook_support import (
    HOOK_EXIT_FAILED,
    HOOK_EXIT_OK,
    REASON_KEY,
    HookError,
    child_logs,
    logged_reason,
    named_text,
    read_hook_input,
)
from amoeba.cli.turn_events import reported_by
from amoeba.config.home import AmoebaHomeError, state_layout
from amoeba.operations.client_process import (
    ClientProcessMissing,
    PsRunner,
    find_client_process,
)
from amoeba.operations.errors import stderr_text
from amoeba.operations.here import CfRun, gather_caller
from amoeba.operations.processes import Spawner, start_child
from amoeba.operations.said_models import is_entry_id
from amoeba.operations.stand_in import CHILD_ENV_VAR
from amoeba.operations.steps.models_report import (
    SESSION_REPORT,
    SessionReportOutcome,
    SessionReportRequest,
    clean_line,
)
from amoeba.store.vocabulary import SessionState
from amoeba.upstream.squadron.launch import LaunchError
from amoeba.wire.times import TICK_TIMES, DoorTimes
from amoeba.wiring import load_config
from amoeba.wiring_door import steps_for
from amoeba.wiring_steps import LastReply

REPORT_TURN_COMMAND: Final = "report-turn"
#: The day log of reports that were not recorded.
REPORT_LOG_NAME: Final = "report"
OUTCOME_KEY: Final = "outcome"
#: A log line's outcome is this, ``no_session`` or ``NO_CONVERSATION``; ``amoeba
#: status`` warns of this one alone.
REPORT_FAILED: Final = "failed"
#: The report was sent, and says nothing of which conversation it came from (382, D1).
NO_CONVERSATION: Final = "no_conversation"
CONVERSATION_MISSING: Final = "the hook's input named no conversation"
CONVERSATION_MALFORMED: Final = "the hook's input named a malformed conversation id"
#: The report, as JSON, from the hook to its child.
REPORT_ENV_VAR: Final = "AMOEBA_REPORT_TURN"

#: The waits before the child asks again after ``no_session``: a session's first prompt
#: can come before its server's first tick.
HOOK_RETRY_SECONDS: Final = (1.0, 2.0, 4.0, 8.0)
NO_SESSION_REASON: Final = "no live session of this machine has this client process"


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Sending:
    """The child's waits and the door's times, so a test need not wait."""

    times: DoorTimes = TICK_TIMES
    sleep: Callable[[float], None] = time.sleep


@dataclass(frozen=True)
class TurnReport:
    """What one hook reports."""

    state: SessionState
    line: str | None
    #: The machine's monotonic clock when the hook started (D4).
    hook_order: int
    #: The client that ran the hook, or why none was found.
    client: int | ClientProcessMissing
    #: Claude Code's id of the session, which the hub stores as the report's
    #: conversation (382, D1), as the hook's input gave it.
    session: str | None


def register_report_turn(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        REPORT_TURN_COMMAND,
        "internal: the hook that reports what a session is doing",
        listed=False,
    )
    parser.set_defaults(cli_only=REPORT_TURN_COMMAND)
    parser.add_argument(
        "--send", action="store_true", help="the child: send the report it was given"
    )
    return parser


def run_report_turn(
    *,
    send: bool,
    spawner: Spawner = start_child,
    ps_runner: PsRunner = subprocess.run,
    cf_run: CfRun = subprocess.run,
    sending: Sending = Sending(),  # noqa: B008  frozen
) -> int:
    """The hook, or with ``send`` the child it started. Returns the process exit code:
    0 after any failure that could be logged."""
    # Taken before anything else: it is this hook's place among the session's.
    hook_order = time.monotonic_ns()
    if os.environ.get(CHILD_ENV_VAR):
        return HOOK_EXIT_OK  # the stand-in's own model call: no session of the user's
    try:
        if send:
            _run_child(cf_run, sending)
        else:
            _run_hook(hook_order, spawner, ps_runner)
    except (AmoebaHomeError, OSError) as error:
        sys.stderr.write(f"amoeba {REPORT_TURN_COMMAND}: {stderr_text(error)}\n")
        return HOOK_EXIT_FAILED
    return HOOK_EXIT_OK


def log_unrecorded(session: str | None, outcome: str, reason: str) -> None:
    """One line for a report that was not recorded; never the report's own line.

    Raises:
        AmoebaHomeError: There is no state home, so no log.
        OSError: The log could not be written.
    """
    append_day_line(
        REPORT_LOG_NAME,
        {"session": session, OUTCOME_KEY: outcome, REASON_KEY: reason},
        _utc_now(),
    )


def session_named(hook_input: dict[str, Any]) -> str | None:
    """Claude Code's session id; a report does without it."""
    session = hook_input.get("session_id")
    return session if isinstance(session, str) else None


# --- the hook ---------------------------------------------------------------------


def _run_hook(hook_order: int, spawner: Spawner, ps_runner: PsRunner) -> None:
    session: str | None = None
    try:
        hook_input = read_hook_input()
        session = session_named(hook_input)
        reported = reported_by(hook_input)
        if reported is None:
            return
        state, line = reported
        client = find_client_process(ps_runner)
        start_report_child(
            TurnReport(state, line, hook_order, client, session),
            Path(named_text(hook_input, "cwd")),
            spawner,
        )
    except AmoebaHomeError:
        raise  # no state home: there is no log to write to
    except Exception as error:  # noqa: BLE001 - the process boundary
        # A hook must not fail the user's turn; `amoeba status` warns of the line.
        log_unrecorded(session, REPORT_FAILED, logged_reason(error))


def start_report_child(report: TurnReport, cwd: Path, spawner: Spawner) -> None:
    """Start the child that sends ``report``, detached, in ``cwd``. With no client
    there is no session to report for: that is a log line and no child.

    Raises:
        HookError: The child did not start.
        AmoebaHomeError: There is no state home.
        OSError: The log could not be written, or an old one not deleted.
    """
    if isinstance(report.client, ClientProcessMissing):
        outcome = SessionReportOutcome.NO_SESSION.value
        log_unrecorded(report.session, outcome, report.client.reason)
        return
    now = _utc_now()
    prune_child_logs(REPORT_LOG_NAME, now)
    logs = child_log_day_dir(REPORT_LOG_NAME, now)
    argv = [str(resolve_amoeba_script()), REPORT_TURN_COMMAND, "--send"]
    # The child inherits it. Cut first: an environment variable has a size limit.
    os.environ[REPORT_ENV_VAR] = json.dumps(
        {
            "state": report.state.value,
            "line": None if report.line is None else clean_line(report.line),
            "client_process": report.client,
            "hook_order": report.hook_order,
            "session": report.session,
        }
    )
    try:
        started = spawner(argv, cwd, child_logs(logs, now))
    finally:
        del os.environ[REPORT_ENV_VAR]
    if isinstance(started, LaunchError):
        raise HookError(f"the child did not start: {started.detail}")


# --- the child --------------------------------------------------------------------


def _run_child(cf_run: CfRun, sending: Sending) -> None:
    session: str | None = None
    try:
        given = _given_report()
        named = given.pop("session")
        # From here on a malformed id is in no request and no log line.
        session = named if named is not None and is_entry_id(named) else None
        outcome = _send(given, session, cf_run, sending)
        if outcome is SessionReportOutcome.NO_SESSION:
            log_unrecorded(session, outcome.value, NO_SESSION_REASON)
        if session is None:
            reason = CONVERSATION_MISSING if named is None else CONVERSATION_MALFORMED
            log_unrecorded(None, NO_CONVERSATION, reason)
    except AmoebaHomeError:
        raise  # no state home: there is no log to write to
    except Exception as error:  # noqa: BLE001 - the process boundary
        # Caught here so that no traceback reaches the child's own log files.
        log_unrecorded(session, REPORT_FAILED, logged_reason(error))


def _given_report() -> dict[str, Any]:
    """The report the hook left in the environment, taken out of it so that no process
    this one starts is given it."""
    text = os.environ.pop(REPORT_ENV_VAR, None)
    if text is None:
        raise HookError(f"--send needs {REPORT_ENV_VAR}")
    return json.loads(text)


def _send(
    given: dict[str, Any], conversation: str | None, cf_run: CfRun, sending: Sending
) -> SessionReportOutcome:
    """The hub's answer, asked again after each of ``HOOK_RETRY_SECONDS`` while it is
    ``no_session``. The steps are opened for each attempt, so the local store is not
    held through a wait."""
    request = SessionReportRequest(
        session_id=None,
        client_process=given["client_process"],
        state=SessionState(given["state"]),
        line=given["line"],
        hook_order=given["hook_order"],
        here=gather_caller(Path.cwd(), cf_run),
        conversation=conversation,
    )
    outcome = _attempt(request, sending)
    for wait in HOOK_RETRY_SECONDS:
        if outcome is not SessionReportOutcome.NO_SESSION:
            break
        sending.sleep(wait)
        outcome = _attempt(request, sending)
    return outcome


def _attempt(request: SessionReportRequest, sending: Sending) -> SessionReportOutcome:
    with steps_for(state_layout(), LastReply(), load_config, sending.times) as steps:
        return steps.run(SESSION_REPORT, request).outcome
