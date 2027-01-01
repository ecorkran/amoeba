"""The single reads of one checkout's plan, each within what is left of one time limit
and made twice before it counts as failed (slice 325, D4 and D5). Client-part code: it
runs ``cf``, ``git`` and ``sq``, so the hub never imports it.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.context_forge.gate_read import (
    GateOpen,
    GateRefused,
    read_gate,
    read_open_decisions,
)
from amoeba.upstream.context_forge.plan import (
    CFErrorDocument,
    CFInitiative,
    CFSliceList,
    CFTaskCount,
)
from amoeba.upstream.context_forge.plan_read import (
    read_initiatives,
    read_slice_list,
    read_task_counts,
)
from amoeba.upstream.context_forge.target_read import ReadFailure, read_target
from amoeba.upstream.git_read import (
    GitReadFailure,
    GitReadResult,
    common_directory_args,
    git_read,
    refs_args,
)
from amoeba.upstream.main_branch import HEADS
from amoeba.upstream.squadron.run_list import ListedRun, RunListProblem

#: The branch a slice is built on is ``{number}-slice.{name}``.
_SLICE_BRANCH: Final = re.compile(rf"{re.escape(HEADS)}((\d+)-slice\..*)")
_REF_NAME: Final = "%(refname)"

#: ``run_list.list_runs``: takes ``timeout_seconds``.
type ReadRuns = Callable[..., list[ListedRun] | RunListProblem]


class ReadFailedError(Exception):
    """A read failed twice, or the time for it was over; ``detail`` says which."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


def read_value[Value](value: Value | ReadFailure) -> Value:
    """What a read of :class:`PlanReads` gave.

    Raises:
        ReadFailedError: It gave a failure.
    """
    if isinstance(value, ReadFailure):
        raise ReadFailedError(value.detail)
    return value


@dataclass(frozen=True)
class PlanReads:
    """The reads of one checkout. ``seconds`` is for all of them together, from the
    moment this is made; ``clock`` is a monotonic clock in seconds."""

    checkout: Path
    cf_project_id: str
    cf_run: CfRun
    git_run: CfRun
    read_runs: ReadRuns
    clock: Callable[[], float]
    seconds: float
    started: float = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "started", self.clock())

    def slices(self, initiative: int) -> CFSliceList | CFErrorDocument | ReadFailure:
        return self._twice(
            lambda left: read_slice_list(
                self.checkout, self.cf_project_id, initiative, self.cf_run, left
            )
        )

    def initiatives(self) -> list[CFInitiative] | ReadFailure:
        return self._twice(
            lambda left: read_initiatives(
                self.checkout, self.cf_project_id, self.cf_run, left
            )
        )

    def task_counts(self, initiative: int) -> list[CFTaskCount] | ReadFailure:
        return self._twice(
            lambda left: read_task_counts(
                self.checkout, self.cf_project_id, initiative, self.cf_run, left
            )
        )

    def gate(self, phase: int, slice_stem: str) -> GateOpen | GateRefused | ReadFailure:
        return self._twice(
            lambda left: read_gate(
                self.checkout,
                self.cf_project_id,
                phase=phase,
                slice_stem=slice_stem,
                run=self.cf_run,
                timeout_seconds=left,
            )
        )

    def open_decisions(self, design_file: str) -> tuple[str, ...] | ReadFailure:
        return self._twice(
            lambda left: read_open_decisions(
                self.checkout,
                self.cf_project_id,
                design_file=design_file,
                run=self.cf_run,
                timeout_seconds=left,
            )
        )

    def unmerged(self) -> dict[int, tuple[str, ...]] | ReadFailure:
        """The branches of each slice that are not merged into the project's target."""
        target = self._twice(
            lambda left: read_target(
                self.checkout, self.cf_project_id, self.cf_run, left
            )
        )
        if isinstance(target, ReadFailure):
            return target
        every = self._twice(lambda left: self._branches(None, left))
        merged = self._twice(lambda left: self._branches(f"{HEADS}{target}", left))
        if isinstance(every, ReadFailure):
            return every
        if isinstance(merged, ReadFailure):
            return merged
        found: dict[int, tuple[str, ...]] = {}
        for name, number in sorted(every.items()):
            if name not in merged:
                found[number] = (*found.get(number, ()), name)
        return found

    def runs(self) -> list[ListedRun] | ReadFailure:
        def read(left: float) -> list[ListedRun] | ReadFailure:
            listed = self.read_runs(timeout_seconds=left)
            if isinstance(listed, RunListProblem):
                return ReadFailure(listed.reason)
            return listed

        return self._twice(read)

    def shared_directory(self, directory: Path) -> Path | ReadFailure | None:
        """What all worktrees of the repo that ``directory`` is in share; ``None`` when
        it is in none, or is gone."""
        if not directory.is_dir():
            return None

        def read(left: float) -> Path | ReadFailure | None:
            answer = git_read(common_directory_args(), directory, self.git_run, left)
            if isinstance(answer, GitReadFailure):
                return ReadFailure(answer.detail)
            printed = answer.stdout.strip()
            return Path(printed) if answer.exit_code == 0 and printed else None

        return self._twice(read)

    def _branches(
        self, held_by: str | None, left: float
    ) -> dict[str, int] | ReadFailure:
        """The slice branches of the repo with their slices' numbers, or only those that
        ``held_by`` holds."""
        args = refs_args(_REF_NAME, HEADS, held_by=held_by)
        answer = git_read(args, self.checkout, self.git_run, left)
        if isinstance(answer, GitReadFailure):
            return ReadFailure(answer.detail)
        if answer.exit_code != 0:
            return _git_failed(answer)
        found = map(_SLICE_BRANCH.fullmatch, answer.stdout.splitlines())
        return {one[1]: int(one[2]) for one in found if one}

    def _twice[Read](
        self, read: Callable[[float], Read | ReadFailure]
    ) -> Read | ReadFailure:
        """What ``read`` gives in the time that is left, at the second try if the first
        one failed."""
        answer = self._once(read)
        return self._once(read) if isinstance(answer, ReadFailure) else answer

    def _once[Read](
        self, read: Callable[[float], Read | ReadFailure]
    ) -> Read | ReadFailure:
        left = self.started + self.seconds - self.clock()
        if left <= 0:
            return ReadFailure(
                f"the {self.seconds:g} s for reading the plan and the runs were over"
            )
        return read(left)


def _git_failed(answer: GitReadResult) -> ReadFailure:
    return ReadFailure(
        f"`git for-each-ref` exited {answer.exit_code}: {answer.stderr_head.strip()}"
    )
