"""``amoeba stand-in``: the Claude Code ``Stop`` hook's command line.

Claude Code runs it at the end of every agent turn, with the hook's JSON on stdin. When
the closing message hands the user something their rules settle, it writes the start
gate's marker for the session (slice 268, D1), then prints a ``block`` decision whose
reason is the stand-in's instruction, and the agent keeps working. Otherwise it prints
nothing and the turn ends. Every judgement is a line in
``<logs>/stand-in/<day>.jsonl``.

A failure (no model, a timeout, an unreadable reply, a marker that cannot be written)
is one line on stderr and exit 1, which Claude Code shows without stopping the session;
the turn ends as it would have.
CLI-only: no ``OperationName``, no tool, no ``-j``.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.config.home import (
    AmoebaHomeError,
    claude_home,
    logs_dir,
    state_home,
    user_home,
)
from amoeba.operations.list_registry import StandingView
from amoeba.operations.names import OperationName
from amoeba.operations.pm_requests import (
    agent_words_before_last_request,
    last_agent_words,
    last_pm_entry_id,
    recent_pm_requests,
    transcript_newest_first,
)
from amoeba.operations.stand_in import (
    CHILD_ENV_VAR,
    PM_REQUESTS_SHOWN,
    Judgement,
    Verdict,
    VerdictError,
    build_prompt,
    hands_off,
    read_verdict,
    reason_for,
)
from amoeba.operations.start_marker import MarkerError, write_marker
from amoeba.operations.status_models import StatusResult
from amoeba.store.vocabulary import Door
from amoeba.wire.times import TICK_TIMES
from amoeba.wiring import OPERATIONAL_ERRORS, invoke
from amoeba.wiring_results import is_rejected

logger = logging.getLogger(__name__)

STAND_IN_COMMAND: Final = "stand-in"

#: The model the stand-in asks, and the longest it waits for the reply. The hook's
#: own timeout in settings.json must be above this.
JUDGE_MODEL: Final = "sonnet"
JUDGE_TIMEOUT_SECONDS: Final = 90

#: Judgement log day files older than this are deleted at each write.
LOG_KEEP_DAYS: Final = 30
LOG_DIR_NAME: Final = "stand-in"

RULE_FILE_NAMES: Final = ("CLAUDE.md", "AGENTS.md")
EXIT_OK: Final = 0
EXIT_FAILED: Final = 1


class StandInError(Exception):
    """The judgement could not be made; the turn ends as it would have."""


def register_stand_in(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        STAND_IN_COMMAND,
        "internal: the end-of-turn hook that settles what agents hand the PM",
        listed=False,
    )
    parser.set_defaults(cli_only=STAND_IN_COMMAND)
    return parser


def _transcript_path(hook_input: dict[str, Any]) -> Path | None:
    """The session transcript the hook names, or ``None`` when it names none."""
    transcript_path = hook_input.get("transcript_path")
    return Path(transcript_path) if isinstance(transcript_path, str) else None


def closing_message(hook_input: dict[str, Any]) -> str:
    """The agent's closing message, from the hook's field or its transcript."""
    direct = hook_input.get("last_assistant_message")
    if isinstance(direct, str) and direct.strip():
        return direct
    path = _transcript_path(hook_input)
    if path is None:
        raise StandInError("the hook gave no closing message and no transcript path")
    return last_agent_words(transcript_newest_first(path)) or ""


def _read_if_file(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def gather_rules(cwd: Path) -> str:
    """The global CLAUDE.md, then every rules file from ``cwd`` up to the home."""
    home = user_home()
    parts: list[str] = []
    global_rules = _read_if_file(claude_home() / "CLAUDE.md")
    if global_rules:
        parts.append(f"--- {claude_home() / 'CLAUDE.md'} ---\n{global_rules}")
    for directory in (cwd, *cwd.parents):
        for name in RULE_FILE_NAMES:
            text = _read_if_file(directory / name)
            if text:
                parts.append(f"--- {directory / name} ---\n{text}")
        if directory == home:
            break
    return "\n\n".join(parts)


def gather_memory(cwd: Path) -> str:
    """The session's auto-memory files for this working directory."""
    slug = str(cwd).replace("/", "-")
    memory_dir = claude_home() / "projects" / slug / "memory"
    if not memory_dir.is_dir():
        return ""
    files = sorted(memory_dir.glob("*.md"), key=lambda path: path.name != "MEMORY.md")
    return "\n\n".join(
        f"--- {path.name} ---\n{path.read_text('utf-8')}" for path in files
    )


def gather_standing(cwd: Path) -> str:
    """The PM's active standing answers, or a line saying why none could be read.

    Read through ``wiring.invoke`` as ``amoeba list standing`` is, so a joined machine
    reads the hub's and any other machine its own store, with one try and no retry
    (``TICK_TIMES``): a hook must not wait on a hub that is down (264 D7).
    """
    try:
        result = invoke(
            OperationName.LIST,
            {"subject": "standing"},
            cwd,
            Door.CLI,
            after_step=False,
            door_times=TICK_TIMES,
        )
    except AmoebaHomeError:
        raise  # no home, no log and no store: fail before the model is asked
    except OPERATIONAL_ERRORS as error:
        logger.exception("stand-in could not read standing answers")
        return f"(the standing answers could not be read: {error})"
    if isinstance(result, StandingView):
        return "\n".join(f"- [{row.reach.value}] {row.text}" for row in result.standing)
    # A rejection, or a result of another kind: both are the line, never a raise, so
    # the hook is not cut off from the model by what `list` answered.
    if isinstance(result, StatusResult) and is_rejected(result):
        problems = "; ".join(result.problems)
    else:
        problems = f"list standing gave a {type(result).__name__}"
    logger.error("stand-in could not read standing answers: %s", problems)
    return f"(the standing answers could not be read: {problems})"


def ask_model(prompt: str) -> Judgement:
    """One tool-less model call in an empty directory; its verdict.

    Raises:
        StandInError: The call failed, timed out, or gave no readable verdict.
    """
    environment = {**os.environ, CHILD_ENV_VAR: "1"}
    argv = [
        "claude",
        "-p",
        "--model",
        JUDGE_MODEL,
        "--tools",
        "",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--output-format",
        "text",
    ]
    with tempfile.TemporaryDirectory() as empty:
        try:
            completed = subprocess.run(  # noqa: S603 - fixed argv, prompt on stdin
                argv,
                input=prompt,
                capture_output=True,
                text=True,
                cwd=empty,
                env=environment,
                timeout=JUDGE_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise StandInError(f"the model call failed: {error}") from error
    if completed.returncode != 0:
        raise StandInError(
            f"the model call exited {completed.returncode}: {completed.stderr[-500:]}"
        )
    try:
        return read_verdict(completed.stdout)
    except VerdictError as error:
        raise StandInError(str(error)) from error


def write_log(record: dict[str, Any]) -> None:
    """Append one judgement line, and delete day files past the keep time."""
    directory = logs_dir() / LOG_DIR_NAME
    directory.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC)
    with (directory / f"{now:%Y-%m-%d}.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps({"at": now.isoformat(), **record}) + "\n")
    cutoff = f"{now - timedelta(days=LOG_KEEP_DAYS):%Y-%m-%d}.jsonl"
    for old in directory.glob("*.jsonl"):
        if old.name < cutoff:
            old.unlink(missing_ok=True)


def judge(hook_input: dict[str, Any]) -> Judgement | None:
    """The judgement for one turn's end, or ``None`` when there is nothing to judge."""
    if hook_input.get("stop_hook_active"):
        return None  # one stand-in decision per stop: the agent's next end goes through
    path = _transcript_path(hook_input)
    newest_first = [] if path is None else transcript_newest_first(path)
    message = closing_message(hook_input)
    if not hands_off(message):
        return None
    requests = recent_pm_requests(newest_first, PM_REQUESTS_SHOWN)
    if not requests:
        return None  # the PM asked this session for nothing: nothing of his to settle
    cwd = Path(str(hook_input.get("cwd") or Path.cwd()))
    prompt = build_prompt(
        requests=requests,
        answered=agent_words_before_last_request(newest_first),
        message=message,
        rules=gather_rules(cwd),
        memory=gather_memory(cwd),
        standing=gather_standing(cwd),
        cwd=str(cwd),
    )
    judgement = ask_model(prompt)
    write_log(
        {
            "cwd": str(cwd),
            "session": hook_input.get("session_id"),
            "verdict": judgement.verdict.value,
            "text": judgement.text,
            "request": requests[-1][:2000],
            "message": message[:2000],
        }
    )
    return judgement


def _mark_continued_turn(hook_input: dict[str, Any]) -> None:
    """Write the start gate's marker for the session whose turn is being kept going.

    The transcript is read now, after the model has replied, and its newest message of
    the user's is the marker's baseline. A message already in it, one sent while the
    model judged included, does not end the marker; one written to it later does.

    Raises:
        StandInError: No transcript path, or no newest message of the user's with an
            id in it.
        MarkerError: The hook gave no usable session id.
        OSError: The transcript could not be read, or the marker written.
    """
    path = _transcript_path(hook_input)
    entry_id = None if path is None else last_pm_entry_id(path)
    if entry_id is None:
        raise StandInError(
            "no message of the user's with an id to mark the start gate with"
        )
    write_marker(state_home(), hook_input.get("session_id"), entry_id)


def run_stand_in() -> int:
    """Read the hook's input, judge, print the decision; the process exit code."""
    if os.environ.get(CHILD_ENV_VAR):
        return EXIT_OK  # the judge's own session ending: never judged
    try:
        hook_input = json.loads(sys.stdin.read())
        judgement = judge(hook_input)
        if judgement is None or judgement.verdict is not Verdict.SETTLED:
            return EXIT_OK
        _mark_continued_turn(hook_input)  # before the block: no ungated continuing
    except (
        StandInError,
        MarkerError,
        AmoebaHomeError,
        PackageNotFoundError,  # no install record to choose the default home by
        OSError,
        json.JSONDecodeError,
    ) as error:
        # The process boundary: report once, and let the turn end as it would have.
        sys.stderr.write(f"amoeba stand-in: {error}\n")
        return EXIT_FAILED
    decision = {"decision": "block", "reason": reason_for(judgement.text)}
    sys.stdout.write(json.dumps(decision))
    return EXIT_OK
