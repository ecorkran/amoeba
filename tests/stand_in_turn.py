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
[--check unclear|fail|hang] [--worked] [--kill-after SECONDS]`` ends the agent's turn on
MESSAGE and runs ``amoeba stand-in`` as Claude Code does, with a ``claude`` on ``PATH``
that starts the look-ups' server it is given, makes the look-up of each ``--ask`` with
the arguments in JSON, and gives that reply, which cites them all, with TEXT as its
decision. With ``for_pm``, ``--needs``, ``--question`` and ``--recommend`` say what it
needs of the user, the question and what Amoeba recommends. ``already_done`` always says
that a release is done. With ``hang`` it makes the look-ups and never replies. As the
check it lists each ``--order``, with the words that allow it as copied from SOURCE,
such as ``said 1`` or ``rule CLAUDE.md``, and names the one of ``--stopped`` as a stop;
with ``--check`` it cannot tell what is ordered, fails or never replies. When the hook
sends the turn back, its feedback is added to the transcript.

Both print what the command printed and its exit code, and ``end`` also how many times
the model was asked. Everything kept is in ``.stand-in-turn/`` of the working directory.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Final
from uuid import NAMESPACE_URL, uuid4, uuid5

from live_environment import process_environment
from looking_claude import Script, write_looking_claude
from operations.check_support import check_reply, listed
from process_containment import contained_popen
from transcript_entries import (
    TOOL_RESULT,
    TOOL_USE,
    agent,
    hook_feedback,
    pm_prompt,
    transcript_lines,
)

from amoeba.cli.record_said_command import RECORD_SAID_COMMAND
from amoeba.cli.stand_in_command import STAND_IN_COMMAND
from amoeba.operations.already_done import Done
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.pm_requests import transcript_newest_first
from amoeba.operations.stand_in import Verdict
from amoeba.operations.turn_decisions import turn_decisions
from amoeba.store.case_values import CaseNeeds

KEPT_IN: Final = ".stand-in-turn"
HOME_VARIABLE: Final = "AMOEBA_HOME"
#: A line for each time the fixture ``claude`` was run.
ASKED_FILE: Final = "asked.log"

#: A look-up's name and arguments.
type Ask = tuple[str, dict[str, Any]]


class Reply(StrEnum):
    """What the fixture ``claude`` does."""

    SETTLED = "settled"
    ALREADY_DONE = "already_done"
    FOR_PM = "for_pm"
    FAIL = "fail"
    HANG = "hang"


_VERDICTS: Final = {
    Reply.SETTLED: (Verdict.SETTLED, "Run the review."),
    Reply.ALREADY_DONE: (Verdict.ALREADY_DONE, "That version is released."),
    Reply.FOR_PM: (Verdict.FOR_PM, "Nothing of his settles this choice."),
}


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

    def add(self, *entries: dict[str, Any]) -> None:
        with self.transcript.open("a", encoding="utf-8") as transcript:
            transcript.writelines(f"{line}\n" for line in transcript_lines(*entries))


class Check(StrEnum):
    """What the fixture ``claude`` does as the check, but list the orders."""

    UNCLEAR = "unclear"
    FAIL = "fail"
    HANG = "hang"


def _script(given: argparse.Namespace) -> Script:
    """What the fixture ``claude`` does."""
    reply: Reply = given.reply
    if reply not in _VERDICTS:
        return Script(given.ask, hangs=reply is Reply.HANG)
    verdict, usual = _VERDICTS[reply]
    text = given.text or usual
    said = {"verdict": verdict, "text": text, "standing": given.standing, "said": None}
    if reply is Reply.ALREADY_DONE:
        said["done"] = Done.RELEASE
    if reply is Reply.FOR_PM:
        said["needs"] = given.needs
        said["question"] = given.question
        said["recommendation"] = given.recommend
    unclear = given.check is Check.UNCLEAR
    checks = check_reply(
        *given.order,
        clear=not unclear,
        why="it does not say which one it means" if unclear else None,
        stopped_by=given.stopped,
    )
    return Script(
        given.ask,
        said,
        checks=None if given.check is Check.FAIL else checks,
        check_hangs=given.check is Check.HANG,
        rewrites=text,
    )


def _order(given: str) -> dict[str, Any]:
    """``ACTION``, ``ACTION:SOURCE`` or ``ACTION:SOURCE:WORDS`` as the check lists
    it."""
    action, source, words = (*given.split(":", 2), None, None)[:3]
    return listed(GuardedAction(action), source, words)


def _ask(given: str) -> Ask:
    """``NAME`` or ``NAME:JSON`` as a look-up and its arguments."""
    name, _, arguments = given.partition(":")
    return name, json.loads(arguments or "{}")


def _times_asked(kept: Path) -> int:
    asked = kept / ASKED_FILE
    return len(asked.read_text("utf-8").splitlines()) if asked.exists() else 0


def _run(
    arguments: list[str],
    *,
    first_on_path: Path | None = None,
    stdin: str = "",
    kill_after: float | None = None,
) -> str:
    """Run ``amoeba`` and print what it printed; its standard output. Past
    ``kill_after`` seconds its process group is killed."""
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
        process_group=None if kill_after is None else 0,
    )
    try:
        out, err = process.communicate(stdin, timeout=kill_after)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        out, err = process.communicate()
    for name, text in (("stdout", out), ("stderr", err)):
        if text:
            print(f"{name}: {text.rstrip()}")  # noqa: T201 - this script's output
    print(f"exit {process.returncode}")  # noqa: T201
    return out


def say(session: Session, text: str) -> None:
    session.add(pm_prompt(text, str(uuid4()), datetime.now(UTC)))
    _run(
        [
            RECORD_SAID_COMMAND,
            f"--session={session.id}",
            f"--transcript={session.transcript}",
            f"--directory={Path.cwd()}",
        ]
    )


def end(
    session: Session,
    message: str,
    script: Script,
    *,
    worked: bool,
    kill_after: float | None,
) -> None:
    if worked:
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
            session.kept / "bin", session.kept / ASKED_FILE, script
        ),
        stdin=json.dumps(hook_input),
        kill_after=kill_after,
    )
    print(f"model asked: {_times_asked(session.kept) - before}")  # noqa: T201
    if out:
        session.add(hook_feedback(json.loads(out)["reason"]))


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    forms = parser.add_subparsers(dest="form", required=True)
    saying = forms.add_parser(say.__name__)
    saying.add_argument("session")
    saying.add_argument("text")
    ending = forms.add_parser(end.__name__)
    ending.add_argument("session")
    ending.add_argument("message")
    # A turn that should not be judged needs no reply: one that is anyway fails.
    ending.add_argument("--reply", type=Reply, choices=list(Reply), default=Reply.FAIL)
    ending.add_argument("--ask", type=_ask, action="append", default=[])
    ending.add_argument("--text")
    ending.add_argument("--needs", type=CaseNeeds, choices=list(CaseNeeds))
    ending.add_argument("--question")
    ending.add_argument("--recommend")
    ending.add_argument("--standing", type=int)
    ending.add_argument("--order", type=_order, action="append", default=[])
    ending.add_argument("--stopped")
    ending.add_argument("--check", type=Check, choices=list(Check))
    ending.add_argument("--worked", action="store_true")
    ending.add_argument("--kill-after", type=float)
    return parser.parse_args()


def main() -> None:
    given = _arguments()
    if not os.environ.get(HOME_VARIABLE):
        sys.exit(
            f"{HOME_VARIABLE} is not set: name a throwaway home, never the real one"
        )
    kept = Path.cwd() / KEPT_IN
    kept.mkdir(exist_ok=True)
    session = Session(given.session, kept)
    if given.form == say.__name__:
        say(session, given.text)
        return
    end(
        session,
        given.message,
        _script(given),
        worked=given.worked,
        kill_after=given.kill_after,
    )


if __name__ == "__main__":
    main()
