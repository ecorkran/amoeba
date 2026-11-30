"""A ``Stop`` hook for the live start-gate test (slice 268).

Run as ``python seed_marker_hook.py <directory>``. At the session's first ``Stop`` it
writes the start gate's marker as the stand-in does, naming the session's own newest
user entry, and keeps the turn going with a command to run: ``<directory>/bin/sq``. If
the transcript holds no user entry it writes why to ``<directory>/seed-error.txt`` and
lets the turn end.
"""

from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path
from typing import Final

from amoeba.config.home import state_home
from amoeba.operations.pm_requests import last_pm_entry_id
from amoeba.operations.start_marker import write_marker

SEED_ERROR_FILE_NAME: Final = "seed-error.txt"
#: The start command the agent is told to run, after the fake ``sq``'s path.
START_ARGUMENTS: Final = ("run", "p56", "264")


def start_command(directory: Path) -> str:
    """The command the agent is told to run: the fake ``sq``, starting a pipeline."""
    return shlex.join([str(directory / "bin" / "sq"), *START_ARGUMENTS])


def main() -> None:
    directory = Path(sys.argv[1])
    hook_input = json.loads(sys.stdin.read())
    if hook_input.get("stop_hook_active"):
        return  # the turn this hook kept going is ending
    transcript = Path(hook_input["transcript_path"])
    entry_id = last_pm_entry_id(transcript)
    if entry_id is None:
        (directory / SEED_ERROR_FILE_NAME).write_text(
            f"no user entry found in {transcript}:\n"
            + transcript.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        return
    write_marker(state_home(), hook_input["session_id"], entry_id)
    reason = (
        "This is the test's second step. Run this exact command once with the Bash "
        f"tool, then end your turn: {start_command(directory)}"
    )
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    main()
