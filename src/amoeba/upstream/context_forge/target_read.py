"""The ``cf`` commands spelled once, and the read of a checkout's target branch.

``cf config get git.integration_branch`` run in a checkout says which branch work
merges into; the answering sources are read at that branch's commit. CF chooses a
worktree by working directory, so the read runs in the checkout.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Final, cast

from amoeba.upstream.context_forge.cli_call import (
    OUTPUT_HEAD_CHARS,
    CfCallFailed,
    CfRun,
    output_head,
    reads_as_option,
    run_cf,
)

CF_EXECUTABLE: Final = "cf"
CF_PROJECT_FLAG: Final = "-p"
CF_JSON_FLAG: Final = "--json"
#: ``cf list initiatives -a``: every initiative, not only the active one.
CF_ALL_FLAG: Final = "-a"
CF_LIST_COMMAND: Final = "list"
CF_INITIATIVES_WORD: Final = "initiatives"
CF_SLICES_WORD: Final = "slices"
CF_PROJECTS_WORD: Final = "projects"
CF_TASKS_WORD: Final = "tasks"
CF_BUILD_COMMAND: Final = "build"
CF_VALIDATE_COMMAND: Final = "validate"
CF_DESIGN_WORD: Final = "design"

#: The CF config key naming the integration branch.
CF_KEY_INTEGRATION_BRANCH: Final = "git.integration_branch"

#: The target when ``git.integration_branch`` is empty: the key's own description says
#: "Empty means no integration branch — work branches fork from and merge into main".
DEFAULT_TARGET_BRANCH: Final = "main"

_VALUE_KEY: Final = "value"

#: Control characters, which git allows in no branch name, and lone surrogates, which
#: JSON can hold but no command and no report can.
_NEVER_IN_A_BRANCH: Final = re.compile(r"[\x00-\x1f\x7f\ud800-\udfff]")


def config_get_command(key: str) -> tuple[str, ...]:
    """``cf config get <key> --json``, run in a checkout."""
    return ("config", "get", key, CF_JSON_FLAG)


def list_initiatives_command() -> tuple[str, ...]:
    """``cf list initiatives --json -a``: every initiative of the project."""
    return (CF_LIST_COMMAND, CF_INITIATIVES_WORD, CF_JSON_FLAG, CF_ALL_FLAG)


def list_projects_command() -> tuple[str, ...]:
    """``cf list projects --json``: every registered project, not tied to a checkout."""
    return (CF_LIST_COMMAND, CF_PROJECTS_WORD, CF_JSON_FLAG)


def list_slices_command(initiative_index: int) -> tuple[str, ...]:
    """``cf list slices <index> --json``: one initiative's slice plan."""
    return (CF_LIST_COMMAND, CF_SLICES_WORD, str(initiative_index), CF_JSON_FLAG)


def list_tasks_command(initiative_index: int) -> tuple[str, ...]:
    """``cf list tasks <index> --json``: the tasks of each slice of one initiative."""
    return (CF_LIST_COMMAND, CF_TASKS_WORD, str(initiative_index), CF_JSON_FLAG)


def build_phase_command(phase: int, slice_stem: str) -> tuple[str, ...]:
    """``cf build`` for ``phase`` of one slice, which its review gate may refuse. It
    changes nothing. The slice is named by its file stem: a bare number is an error."""
    number = str(phase)
    return (
        *(CF_BUILD_COMMAND, "--phase", number, "--instruction", number),
        *("--slice", slice_stem, CF_JSON_FLAG),
    )


def validate_design_command(design_file: str) -> tuple[str, ...]:
    """``cf validate design <file> --json``: what a design lacks or leaves open."""
    return (CF_VALIDATE_COMMAND, CF_DESIGN_WORD, design_file, CF_JSON_FLAG)


def cf_argv(command: Sequence[str], cf_project_id: str) -> list[str]:
    """The full argument vector: executable, command, then ``-p <id>``."""
    return [CF_EXECUTABLE, *command, CF_PROJECT_FLAG, cf_project_id]


@dataclass(frozen=True)
class ReadFailure:
    """A CF read gave no usable answer; ``detail`` names the command and why."""

    detail: str


def read_config(
    key: str,
    checkout: Path,
    cf_project_id: str,
    run: CfRun,
    timeout_seconds: float,
) -> str | ReadFailure:
    """The string value of one CF config key as the checkout sees it.

    A read that cannot give a string ``value`` is a failure, never a default; the
    key's absence is not an empty value.
    """
    argv = cf_argv(config_get_command(key), cf_project_id)
    shown = " ".join(argv)
    completed = run_cf(argv, partial(run, cwd=checkout), timeout_seconds)
    if isinstance(completed, CfCallFailed):
        return ReadFailure(completed.detail)
    if completed.returncode != 0:
        head = output_head(completed)
        return ReadFailure(f"`{shown}` exited {completed.returncode}: {head}")
    head = completed.stdout[:OUTPUT_HEAD_CHARS]
    try:
        document: object = json.loads(completed.stdout)
    except json.JSONDecodeError:
        # Expected: CF printed something else. Reported, never guessed at.
        return ReadFailure(f"`{shown}` printed no JSON: {head!r}")
    if not isinstance(document, dict):
        return ReadFailure(f"`{shown}` did not print a JSON object: {head!r}")
    value = cast("dict[str, object]", document).get(_VALUE_KEY)
    if not isinstance(value, str):
        return ReadFailure(f"`{shown}` answered without a string value")
    return value


def read_target(
    checkout: Path, cf_project_id: str, run: CfRun, timeout_seconds: float
) -> str | ReadFailure:
    """The target branch: ``git.integration_branch``, or the default when empty.

    A value ``git`` would read as an option, or that no branch name can hold, is a
    failure.
    """
    value = read_config(
        CF_KEY_INTEGRATION_BRANCH, checkout, cf_project_id, run, timeout_seconds
    )
    if isinstance(value, str) and value.strip() == "":
        return DEFAULT_TARGET_BRANCH
    if isinstance(value, str) and (
        reads_as_option(value) or _NEVER_IN_A_BRANCH.search(value)
    ):
        return ReadFailure(
            f"{CF_KEY_INTEGRATION_BRANCH} is not a branch name: {value!r}"
        )
    return value
