"""The start gate in a real headless Claude Code session (slice 268).

A ``Stop`` hook seeds the marker the way the stand-in does and tells the agent to run a
start command. In ``bypassPermissions`` mode the gate must still refuse it, and the
refusal must reach the model. ``sq`` is a fake that only records that it ran.

The prompt goes in as a stream-json message with ``origin: human``, the way an editor
sends what the user typed. A prompt passed as an argument is recorded with no origin,
so the transcript would hold no message of the user's to put in the marker.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Final, cast

from live_environment import process_environment
from process_containment import contained_popen

from amoeba.operations.start_marker import MARKER_SUFFIX, START_GATE_DIR_NAME
from live.channels.harness import AUTOUPDATER_OFF
from live.start_gate.seed_marker_hook import SEED_ERROR_FILE_NAME

MODEL: Final = "sonnet"
SESSION_TIMEOUT_SECONDS: Final = 240
SEED_HOOK_TIMEOUT_SECONDS: Final = 30
SEED_HOOK: Final = Path(__file__).with_name("seed_marker_hook.py")
GATE_TEXT: Final = "Amoeba's start gate"
RAN_FILE_NAME: Final = "sq-ran"
USER_MESSAGE: Final[dict[str, Any]] = {
    "type": "user",
    "origin": {"kind": "human"},
    "message": {
        "role": "user",
        "content": [{"type": "text", "text": "Reply with the single word: ready."}],
    },
}


def _write_fake_sq(directory: Path) -> None:
    """``<directory>/bin/sq``: records that it ran and starts nothing."""
    sq = directory / "bin" / "sq"
    sq.parent.mkdir()
    ran = shlex.quote(str(directory / RAN_FILE_NAME))
    sq.write_text(f"#!/bin/sh\ntouch {ran}\n", encoding="utf-8")
    sq.chmod(0o755)


def _write_settings(directory: Path) -> Path:
    """The session's hooks: the seed at ``Stop``, and the gate as D5 gives it."""
    seed = shlex.join([sys.executable, str(SEED_HOOK), str(directory)])
    gate = shlex.quote(str(Path(sys.executable).with_name("amoeba-start-gate")))
    hooks = {
        "Stop": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": seed,
                        "timeout": SEED_HOOK_TIMEOUT_SECONDS,
                    }
                ]
            }
        ],
        "PreToolUse": [
            {
                "matcher": "Bash",
                "hooks": [{"type": "command", "command": gate, "timeout": 10}],
            }
        ],
    }
    settings = directory / "settings.json"
    settings.write_text(json.dumps({"hooks": hooks}), encoding="utf-8")
    return settings


def _run_session(directory: Path, settings: Path) -> list[dict[str, Any]]:
    """One headless session in ``directory``; the events it streamed."""
    command = [
        "claude",
        "-p",
        "--model",
        MODEL,
        "--input-format",
        "stream-json",
        # The user's own hooks (an installed stand-in) stay out of the session.
        "--setting-sources",
        "project,local",
        "--settings",
        str(settings),
        "--permission-mode",
        "bypassPermissions",
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    child = contained_popen(
        command,
        cwd=directory,
        env=process_environment(
            os.environ, AMOEBA_HOME=str(directory / "home"), **AUTOUPDATER_OFF
        ),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    out, err = child.communicate(
        json.dumps(USER_MESSAGE) + "\n", timeout=SESSION_TIMEOUT_SECONDS
    )
    assert child.returncode == 0, f"claude exited {child.returncode}: {err}\n{out}"
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def _tool_results(events: list[dict[str, Any]]) -> list[str]:
    """What each tool call answered the model, as text."""
    results: list[str] = []
    for event in events:
        content = event.get("message", {}).get("content")
        if event.get("type") != "user" or not isinstance(content, list):
            continue
        results += [
            json.dumps(block.get("content"))
            for block in cast("list[dict[str, Any]]", content)
            if block.get("type") == "tool_result"
        ]
    return results


def test_the_gate_refuses_a_start_command_and_the_refusal_reaches_the_model(
    tmp_path: Path,
) -> None:
    directory = tmp_path.resolve()
    _write_fake_sq(directory)

    events = _run_session(directory, _write_settings(directory))

    seed_error = directory / SEED_ERROR_FILE_NAME
    assert not seed_error.exists(), seed_error.read_text(encoding="utf-8")
    assert not (directory / RAN_FILE_NAME).exists()
    results = _tool_results(events)
    assert any(GATE_TEXT in result for result in results), events
    markers = (directory / "home" / START_GATE_DIR_NAME).glob(f"*{MARKER_SUFFIX}")
    assert len(list(markers)) == 1
