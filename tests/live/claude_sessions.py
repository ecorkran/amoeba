"""What the live tiers share about real Claude Code sessions: the files one leaves under
the Claude Code home, this build's hooks in a fixture checkout, and the reports those
hooks made (slices 271, 381)."""

from __future__ import annotations

import json
import shutil
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any, Final, NamedTuple

from amoeba.cli.claude_hooks import HOOK_BIN, WANTED_ENTRIES
from amoeba.cli.report_turn_command import REPORT_LOG_NAME
from amoeba.config.home import LOGS_DIR_NAME
from live.pause.harness import AMOEBA

#: Where Claude Code keeps each project's transcripts.
TRANSCRIPTS_ROOT: Final = Path.home() / ".claude" / "projects"
#: The other places under the Claude Code home a session may make a folder named by
#: its id.
SESSION_FOLDERS: Final = tuple(
    Path.home() / ".claude" / name for name in ("session-env", "tasks", "file-history")
)
POLL_SECONDS: Final = 0.5


def transcripts_of(session_id: str) -> list[Path]:
    return list(TRANSCRIPTS_ROOT.glob(f"*/{session_id}.jsonl"))


def remove_session_files(session_id: str) -> None:
    """Remove what the ended session ``session_id`` left under the Claude Code home:
    its transcript, found by its id, and the project folder that held it once no other
    session's transcript is there."""
    for transcript in transcripts_of(session_id):
        folder = transcript.parent
        # A fixture checkout's folder only: its name is made of the checkout's path.
        assert "pytest-of-" in folder.name, f"not a fixture's folder: {folder}"
        transcript.unlink()
        if not any(folder.glob("*.jsonl")):
            shutil.rmtree(folder)
    for parent in SESSION_FOLDERS:
        # A session makes only some of these.
        if (parent / session_id).is_dir():
            shutil.rmtree(parent / session_id)


def install_hooks(checkout: Path) -> Path:
    """Every hook ``amoeba init`` writes, running this build, in ``checkout``'s project
    settings; the settings file."""
    text = json.dumps(WANTED_ENTRIES)
    installed = json.dumps(f"{HOOK_BIN}/amoeba")[1:-1]
    assert installed in text
    hooks = json.loads(text.replace(installed, str(AMOEBA)))
    path = checkout / ".claude" / "settings.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"hooks": hooks}), encoding="utf-8")
    return path


class HookReport(NamedTuple):
    state: str
    line: str | None


def hook_reports(store: Path) -> list[HookReport]:
    """Every report a hook made, oldest first. The rows outlive their session."""
    with closing(sqlite3.connect(f"file:{store}?mode=ro", uri=True)) as connection:
        rows = connection.execute(
            "SELECT state, line FROM session_reports WHERE source = 'hook'"
            " ORDER BY report_id"
        ).fetchall()
    return [HookReport(*row) for row in rows]


def unrecorded_reports(amoeba_home: Path) -> list[dict[str, Any]]:
    """The report log's lines under the throwaway home."""
    logs = amoeba_home / LOGS_DIR_NAME / REPORT_LOG_NAME
    return [
        json.loads(line)
        for path in sorted(logs.glob("*.jsonl"))
        for line in path.read_text(encoding="utf-8").splitlines()
    ]


def report_children(amoeba_home: Path) -> int:
    """How many report children the hooks have started."""
    children = amoeba_home / LOGS_DIR_NAME / REPORT_LOG_NAME / "children"
    return len(list(children.glob("*/*.stdout.log")))


def wait_for(
    condition: Callable[[], bool], what: str, seconds: float, shown: Callable[[], Any]
) -> None:
    """Wait until ``condition``; one that runs out fails with ``shown``."""
    deadline = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < deadline, f"no {what} in {seconds}s: {shown()}"
        time.sleep(POLL_SECONDS)
