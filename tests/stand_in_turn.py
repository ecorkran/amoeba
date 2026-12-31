"""Stands in for a Claude Code session at the end of its turns (slice 320, the
Verification Walkthrough). Run as a script, with ``AMOEBA_HOME`` set to a throwaway
home; no model is called.

``stand_in_turn.py say SESSION TEXT`` adds a message of the user's to the session's
transcript and runs the child of ``amoeba record-said`` for it to its end, about ten
seconds.

``stand_in_turn.py end SESSION MESSAGE
[--reply settled|already_done|for_pm|fail|hang] [--text TEXT] [--ask NAME[:JSON]]...
[--needs decision|release|by_hand|nothing] [--question TEXT] [--recommend TEXT]
[--standing N] [--order ACTION[:SOURCE[:WORDS]]]... [--stopped SOURCE]
[--check unclear|fail|hang] [--reads go_on|hold|neither|fail|hang] [--worked]
[--kill-after SECONDS]`` ends the agent's turn on
MESSAGE and runs ``amoeba stand-in`` as Claude Code does, with a ``claude`` on ``PATH``
that starts the look-ups' server it is given, makes the look-up of each ``--ask`` with
the arguments in JSON, and gives that reply, which cites them all, with TEXT as its
decision. With ``for_pm``, ``--needs``, ``--question`` and ``--recommend`` say what it
needs of the user, the question and what Amoeba recommends. ``already_done`` always says
that a release is done. With ``hang`` it makes the look-ups and never replies. As the
check it lists each ``--order``, with the words that allow it as copied from SOURCE,
such as ``said 1`` or ``rule CLAUDE.md``, and names the one of ``--stopped`` as a stop;
with ``--check`` it cannot tell what is ordered, fails or never replies. ``--reads`` is
what it reads the user's new words as in a session that carries on. When the hook
sends the turn back, its feedback is added to the transcript.

``stand_in_turn.py carry SESSION ARGUMENT... [--reads-order slices|phases]
[--reads-through design|tasks|build] [--reads-last N]
[--reads-stop WORDS[:SLICE[:PHASE]]]... [--reads-nothing]`` runs ``amoeba carry-on``
with every ARGUMENT, as the session's agent does, with a ``claude`` that reads the
user's order so; with ``--reads-nothing`` it finds none. SESSION only says where the
``claude`` is kept: the records say whose words they are.

All print what the command printed and its exit code, and ``end`` and ``carry`` also how
many times the model was asked. Everything kept is in ``.stand-in-turn/`` of the working
directory.

``browser/session_client.py`` ends a turn of its session with the same options.
"""

from __future__ import annotations

import argparse
import json
import os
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
from turn_end_options import (
    TurnEnd,
    add_carry_options,
    add_end_options,
    carry_script,
)

from amoeba.cli.record_said_command import RECORD_SAID_COMMAND
from amoeba.cli.stand_in_command import STAND_IN_COMMAND
from amoeba.operations.pm_requests import transcript_newest_first
from amoeba.operations.turn_decisions import turn_decisions

KEPT_IN: Final = ".stand-in-turn"
HOME_VARIABLE: Final = "AMOEBA_HOME"
#: The command that ``carry`` runs.
CARRY_ON_COMMAND: Final = "carry-on"
#: A line for each time the fixture ``claude`` was run.
ASKED_FILE: Final = "asked.log"
#: How often a hook that may be stopped looks whether it was.
STOP_CHECK_SECONDS: Final = 0.2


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


def _times_asked(kept: Path) -> int:
    asked = kept / ASKED_FILE
    return len(asked.read_text("utf-8").splitlines()) if asked.exists() else 0


def _run(
    arguments: list[str],
    *,
    first_on_path: Path | None = None,
    stdin: str = "",
    kill_after: float | None = None,
    stopped: threading.Event | None = None,
) -> str:
    """Run ``amoeba`` and print what it printed; its standard output. Past
    ``kill_after`` seconds, or once ``stopped`` is set, its process group is killed."""
    environment = process_environment(
        os.environ, **{HOME_VARIABLE: os.environ[HOME_VARIABLE]}
    )
    if first_on_path is not None:
        environment["PATH"] = f"{first_on_path}{os.pathsep}{environment['PATH']}"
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
    for name, text in (("stdout", out), ("stderr", err)):
        if text:
            print(f"{name}: {text.rstrip()}")  # noqa: T201 - this script's output
    print(f"exit {process.returncode}")  # noqa: T201
    return out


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


def say(session: Session, text: str, stopped: threading.Event | None = None) -> None:
    session.add(pm_prompt(text, str(uuid4()), datetime.now(UTC)))
    _run(
        [
            RECORD_SAID_COMMAND,
            f"--session={session.id}",
            f"--transcript={session.transcript}",
            f"--directory={Path.cwd()}",
        ],
        stopped=stopped,
    )


def end(
    session: Session,
    message: str,
    how: TurnEnd,
    stopped: threading.Event | None = None,
) -> None:
    if how.worked:
        session.add(TOOL_USE, TOOL_RESULT)
    session.add(agent({"type": "text", "text": message}))
    decided = turn_decisions(transcript_newest_first(session.transcript)).texts
    hook_input = {
        "session_id": session.id,
        "transcript_path": str(session.transcript),
        "cwd": str(Path.cwd()),
        "hook_event_name": "Stop",
        "stop_hook_active": bool(decided),
        "last_assistant_message": message,
    }
    before = _times_asked(session.kept)
    out = _run(
        [STAND_IN_COMMAND],
        first_on_path=write_looking_claude(
            session.kept / "bin", session.kept / ASKED_FILE, how.script
        ),
        stdin=json.dumps(hook_input),
        kill_after=how.kill_after,
        stopped=stopped,
    )
    print(f"model asked: {_times_asked(session.kept) - before}")  # noqa: T201
    if out:
        session.add(hook_feedback(json.loads(out)["reason"]))


def carry(session: Session, arguments: list[str], script: Script) -> None:
    before = _times_asked(session.kept)
    _run(
        [CARRY_ON_COMMAND, *arguments],
        first_on_path=write_looking_claude(
            session.kept / "bin", session.kept / ASKED_FILE, script
        ),
    )
    print(f"model asked: {_times_asked(session.kept) - before}")  # noqa: T201


def _arguments() -> tuple[argparse.Namespace, list[str]]:
    """The options of this script, and for ``carry`` the arguments that are not."""
    parser = argparse.ArgumentParser(description=__doc__)
    forms = parser.add_subparsers(dest="form", required=True)
    saying = forms.add_parser(say.__name__)
    saying.add_argument("session")
    saying.add_argument("text")
    ending = forms.add_parser(end.__name__)
    ending.add_argument("session")
    ending.add_argument("message")
    add_end_options(ending)
    carrying = forms.add_parser(carry.__name__)
    carrying.add_argument("session")
    add_carry_options(carrying)
    given, others = parser.parse_known_args()
    if others and given.form != carry.__name__:
        parser.error(f"unrecognized arguments: {' '.join(others)}")
    return given, others


def main() -> None:
    given, others = _arguments()
    session = Session.here(given.session)
    if given.form == say.__name__:
        say(session, given.text)
        return
    if given.form == carry.__name__:
        carry(session, others, carry_script(given))
        return
    end(session, given.message, TurnEnd.of(given))


if __name__ == "__main__":
    main()
