"""One runner per ``amoeba`` command (slices 222 to 229): build the request, call the
operation through ``wiring.invoke``, print the result.

The runners are the process boundary's body: they read request text, hand each
operation its document and turn its result into output and an exit code. Errors the
operations raise are reported by ``cli.main``.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final

import yaml

from amoeba.cli.claude_hooks import ClaudeSettingsError, stale_events
from amoeba.cli.day_log import recent_lines
from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.hook_support import REASON_KEY
from amoeba.cli.record_said_command import RECORD_SAID_COMMAND, SAID_LOG_NAME
from amoeba.cli.registration_activity import activity_document
from amoeba.cli.registration_arguments import add_document, list_document, rm_document
from amoeba.cli.registration_mandates import carry_on_document, carry_stop_document
from amoeba.cli.registration_messages import (
    cancel_document,
    inbox_document,
    reply_document,
    send_document,
)
from amoeba.cli.registration_questions import answer_document, dismiss_document
from amoeba.cli.render.dispatch import render_result
from amoeba.cli.render.simple import render_handle_pause
from amoeba.cli.render.style import painter_for
from amoeba.cli.report_turn_command import (
    OUTCOME_KEY,
    REPORT_FAILED,
    REPORT_LOG_NAME,
    REPORT_TURN_COMMAND,
)
from amoeba.config.home import StateLayout, claude_settings_path, logs_dir, user_home
from amoeba.operations.calls_log import append_call, error_entry, result_entry
from amoeba.operations.names import Door, OperationName
from amoeba.operations.report_release_models import ReportMode
from amoeba.operations.set_up_models import SetUpResult
from amoeba.wiring import (
    OperationResult,
    default_deps,
    invoke,
    is_rejected,
    load_config,
    result_document,
)
from amoeba.wiring_door import joined
from amoeba.wiring_pause import handle_pause_in

STDIN_SOURCE: Final = "-"
#: How far back ``status`` looks for what the quiet hooks could not do.
HOOK_WARN_HOURS: Final = 24
STDIN_NAME: Final = "<stdin>"
JSON_INDENT: Final = 2


class RequestDocumentError(Exception):
    """The request cannot be read, is not UTF-8, or is not YAML; names the source."""


def read_request_document(source: str) -> object:
    """The parsed YAML of the file at ``source``, or of stdin when it is ``-``.

    A document that parses but has the wrong shape is returned as is; the operation
    reports it as ``malformed``.

    Raises:
        RequestDocumentError: Unreadable, not UTF-8 or not YAML.
    """
    text = read_text_source(source)
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as error:
        name = STDIN_NAME if source == STDIN_SOURCE else source
        raise RequestDocumentError(f"{name}: not YAML: {error}") from error


def read_text_source(source: str) -> str:
    """The text of the file at ``source``, or of stdin when it is ``-``.

    Raises:
        RequestDocumentError: Unreadable or not UTF-8.
    """
    name = STDIN_NAME if source == STDIN_SOURCE else source
    try:
        raw = (
            sys.stdin.buffer.read()
            if source == STDIN_SOURCE
            else Path(source).read_bytes()
        )
    except OSError as error:
        raise RequestDocumentError(f"{name}: cannot read: {error}") from error
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise RequestDocumentError(f"{name}: not UTF-8: {error}") from error


def _print_json(document: object) -> None:
    """A JSON document on stdout."""
    sys.stdout.write(json.dumps(document, indent=JSON_INDENT, ensure_ascii=False))
    sys.stdout.write("\n")


def _with_optional(
    document: dict[str, object], **optional: object
) -> dict[str, object]:
    """``document`` plus each optional value that was given."""
    return {**document, **{k: v for k, v in optional.items() if v is not None}}


def _report_release_document(arguments: argparse.Namespace) -> dict[str, object]:
    """The ``report_release`` document: the flags given, ``mode`` only for
    ``--correct`` or ``--withdraw`` (the default mode is ``report``)."""
    mode = (
        ReportMode.CORRECT
        if arguments.correct
        else ReportMode.WITHDRAW
        if arguments.withdraw
        else None
    )
    return _with_optional(
        {},
        mode=None if mode is None else mode.value,
        commit=arguments.commit,
        version=arguments.version,
        changed=arguments.changed,
        touched=arguments.touched,
    )


def _document_for(name: OperationName, arguments: argparse.Namespace) -> object:
    """The request document an in-process operation is given, from its arguments."""
    match name:
        case OperationName.ADD:
            return add_document(arguments, read_request_document)
        case OperationName.RM:
            return rm_document(arguments)
        case OperationName.LIST:
            return list_document(arguments)
        case OperationName.ANSWER:
            return answer_document(arguments)
        case OperationName.STATUS:
            return _with_optional({}, program=arguments.program)
        case OperationName.DECISIONS:
            return _with_optional({}, since=arguments.since, program=arguments.program)
        case OperationName.MARK_READ:
            return _with_optional(
                {}, through=arguments.through, cases_through=arguments.cases_through
            )
        case OperationName.DISMISS:
            return dismiss_document(arguments)
        case OperationName.RETRACT:
            return {"answer_seq": arguments.answer_seq, "reason": arguments.reason}
        case OperationName.REPORT_RELEASE:
            return _report_release_document(arguments)
        case OperationName.CHANGES:
            return _with_optional({}, since=arguments.since)
        case OperationName.SEND:
            return send_document(arguments, read_text_source)
        case OperationName.INBOX:
            return inbox_document(arguments)
        case OperationName.REPLY:
            return reply_document(arguments)
        case OperationName.CANCEL:
            return cancel_document(arguments)
        case OperationName.STANDING:
            return _with_optional(
                {"text": arguments.text},
                program=arguments.program,
                member=arguments.member,
            )
        case OperationName.WITHDRAW:
            return {"standing_id": arguments.standing_id, "reason": arguments.reason}
        case OperationName.SAID:
            return _with_optional(
                {}, number=arguments.number, session=arguments.session
            )
        case OperationName.SESSION:
            return {"session": arguments.session}
        case OperationName.NEEDS_YOU:
            return {}
        case OperationName.ACTIVITY:
            return activity_document(arguments)
        case OperationName.CARRY_ON:
            return carry_on_document(arguments)
        case OperationName.CARRY_STOP:
            return carry_stop_document(arguments)
        case OperationName.HANDLE_PAUSE:
            raise ValueError(f"{name.value} has no request document")


def run_invoked(name: OperationName, arguments: argparse.Namespace) -> int:
    """Run an in-process operation through ``wiring.invoke``; print its result.

    The result is JSON with ``-j``, else the text of its renderer.
    """
    result: OperationResult = invoke(
        name, _document_for(name, arguments), Path.cwd(), Door.CLI
    )
    if arguments.json:
        _print_json(result_document(result))
    else:
        removing = name is OperationName.RM
        sys.stdout.write(_text_of(result, arguments, removing=removing))
    if name is OperationName.STATUS:
        warn_stale_hooks()
        warn_unrecorded_said()
        warn_failed_reports()
    return EXIT_REJECTED if is_rejected(result) else EXIT_OK


def warn_stale_hooks() -> None:
    """Say on stderr when Amoeba's Claude Code hooks are missing or out of date."""
    path = claude_settings_path()
    try:
        stale = stale_events(path)
    except ClaudeSettingsError as error:
        # status still reports; the settings fault is the warning itself
        sys.stderr.write(f"warning: cannot check Amoeba's hooks: {error}\n")
        return
    if stale:
        sys.stderr.write(
            f"warning: Amoeba's {', '.join(stale)} hook missing or out of date in "
            f"{path}; run `amoeba init`\n"
        )


def warn_unrecorded_said() -> None:
    """Say on stderr when ``record-said`` failed lately: the hook prints nothing, so
    this is where its user learns that a message was not recorded."""
    _warn_of_failures(
        SAID_LOG_NAME, RECORD_SAID_COMMAND, "a message may not be recorded"
    )


def warn_failed_reports() -> None:
    """Say on stderr when ``report-turn`` failed lately. A ``no_session`` line is not a
    failure: it is the ordinary result in a session with no ``amoeba-mcp``."""
    _warn_of_failures(
        REPORT_LOG_NAME,
        REPORT_TURN_COMMAND,
        "a session may be shown in an earlier state",
        counts=lambda line: line.get(OUTCOME_KEY) == REPORT_FAILED,
    )


def _warn_of_failures(
    log_name: str,
    label: str,
    explanation: str,
    *,
    counts: Callable[[dict[str, Any]], bool] = lambda _line: True,
) -> None:
    """One stderr line for the lines a quiet hook logged lately that ``counts`` takes:
    how many, what they mean, the latest reason and where the log is."""
    since = datetime.now(UTC) - timedelta(hours=HOOK_WARN_HOURS)
    try:
        failures = [line for line in recent_lines(log_name, since) if counts(line)]
    except OSError as error:
        # status still reports; a log that cannot be read is the warning itself
        sys.stderr.write(f"warning: cannot check {label}'s log: {error}\n")
        return
    if failures:
        latest = " ".join(str(failures[-1].get(REASON_KEY)).split())
        sys.stderr.write(
            f"warning: {label} failed {len(failures)} time(s) in the last "
            f"{HOOK_WARN_HOURS} hours, so {explanation}; latest: "
            f"{latest}; see {logs_dir() / log_name}\n"
        )


def _text_of(
    result: OperationResult, arguments: argparse.Namespace, *, removing: bool
) -> str:
    """The text of a result; ``add`` and ``rm`` also read the default rules."""
    default_rules: tuple[str, ...] | None = ()
    if isinstance(result, SetUpResult):
        # A joined machine's config is not the one that applies (the hub's is), and it
        # may have none: the text says ``default`` alone there (261 walkthrough).
        default_rules = (
            None if joined() is not None else load_config().default_rules_paths
        )
    return render_result(
        result,
        now=datetime.now(UTC),
        default_rules=default_rules,
        home=user_home(),
        # Only some commands have these two options.
        program=getattr(arguments, "program", None),
        show_all=getattr(arguments, "all", False),
        removing=removing,
        paint=painter_for(sys.stdout, os.environ),
    )


def run_handle_pause(layout: StateLayout, run_id: str, *, as_json: bool) -> int:
    deps = default_deps(layout)
    directory = Path.cwd()
    # No config is read here: through the door the hub's settings come with
    # ``pause_begin``, and locally a step loads it only when it needs it (262 D5).
    result = handle_pause_in(
        layout, load_config, run_id, directory=directory, deps=deps
    )
    if as_json:
        _print_json(asdict(result))
    else:
        sys.stdout.write(render_handle_pause(result))
    # After the result is printed: a log failure cannot change what was reported.
    now = deps.clock()
    reason = result.skip_reason or result.waiting_reason
    entry = result_entry(run_id, directory, result.outcome, reason, result.detail, now)
    append_call(layout.calls_log_dir, entry, now)
    return EXIT_OK


def log_failed_call(layout: StateLayout, run_id: str, error: Exception) -> None:
    """The calls-log line of a ``handle_pause`` that ended in an exit-3 error."""
    now = datetime.now(UTC)
    entry = error_entry(run_id, Path.cwd(), error, now)
    append_call(layout.calls_log_dir, entry, now)
