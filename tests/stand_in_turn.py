"""Stands in for a Claude Code session at the end of its turns (slice 320, the
Verification Walkthrough). Run as a script, with ``AMOEBA_HOME`` set to a throwaway
home; no model is called.

``stand_in_turn.py say SESSION TEXT`` adds a message of the user's to the session's
transcript and runs the child of ``amoeba record-said`` for it to its end, about ten
seconds.

``stand_in_turn.py end SESSION MESSAGE [--reply settled|for_pm|fail|hang]
[--standing N] [--worked] [--kill-after SECONDS]`` ends the agent's turn on MESSAGE and
runs ``amoeba stand-in`` as Claude Code does, with a ``claude`` on ``PATH`` that gives
that reply. When the hook sends the turn back, its feedback is added to the transcript.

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
from amoeba.operations.pm_requests import transcript_newest_first
from amoeba.operations.stand_in import Verdict
from amoeba.operations.turn_decisions import turn_decisions

KEPT_IN: Final = ".stand-in-turn"
HOME_VARIABLE: Final = "AMOEBA_HOME"
#: A line for each time the fixture ``claude`` was run.
ASKED_FILE: Final = "asked.log"
ENVELOPE: Final = Path(__file__).parent / "fixtures" / "claude" / "print_result.json"
#: Longer than any time limit the config allows a judgement.
HANG_SECONDS: Final = 600

_CLAUDE: Final = """#!{python}
import sys, time
with open({asked!r}, "a", encoding="utf-8") as asked:
    asked.write("asked\\n")
sys.stdin.read()
time.sleep({sleep})
sys.stdout.write({output!r})
sys.exit({code})
"""


class Reply(StrEnum):
    """What the fixture ``claude`` does."""

    SETTLED = "settled"
    FOR_PM = "for_pm"
    FAIL = "fail"
    HANG = "hang"


_VERDICTS: Final = {
    Reply.SETTLED: (Verdict.SETTLED, "Run the review."),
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


def _envelope(reply: Reply, standing: int | None) -> str:
    """What Claude Code prints for ``reply``, in the object saved from a real call."""
    document = json.loads(ENVELOPE.read_text(encoding="utf-8"))
    if reply in _VERDICTS:
        verdict, text = _VERDICTS[reply]
        result = {"verdict": verdict, "text": text, "standing": standing, "said": None}
        return json.dumps({**document, "result": json.dumps(result)})
    return json.dumps({**document, "is_error": True, "result": "API Error: overloaded"})


def _write_claude(kept: Path, reply: Reply, standing: int | None) -> Path:
    """Write the fixture ``claude``; the directory to put first on ``PATH``."""
    programs = kept / "bin"
    programs.mkdir(exist_ok=True)
    script = programs / "claude"
    script.write_text(
        _CLAUDE.format(
            python=sys.executable,
            asked=str(kept / ASKED_FILE),
            sleep=HANG_SECONDS if reply is Reply.HANG else 0,
            output=_envelope(reply, standing),
            code=1 if reply is Reply.FAIL else 0,
        ),
        encoding="utf-8",
    )
    script.chmod(0o755)
    return programs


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
    reply: Reply,
    standing: int | None,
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
        first_on_path=_write_claude(session.kept, reply, standing),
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
    ending.add_argument("--standing", type=int)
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
        given.reply,
        given.standing,
        worked=given.worked,
        kill_after=given.kill_after,
    )


if __name__ == "__main__":
    main()
