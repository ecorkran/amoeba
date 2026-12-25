"""The run file reader (slice 223, D2, 228 D10): ``params``, ``execution_mode``,
``working_directory`` and why an ``awaits_human`` pause stopped (383 D2).

Squadron prints none of these in ``sq runs wait --json``, so this is the one place
that opens ``~/.config/squadron/runs/<run_id>.json``. It checks ``schema_version``
first (a file of another version need not have the other fields) and never reads
``paused_at`` from the file (the file writes it ``...Z``, the ``wait`` document
``...+00:00``; D1). ``runs_dir`` is an argument, so only the process boundary decides
where the directory is. A problem is a value naming the file and field; the caller
raises, and nothing falls back to a guessed mode.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final

from pydantic import (
    BaseModel,
    ConfigDict,
    JsonValue,
    StrictInt,
    StrictStr,
    ValidationError,
)

from amoeba.upstream.bounded_text import cut_to_bound

#: The run file layout this reader understands.
SUPPORTED_SCHEMA_VERSION: Final = 5

RUN_FILE_SUFFIX: Final = ".json"
SCHEMA_VERSION_FIELD: Final = "schema_version"


class ExecutionMode(StrEnum):
    """How Squadron executes a run's steps."""

    SDK = "sdk"
    PROMPT_ONLY = "prompt-only"


@dataclass(frozen=True)
class RunFacts:
    """What the run file says about a run."""

    params: dict[str, str]
    execution_mode: ExecutionMode
    #: Where the run was started: written by ``sq`` 0.24.24 on. ``None`` for a file
    #: from before that, which is no error (the ``wrong_checkout`` check is skipped).
    working_directory: Path | None
    #: What the action that handed the paused run to a person said (a ``BLOCKED``
    #: line's text), cut to the bound. ``None`` when the file does not say.
    stopped_because: str | None = None


@dataclass(frozen=True)
class RunFileProblem:
    """The run file could not be read. ``reason`` names the file and the field."""

    reason: str


class _Header(BaseModel):
    """The one field read before any other, so another version is named as such."""

    model_config = ConfigDict(extra="ignore")

    schema_version: StrictInt


class _Body(BaseModel):
    """The fields of a version-5 run file the reader uses."""

    model_config = ConfigDict(extra="ignore")

    params: dict[StrictStr, StrictStr]
    execution_mode: ExecutionMode
    working_directory: StrictStr | None = None
    #: Read by ``_stopped_because`` alone, which takes any shape.
    checkpoint: JsonValue = None
    completed_steps: JsonValue = None


def run_file_exists(runs_dir: Path, run_id: str) -> bool:
    """Whether Squadron has a run file for ``run_id``: a file check, no subprocess."""
    return (runs_dir / f"{run_id}{RUN_FILE_SUFFIX}").is_file()


def read_run_facts(runs_dir: Path, run_id: str) -> RunFacts | RunFileProblem:
    """The run's ``params`` and ``execution_mode``, or the problem with its file."""
    path = runs_dir / f"{run_id}{RUN_FILE_SUFFIX}"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        # Expected: Squadron has no file for this run; the caller decides.
        return RunFileProblem(f"run file {path} does not exist")
    except OSError as error:
        # Expected: the file exists but cannot be read (permissions, a directory).
        return RunFileProblem(f"run file {path} cannot be read: {error}")
    try:
        header = _Header.model_validate_json(text)
        if header.schema_version != SUPPORTED_SCHEMA_VERSION:
            return RunFileProblem(
                f"run file {path}: {SCHEMA_VERSION_FIELD} is "
                f"{header.schema_version}, this reader understands "
                f"{SUPPORTED_SCHEMA_VERSION}"
            )
        body = _Body.model_validate_json(text)
    except ValidationError as error:
        # Expected: not JSON, not an object, or a field missing or of the wrong
        # type or value; named by file and field, never defaulted.
        return RunFileProblem(f"run file {path}: {_problems(error)}")
    return RunFacts(
        params=body.params,
        execution_mode=body.execution_mode,
        working_directory=(
            None if body.working_directory is None else Path(body.working_directory)
        ),
        stopped_because=_stopped_because(body),
    )


def _stopped_because(body: _Body) -> str | None:
    """The error of the last action that awaits a person, in the step the checkpoint
    names. A part that is missing or of another shape is an unknown reason (``None``),
    which the reader is shown as such; it never costs the file's other facts."""
    stopped_at = _object(body.checkpoint).get("step")
    if stopped_at is None:
        return None
    for step in reversed(_objects(body.completed_steps)):
        if step.get("step_name") != stopped_at:
            continue
        for action in reversed(_objects(step.get("action_results"))):
            if action.get("awaits_human") is True:
                error = action.get("error")
                return cut_to_bound(error) if isinstance(error, str) else None
        return None
    return None


def _object(value: JsonValue) -> dict[str, JsonValue]:
    return value if isinstance(value, dict) else {}


def _objects(value: JsonValue) -> list[dict[str, JsonValue]]:
    items = value if isinstance(value, list) else []
    return [item for item in items if isinstance(item, dict)]


def _problems(error: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(part) for part in problem['loc']) or 'document'}: "
        f"{problem['msg']} (got {problem['input']!r})"
        for problem in error.errors()
    )
