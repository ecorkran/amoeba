"""A checkout with a plan, for the reads of what of it is done (slice 325, D4): a real
git repo, the stub ``cf`` and the fake ``sq``."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest
from cf_stub import LOG_ENV, MODE_ENV, PLAN_DIR_ENV, CfMode, write_cf_stub
from cf_stub_gates import (
    CONFIG_ENV,
    leave_open,
    refuse_gate,
    write_config_values,
)
from fake_sq import FakeListing, write_fake_sq
from git_repo import commit_file, git, make_repo, switch

from amoeba.operations.mandate_plan import PlanReport
from amoeba.operations.plan_gather import gather_plan
from amoeba.operations.plan_reads import PlanReads
from amoeba.upstream.context_forge.target_read import CF_KEY_INTEGRATION_BRANCH
from amoeba.upstream.squadron.run_list import list_runs

INITIATIVE = 100
#: Far more than the stubs need.
SECONDS = 60.0


class PlanRig:
    """The checkout ``repo`` and what its tools answer. Nothing is written of a slice
    until a test says so."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._monkeypatch = monkeypatch
        self._tmp_path = tmp_path
        self.repo = make_repo(tmp_path / "repo")
        self.plan_dir = tmp_path / "plan"
        self.plan_dir.mkdir()
        self._log = tmp_path / "cf.log"
        self._entries: dict[int, dict[str, object]] = {}
        self._tasks: dict[int, dict[str, object]] = {}
        self._bin = write_cf_stub(tmp_path / "bin")
        monkeypatch.setenv("PATH", f"{self._bin}:{os.environ['PATH']}")
        monkeypatch.setenv(PLAN_DIR_ENV, str(self.plan_dir))
        monkeypatch.setenv(LOG_ENV, str(self._log))
        monkeypatch.setenv(MODE_ENV, CfMode.GOOD.value)
        self.target("")
        self.list_runs()
        self.clock: Callable[[], float] = lambda: 0.0

    # --- the plan ---------------------------------------------------------------

    def slice(
        self,
        number: int,
        name: str | None = None,
        *,
        status: str = "not_started",
        designed: bool = False,
        tasks: tuple[int, int] | None = None,
    ) -> str:
        """Put a slice in the plan, or change it; its file stem."""
        name = name or f"Slice {number}"
        stem = f"{number}-slice.{name.casefold().replace(' ', '-')}"
        self._entries[number] = {
            "index": number,
            "name": name,
            "isChecked": status == "complete",
            "designFile": f"docs/slices/{stem}.md" if designed else None,
            "status": status,
        }
        if tasks is not None:
            done, total = tasks
            self._tasks[number] = {"index": number, "completed": done, "total": total}
        self._write("slices", {"entries": list(self._entries.values())})
        self._write("tasks", list(self._tasks.values()))
        return stem

    def _write(self, kind: str, document: object) -> None:
        path = self.plan_dir / f"{kind}-{INITIATIVE}.json"
        path.write_text(json.dumps(document), encoding="utf-8")

    def refuse(self, phase: int, stem: str, message: str) -> None:
        refuse_gate(self.plan_dir, phase, stem, message)

    def leave_open(self, stem: str, *headings: str) -> None:
        leave_open(self.plan_dir, stem, headings)

    def target(self, branch: str) -> None:
        values = {CF_KEY_INTEGRATION_BRANCH: branch}
        path = write_config_values(self._tmp_path / "config.json", values)
        self._monkeypatch.setenv(CONFIG_ENV, str(path))

    def cf_calls(self, word: str) -> list[str]:
        """The calls of ``cf`` that hold ``word``."""
        if not self._log.exists():
            return []
        lines = self._log.read_text(encoding="utf-8").splitlines()
        return [line for line in lines if word in line]

    # --- the branches and the runs ------------------------------------------------

    def branch(self, name: str) -> None:
        """A branch with a commit of its own; ``main`` stays checked out."""
        git(self.repo, "checkout", "-q", "-b", name)
        commit_file(self.repo, f"{name}.txt", "work\n", f"work on {name}")
        switch(self.repo, "main")

    def list_runs(self, *runs: dict[str, object], exit_code: int = 0) -> None:
        listing = FakeListing(json.dumps(runs), "", exit_code)
        write_fake_sq(
            self._bin, waits={}, run_exit_code=0, run_stderr="", runs_list=listing
        )

    def run(  # noqa: PLR0913 - what a listed run can hold, each optional
        self,
        run_id: str,
        *,
        status: str = "running",
        slice: str | None = None,  # noqa: A002 - Squadron's own word
        plan: str | None = None,
        directory: Path | None = None,
        kind: str | None = None,
    ) -> dict[str, object]:
        """A run as Squadron lists it, of this repo unless ``directory`` is given."""
        params = {"slice": slice, "plan": plan, "merge": "true"}
        return {
            "run_id": run_id,
            "pipeline": "P6",
            "status": status,
            "working_directory": str(directory or self.repo),
            "checkpoint": None if kind is None else {"kind": kind},
            "params": {key: value for key, value in params.items() if value},
            "liveness": "live" if status == "running" else None,
        }

    # --- the read -----------------------------------------------------------------

    def gather(
        self,
        *,
        named_run: str | None = None,
        cf_run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
        seconds: float = SECONDS,
    ) -> PlanReport:
        reads = PlanReads(
            checkout=self.repo,
            cf_project_id="cf-1",
            cf_run=cf_run,
            git_run=subprocess.run,
            read_runs=list_runs,
            clock=self.clock,
            seconds=seconds,
        )
        return gather_plan(reads, INITIATIVE, named_run)


class FailsFirst:
    """Runs a command, except that the first ``times`` with ``word`` in it fail."""

    def __init__(self, word: str, times: int) -> None:
        self._word = word
        self._left = times

    def __call__(
        self, argv: Sequence[str], **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        if self._word in argv and self._left > 0:
            self._left -= 1
            return subprocess.CompletedProcess(list(argv), 1, "", "cf: out of order")
        return subprocess.run(argv, **kwargs)  # type: ignore[call-overload,no-any-return]  # noqa: PLW1510,S603
