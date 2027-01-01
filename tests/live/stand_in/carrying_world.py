"""A real Claude Code session in the repo of ``tests/carry_fixture``, whose pipelines
ask no model (slice 325, walkthrough step 10)."""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Final

from live.channels.harness import ClaudeSession
from live.channels.world import ChannelWorld, session_in
from live.claude_sessions import install_hooks
from live.pause.harness import AMOEBA, PauseWorld, result_of, run_amoeba

_MAKE: Final = Path(__file__).parents[2] / "carry_fixture" / "make.sh"
_PROJECT: Final = "carry-live"
_MAKE_TIMEOUT_SECONDS: Final = 120
#: What it takes to record the instruction, to start a step and to watch it.
_TOOLS: Final = (
    "mcp__amoeba__carry_on",
    "mcp__amoeba__said",
    "Read",
    "Bash(sq:*)",
    "Bash(amoeba:*)",
    "Bash(cd:*)",
    "Bash(ls:*)",
    "Bash(git:*)",
    "TaskOutput",
    "BashOutput",
    "Monitor",
)


@dataclass(frozen=True)
class CarryingWorld:
    """The fixture, as a member of the throwaway home."""

    repo: Path
    forge: PauseWorld
    session: ClaudeSession

    def shown(self, *arguments: str) -> dict[str, Any]:
        """What ``amoeba <arguments>`` answers in the fixture."""
        done = run_amoeba(self.forge, *arguments, cwd=self.repo)
        assert done.returncode == 0, done.stdout + done.stderr
        document: dict[str, Any] = result_of(done)
        return document

    def runs(self) -> dict[str, dict[str, Any]]:
        """Squadron's runs of the fixture, by their ids. They are pruned after the test,
        with every run under its directory (``tests/live/conftest.py``)."""
        listed = subprocess.run(
            ["sq", "runs", "list", "--all", "--json", "--project", str(self.repo)],
            env=self.forge.environ,
            capture_output=True,
            text=True,
            timeout=_MAKE_TIMEOUT_SECONDS,
            check=True,
        )
        return {str(run["run_id"]): run for run in json.loads(listed.stdout)}


def build_carrying_world(channels: ChannelWorld, directory: Path) -> CarryingWorld:
    """Make the fixture under ``directory`` with this build's hooks, register it, and
    have a session for it, not yet started. Its Context Forge project is in the
    throwaway data directory, which the environment names."""
    environ = {
        **channels.forge.environ,
        "PATH": f"{AMOEBA.parent}{os.pathsep}{channels.forge.environ['PATH']}",
    }
    forge = replace(channels.forge, environ=environ)
    repo = directory / _PROJECT
    made = subprocess.run(
        ["bash", str(_MAKE), str(repo), _PROJECT],
        env=environ,
        capture_output=True,
        text=True,
        timeout=_MAKE_TIMEOUT_SECONDS,
    )
    assert made.returncode == 0, made.stdout + made.stderr
    # The session's own files: a step's commit does not take them.
    with (repo / ".git" / "info" / "exclude").open("a", encoding="utf-8") as excluded:
        excluded.write(".claude/\n.mcp.json\n")
    install_hooks(repo)
    added = run_amoeba(forge, "add", cwd=repo)
    assert added.returncode == 0, added.stdout + added.stderr
    session, _, _ = session_in(
        replace(channels, forge=forge), repo, "carrying", more_tools=_TOOLS
    )
    return CarryingWorld(repo, forge, session)
