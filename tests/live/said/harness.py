"""A headless Claude Code session fed one stream-json message (slice 271).

Claude Code's login is in the operator's own config, so the session uses it, with
``--setting-sources project,local`` so the operator's user settings (hooks, permission
mode, the installed ``amoeba``) do not apply. It gets the named process variables, the
throwaway ``AMOEBA_HOME`` and this build's scripts first on ``PATH``. Its transcript
is written under the Claude Code home, so ``close`` removes that directory.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from live_environment import process_environment
from process_containment import contained_popen, stop_processes_naming

from live.pause.harness import AMOEBA, PauseWorld

MCP_SERVER: Final = Path(sys.executable).with_name("amoeba-mcp")
#: One message and the model's whole turn.
SESSION_TIMEOUT_SECONDS: Final = 600
#: Where Claude Code keeps each project's transcripts.
TRANSCRIPTS_ROOT: Final = Path.home() / ".claude" / "projects"
#: The other places under the Claude Code home a session may make a folder named by
#: its id.
SESSION_FOLDERS: Final = tuple(
    Path.home() / ".claude" / name for name in ("session-env", "tasks", "file-history")
)


@dataclass(frozen=True)
class Turn:
    """One finished session."""

    session_id: str
    #: The model's closing message.
    closing: str
    transcript: Path


def session_variables(world: PauseWorld) -> dict[str, str]:
    """What the session, and its MCP server, get beyond the process variables."""
    return {
        "AMOEBA_HOME": str(world.amoeba_home),
        "CONTEXT_FORGE_DATA_DIR": world.environ["CONTEXT_FORGE_DATA_DIR"],
        "PATH": f"{AMOEBA.parent}{os.pathsep}{world.environ['PATH']}",
    }


def mcp_config(world: PauseWorld) -> Path:
    """An ``--mcp-config`` file registering this build's server, outside the repo."""
    path = world.repo.parent / "mcp-config.json"
    entry: dict[str, object] = {
        "command": str(MCP_SERVER),
        "args": [],
        "env": session_variables(world),
    }
    path.write_text(json.dumps({"mcpServers": {"amoeba": entry}}), encoding="utf-8")
    return path


class Sessions:
    """One test's headless sessions, so what they left can be removed together."""

    def __init__(self, model: str, max_cost_usd: float) -> None:
        self._model = model
        self._max_cost_usd = max_cost_usd
        self._ids: list[str] = []

    def run(
        self,
        world: PauseWorld,
        prompt: str,
        *,
        allowed_tools: Sequence[str] = (),
        servers: Path | None = None,
    ) -> Turn:
        """One session in ``world``'s checkout, fed ``prompt`` as its one message."""
        session_id = str(uuid.uuid4())
        self._ids.append(session_id)
        command = [
            "claude",
            "-p",
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--verbose",
            "--model",
            self._model,
            "--session-id",
            session_id,
            "--setting-sources",
            "project,local",
            "--max-budget-usd",
            str(self._max_cost_usd),
            "--strict-mcp-config",
        ]
        if servers is not None:
            command += ["--mcp-config", str(servers)]
        if allowed_tools:
            command += ["--allowedTools", *allowed_tools]  # takes the rest: last
        environment = process_environment(
            os.environ, DISABLE_AUTOUPDATER="1", **session_variables(world)
        )
        # A headless prompt is recorded with no origin unless the input carries one
        # (268), and only a human one is the user's.
        message = {
            "type": "user",
            "origin": {"kind": "human"},
            "message": {"role": "user", "content": prompt},
        }
        child = contained_popen(
            command,
            cwd=world.repo,
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            stdout, stderr = child.communicate(
                (json.dumps(message) + "\n").encode(),
                timeout=SESSION_TIMEOUT_SECONDS,
            )
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
        output = stdout.decode("utf-8", "replace")
        assert child.returncode == 0, (
            f"claude exited {child.returncode}\n{stderr.decode()}\n{output[-4000:]}"
        )
        return Turn(session_id, _closing(output), _transcript(session_id))

    def close(self) -> None:
        """Stop what the sessions detached, then remove their folders."""
        if not self._ids:
            return
        stop_processes_naming(self._ids)
        for session_id in self._ids:
            for transcript in TRANSCRIPTS_ROOT.glob(f"*/{session_id}.jsonl"):
                _remove_project_folder(transcript.parent)
            for folder in SESSION_FOLDERS:
                # A session makes only some of these.
                if (folder / session_id).is_dir():
                    shutil.rmtree(folder / session_id)


def _remove_project_folder(folder: Path) -> None:
    """A fixture checkout's folder only: its name is made of the checkout's path."""
    assert "pytest-of-" in folder.name, f"not a fixture's folder: {folder}"
    shutil.rmtree(folder)


def _closing(output: str) -> str:
    """The text of the session's ``result`` event."""
    events: list[dict[str, Any]] = [
        json.loads(line) for line in output.split("\n") if line.startswith("{")
    ]
    results = [event for event in events if event.get("type") == "result"]
    assert results, f"the session gave no result\n{output[-4000:]}"
    assert not results[-1].get("is_error"), results[-1]
    return str(results[-1]["result"])


def _transcript(session_id: str) -> Path:
    found = list(TRANSCRIPTS_ROOT.glob(f"*/{session_id}.jsonl"))
    assert len(found) == 1, f"no one transcript for {session_id}: {found}"
    return found[0]
