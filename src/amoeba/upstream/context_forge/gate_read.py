"""What Context Forge still holds a slice for: the review gate of a phase, and the
decisions its design leaves open (slice 325, D4).

``cf build`` for a phase is refused while the review of the phase before does not clear
the project's threshold. It knows ``review: none``, accepted reviews and reviews in
parts, and changes nothing, so no copy of its rules is kept here. A refusal is a JSON
document on stderr, after lines of progress, with a code of its own; every other failure
is a :class:`ReadFailure`. Context Forge refuses a slice with no design the same way, so
ask only about one that has it.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Final, cast

from pydantic import BaseModel, ConfigDict, ValidationError

from amoeba.upstream.context_forge.cli_call import (
    CfCallFailed,
    CfRun,
    output_head,
    run_cf,
)
from amoeba.upstream.context_forge.target_read import (
    ReadFailure,
    build_phase_command,
    cf_argv,
    validate_design_command,
)

#: The code of a refusal by the review gate.
GATE_BLOCKED_CODE: Final = "REVIEW_GATE_BLOCKED"
#: ``cf validate`` exits with this when a file does not pass; its document is on stdout
#: all the same.
_NOT_PASSED_EXIT_CODE: Final = 1

_CODE_KEY: Final = "code"
_MESSAGE_KEY: Final = "message"


@dataclass(frozen=True)
class GateOpen:
    """The phase may begin."""


@dataclass(frozen=True)
class GateRefused:
    """The review before it does not clear; ``message`` is Context Forge's own."""

    message: str


class _Lenient(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)


class _Pending(_Lenient):
    heading: str


class _File(_Lenient):
    pending: tuple[_Pending, ...]


class _Validated(_Lenient):
    files: tuple[_File, ...]


def read_gate(  # noqa: PLR0913 - which gate, and the edges of the call
    checkout: Path,
    cf_project_id: str,
    *,
    phase: int,
    slice_stem: str,
    run: CfRun,
    timeout_seconds: float,
) -> GateOpen | GateRefused | ReadFailure:
    """Whether Context Forge would let ``phase`` of the slice begin. The context that a
    pass prints is not read."""
    argv = cf_argv(build_phase_command(phase, slice_stem), cf_project_id)
    completed = run_cf(argv, partial(run, cwd=checkout), timeout_seconds)
    if isinstance(completed, CfCallFailed):
        return ReadFailure(completed.detail)
    if completed.returncode == 0:
        return GateOpen()
    said = output_head(completed)
    for document in _documents(completed.stderr):
        message = document.get(_MESSAGE_KEY)
        text = message if isinstance(message, str) else ""
        if document.get(_CODE_KEY) == GATE_BLOCKED_CODE:
            return GateRefused(text)
        said = text or said
    shown = " ".join(argv)
    return ReadFailure(f"`{shown}` exited {completed.returncode}: {said}")


def read_open_decisions(
    checkout: Path,
    cf_project_id: str,
    *,
    design_file: str,
    run: CfRun,
    timeout_seconds: float,
) -> tuple[str, ...] | ReadFailure:
    """The headings of the decisions the design leaves to the user, in its order. That
    the design lacks a section is not told."""
    argv = cf_argv(validate_design_command(design_file), cf_project_id)
    shown = " ".join(argv)
    completed = run_cf(argv, partial(run, cwd=checkout), timeout_seconds)
    if isinstance(completed, CfCallFailed):
        return ReadFailure(completed.detail)
    if completed.returncode not in (0, _NOT_PASSED_EXIT_CODE):
        return ReadFailure(
            f"`{shown}` exited {completed.returncode}: {output_head(completed)}"
        )
    try:
        document = _Validated.model_validate_json(completed.stdout)
    except ValidationError:
        # Expected: Context Forge printed something else. Reported, never guessed at.
        return ReadFailure(
            f"`{shown}` gave no validation document: {output_head(completed)}"
        )
    return tuple(one.heading for file in document.files for one in file.pending)


def _documents(text: str) -> Iterator[dict[str, object]]:
    """Each JSON object in ``text`` that starts a line, whatever stands around it."""
    decoder = json.JSONDecoder()
    start = 0
    for line in text.splitlines(keepends=True):
        offset = start + len(line) - len(line.lstrip())
        start += len(line)
        if not text.startswith("{", offset):
            continue
        try:
            document, _ = decoder.raw_decode(text, offset)
        except json.JSONDecodeError:
            # Expected: a line of progress that only begins like a document.
            continue
        yield cast("dict[str, object]", document)
