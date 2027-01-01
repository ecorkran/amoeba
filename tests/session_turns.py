"""The turns of a Claude Code session that is played by a script, for
``stand_in_turn.py`` and ``carrying_session.py`` (slices 320 and 325): its transcript,
and the hooks that ``amoeba`` is for it. Nothing here prints."""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final
from uuid import NAMESPACE_URL, uuid4, uuid5

from live_environment import process_environment
from looking_claude import Script, write_looking_claude
from process_containment import contained_popen
from transcript_entries import (
    TOOL_RESULT,
    TOOL_USE,
    agent,
    hook_feedback,
    pm_prompt,
    transcript_lines,
)
from turn_end_options import TurnEnd

from amoeba.cli.record_said_command import RECORD_SAID_COMMAND
from amoeba.cli.stand_in_command import STAND_IN_COMMAND
from amoeba.operations.mandate_texts import STEP_PREFIX
from amoeba.operations.pm_requests import transcript_newest_first
from amoeba.operations.turn_decisions import turn_decisions

KEPT_IN: Final = ".stand-in-turn"
HOME_VARIABLE: Final = "AMOEBA_HOME"
#: A line for each time the fixture ``claude`` was run.
ASKED_FILE: Final = "asked.log"
#: How often a hook that may be stopped looks whether it was.
STOP_CHECK_SECONDS: Final = 0.2
#: Where a step says what to run.
_STEP: Final = re.compile(
    r"Start it now in `(?P<directory>.+?)`: `(?P<command>.+?)`\. Then", re.DOTALL
)


@dataclass(frozen=True)
class Session:
    """One session's name and the directory all of them are kept in."""

    name: str
    kept: Path

    @property
    def id(self) -> str:
        return str(uuid5(NAMESPACE_URL, self.name))

    @property
    def transcript(self) -> Path:
        return self.kept / f"{self.name}.jsonl"

    @classmethod
    def here(cls, name: str) -> Session:
        """The one of the working directory. Ends the script when no home is named."""
        if not os.environ.get(HOME_VARIABLE):
            sys.exit(
                f"{HOME_VARIABLE} is not set: name a throwaway home, never the real one"
            )
        kept = Path.cwd() / KEPT_IN
        kept.mkdir(exist_ok=True)
        return cls(name, kept)

    def add(self, *entries: dict[str, Any]) -> None:
        with self.transcript.open("a", encoding="utf-8") as transcript:
            transcript.writelines(f"{line}\n" for line in transcript_lines(*entries))


@dataclass(frozen=True)
class Ran:
    """What ``amoeba`` printed, its exit code, and how many times the fixture ``claude``
    was run by it."""

    out: str
    err: str
    code: int
    asked: int


def _times_asked(kept: Path) -> int:
    asked = kept / ASKED_FILE
    return len(asked.read_text("utf-8").splitlines()) if asked.exists() else 0


def run_amoeba(  # noqa: PLR0913 - what a run may differ in
    session: Session,
    arguments: list[str],
    *,
    script: Script | None = None,
    stdin: str = "",
    kill_after: float | None = None,
    stopped: threading.Event | None = None,
) -> Ran:
    """Run ``amoeba``, with a ``claude`` that does what ``script`` says. Past
    ``kill_after`` seconds, or once ``stopped`` is set, its process group is killed."""
    environment = process_environment(
        os.environ, **{HOME_VARIABLE: os.environ[HOME_VARIABLE]}
    )
    before = _times_asked(session.kept)
    if script is not None:
        programs = write_looking_claude(
            session.kept / "bin", session.kept / ASKED_FILE, script
        )
        environment["PATH"] = f"{programs}{os.pathsep}{environment['PATH']}"
    process = contained_popen(
        [str(Path(sys.executable).parent / "amoeba"), *arguments],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
        # A group of its own, so that killing it does not kill this script.
        process_group=None if kill_after is None and stopped is None else 0,
    )
    try:
        out, err = _communicate(process, stdin, kill_after, stopped)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        out, err = process.communicate()
    return Ran(out, err, process.returncode, _times_asked(session.kept) - before)


def _communicate(
    process: subprocess.Popen[str],
    stdin: str,
    kill_after: float | None,
    stopped: threading.Event | None,
) -> tuple[str, str]:
    """What the process printed, once it has ended.

    Raises:
        subprocess.TimeoutExpired: ``kill_after`` seconds are over, or ``stopped`` is
            set, and it is still running.
    """
    if stopped is None:
        return process.communicate(stdin, timeout=kill_after)
    ends = None if kill_after is None else time.monotonic() + kill_after
    given: str | None = stdin
    while True:
        try:
            return process.communicate(given, timeout=STOP_CHECK_SECONDS)
        except subprocess.TimeoutExpired:
            if stopped.is_set() or (ends is not None and time.monotonic() > ends):
                raise
            # Asked again it goes on where it was, and takes no input a second time.
            given = None


def say_in(session: Session, text: str, stopped: threading.Event | None = None) -> Ran:
    """The user types ``text``, and it is recorded."""
    session.add(pm_prompt(text, str(uuid4()), datetime.now(UTC)))
    return run_amoeba(
        session,
        [
            RECORD_SAID_COMMAND,
            f"--session={session.id}",
            f"--transcript={session.transcript}",
            f"--directory={Path.cwd()}",
        ],
        stopped=stopped,
    )


def end_turn(
    session: Session,
    message: str,
    how: TurnEnd,
    stopped: threading.Event | None = None,
) -> tuple[Ran, str | None]:
    """The agent's turn ends on ``message``: what the hook printed, and what the agent
    is told when that sends the turn back, which goes into the transcript."""
    if how.worked:
        session.add(TOOL_USE, TOOL_RESULT)
    session.add(agent({"type": "text", "text": message}))
    turn = turn_decisions(transcript_newest_first(session.transcript))
    hook_input = {
        "session_id": session.id,
        "transcript_path": str(session.transcript),
        "cwd": str(Path.cwd()),
        "hook_event_name": "Stop",
        "stop_hook_active": bool(turn.texts) or turn.after_step,
        "last_assistant_message": message,
    }
    ran = run_amoeba(
        session,
        [STAND_IN_COMMAND],
        script=how.script,
        stdin=json.dumps(hook_input),
        kill_after=how.kill_after,
        stopped=stopped,
    )
    if not ran.out:
        return ran, None
    reason: str = json.loads(ran.out)["reason"]
    session.add(hook_feedback(reason))
    return ran, reason


def told_to_run(reason: str) -> str:
    """The shell line that a step tells the session to run: its directory and its
    command, as they are written there.

    Raises:
        ValueError: ``reason`` is no step.
    """
    found = _STEP.search(reason)
    if found is None or not reason.startswith(STEP_PREFIX):
        raise ValueError(f"this is no step: {reason}")
    return f"cd {found['directory']} && {found['command']}"
