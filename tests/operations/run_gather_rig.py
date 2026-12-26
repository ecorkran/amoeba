"""A machine's run directories, run files and calls log for the ``run_gather`` tests."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from fake_sq import RUN_FILE, SQUADRON_FIXTURES

from amoeba.operations.run_gather import GATHER_WORKERS, gather_runs
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem
from operations.status_support import CfAnswer, FakeCf

PRUNE_DAYS = 30


class GatherRunsRig:
    def __init__(self, tmp_path: Path) -> None:
        self.runs_dir = tmp_path / "runs"
        self.calls_dir = tmp_path / "calls"
        self.scratch = tmp_path / "answering"
        #: The gather's working directory: no project, and no run is in it.
        self.here = tmp_path / "here"
        self.runs_dir.mkdir()
        self.scratch.mkdir()
        self.here.mkdir()
        self.time = 0.0

    def clock(self) -> float:
        return self.time

    def gather(  # noqa: PLR0913 - the gather's edges a test varies
        self,
        listing: list[ListedRun] | RunListProblem,
        cf: CfRun,
        open_run_ids: Sequence[str] = (),
        *,
        scratch_dirs: Sequence[Path] | None = None,
        workers: int = GATHER_WORKERS,
    ) -> RunsDocument:
        """The runs document, with ``cf`` answering for the run directories only."""
        own = FakeCf({self.here: CfAnswer.NOT_A_PROJECT})

        def run(
            argv: Sequence[str], **kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            chosen = own if kwargs["cwd"] == self.here else cf
            return chosen(argv, **kwargs)

        return gather_runs(
            directory=self.here,
            list_runs=lambda: listing,
            run=run,
            runs_dir=self.runs_dir,
            calls_dir=self.calls_dir,
            scratch_dirs=(self.scratch,) if scratch_dirs is None else scratch_dirs,
            clock=self.clock,
            open_runs=lambda: OpenRunsReply(
                run_ids=tuple(open_run_ids),
                answering_run_ids=(),
                prune_after_days=PRUNE_DAYS,
            ),
            workers=workers,
        ).runs

    def write_run_file(self, run_id: str, recording: str = RUN_FILE) -> None:
        shutil.copy(SQUADRON_FIXTURES / recording, self.runs_dir / f"{run_id}.json")


def make_directories(tmp_path: Path, *names: str) -> list[Path]:
    paths = [tmp_path / name for name in names]
    for path in paths:
        path.mkdir()
    return paths
