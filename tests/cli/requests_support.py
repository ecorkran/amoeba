"""Three checkouts in one program and a routing ``cf`` to tell them apart, shared by the
scenario D tests (slice 240)."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from cf_routing import RoutedProject
from fake_sq import FakeListing

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.config.home import store_path
from cli.cli_support import result_of, run_amoeba

HASH = "cd34" * 10
PARENT = "squadron-needs-a-flag"
CHILD = "context-forge-needs-guide-text"
#: No run is paused, so a ``status`` holds nothing but the requests.
NO_RUNS = FakeListing(stdout="[]", stderr="", exit_code=0)


class Repos:
    """The three checkouts and how to run ``amoeba`` in each."""

    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self.projects = [
            RoutedProject(f"project-{name}-id", name, tmp_path / "repos" / name)
            for name in ("squadron", "context-forge", "ai-project-guide")
        ]
        for project in self.projects:
            project.path.mkdir(parents=True)
        self.squadron, self.forge, self.guide = self.projects

    def member_id(self, repo: RoutedProject) -> str:
        """The id of the member registered for ``repo``: its own, not Context Forge's
        (261 D1)."""
        with sqlite3.connect(store_path()) as connection:
            row = connection.execute(
                "SELECT project_id FROM members WHERE name = ?", (repo.name,)
            ).fetchone()
        return str(row[0])

    def run(
        self, repo: RoutedProject, *arguments: str, expect: int = EXIT_OK
    ) -> dict[str, Any]:
        """``amoeba <arguments> -j`` in ``repo``; the result document, after checking
        the exit code is ``expect``."""
        completed = run_amoeba(
            self._tmp_path,
            *arguments,
            as_json=True,
            cwd=repo.path,
            routing=self.projects,
            listing=NO_RUNS,
        )
        assert completed.returncode == expect, completed.stderr + completed.stdout
        return result_of(completed)


def events(document: dict[str, Any]) -> list[tuple[str, str]]:
    return [(item["message_id"], item["event"]) for item in document["deliveries"]]


def requests_by_id(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {request["id"]: request for request in document["requests"]}


def chain_members(listed: dict[str, Any]) -> dict[str, dict[str, Any]]:
    (program,) = listed["programs"]
    return {entry["member"]["name"]: entry for entry in program["members"]}
