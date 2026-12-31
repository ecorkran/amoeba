"""Slice 269 changes how ``status`` and ``list`` print, not their ``-j`` documents.

Each document is rebuilt from ``readable_baseline``'s fixed store and compared, byte
for byte, with the captured one. The fields that hold the door version take the current
``DOOR_VERSION``, substituted by field path on the parsed document, so a later one is
not a difference.

The documents were captured before slice 269's first source change, and captured again
in slice 267, which changes what they hold: a member's ``program`` became ``programs``,
and a dependency names its ``program``. Nothing else differed. Slice 383 adds to
``status`` what needs the PM, and slice 386 a ``message`` to each entry; those keys are
written out here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

import pytest
from readable_baseline import (
    BASELINE_CALLS,
    BASELINE_DIR,
    SHOWN_ROOT,
    capture,
    render_document,
)

from amoeba.operations.names import OperationName
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.wire.times import DOOR_VERSION

#: The door version the documents were captured at.
CAPTURED_DOOR_VERSION: Final = 6


@pytest.fixture
def rebuilt(tmp_path: Path) -> dict[str, str]:
    return capture(tmp_path / "capture")


def _take_current(holder: dict[str, Any], field: str) -> None:
    if holder[field] == CAPTURED_DOOR_VERSION:
        holder[field] = DOOR_VERSION


def _at_current_door_version(status: dict[str, Any]) -> None:
    """The three fields of a ``status`` document that hold a door version: the hub's,
    each session's and each machine's; and the session's report, null for one that
    never reported (381)."""
    _take_current(status, "hub_door_version")
    for program in status["programs"]:
        for member in program["members"]:
            for session in member["sessions"]:
                _take_current(session, "door_version")
                session["report"] = None
    for machine in status["machines"]:
        _take_current(machine, "door_version")


def _needs_you(  # noqa: PLR0913 - the fields in which the entries differ
    run_id: str,
    *,
    pipeline: str,
    paused_at: str | None,
    kind: str | None,
    directory: str | None,
    machine: str,
    commands: list[str],
    problem: str | None,
) -> dict[str, Any]:
    """The entry of one of the baseline's paused runs (383)."""
    return {
        "kind": "paused_run",
        "part": "by_hand",
        "stalls": "run",
        "since": paused_at,
        "member": None,
        "programs": [],
        "machine": machine,
        "text": None,
        "commands": commands,
        "run_on": machine,
        "run": {
            "run_id": run_id,
            "paused_at": paused_at,
            "directory": directory,
            "slice_label": None,
            "waiting_reason": None,
            "waiting_detail": None,
            "answer": None,
            "resume_detail": None,
            "pipeline": pipeline,
            "checkpoint_kind": kind,
            "problem": problem,
        },
        "session": None,
        "message": None,
        "case": None,
    }


def _no_run_file(run_id: str) -> str:
    return f"run file {SHOWN_ROOT}/runs/{run_id}.json does not exist"


#: The three runs with no member and the one ``beta`` reported, oldest first, the one
#: with no pause time last.
NEEDS_YOU: Final = [
    _needs_you(
        "run-gone",
        pipeline="p4-slice",
        paused_at="2026-11-30T08:00:00Z",
        kind="gate",
        directory="work/missing",
        machine="local",
        commands=["sq runs prune run-gone"],
        problem=f"its directory is gone; {_no_run_file('run-gone')}",
    ),
    _needs_you(
        "run-nowhere",
        pipeline="p4-slice",
        paused_at="2026-11-30T08:00:00Z",
        kind="gate",
        directory=None,
        machine="local",
        commands=["sq runs prune run-nowhere"],
        problem=(
            f"Squadron recorded no directory for it; {_no_run_file('run-nowhere')}"
        ),
    ),
    {
        **_needs_you(
            "run-beta-1",
            pipeline="p6-implement",
            paused_at="2026-11-30T09:00:00Z",
            kind="gate",
            directory="/home/beta/lint",
            machine="beta",
            commands=[
                "cd /home/beta/lint && sq run --resume run-beta-1",
                "sq runs prune run-beta-1",
            ],
            problem=None,
        ),
        "member": {"id": "lint", "name": "lint"},
        "programs": ["tools"],
    },
    _needs_you(
        "run-broken",
        pipeline="p5-tasks",
        paused_at=None,
        kind=None,
        directory="work/broken",
        machine="local",
        commands=["amoeba status"],
        problem=(
            "`cf` could not look up its directory: `cf get --json` exited 1: "
            f"cf: simulated failure; {_no_run_file('run-broken')}"
        ),
    ),
]


def _with_needs_you(status: dict[str, Any]) -> dict[str, Any]:
    """The document with what slice 383 adds: its two keys after ``notice``, the notice
    an entry sets, and each machine's waiting work, of which there is none."""
    entries = [] if status["outcome"] == "rejected" else NEEDS_YOU
    if entries:
        status["notice"] = QUOTED_DATA_NOTICE
    for machine in status["machines"]:
        machine["waiting_work"] = []
    document: dict[str, Any] = {}
    for key, value in status.items():
        document[key] = value
        if key == "notice":
            document["needs_you"] = entries
            document["needs_you_elsewhere"] = 0
    return document


def _expected(name: str) -> str:
    captured = (BASELINE_DIR / f"{name}.json").read_text(encoding="utf-8")
    operation, request = BASELINE_CALLS[name]
    # A rejected ``list`` is a ``status`` document; a subject view holds no version.
    if operation is OperationName.LIST and "subject" in request:
        return captured
    document: dict[str, Any] = json.loads(captured)
    _at_current_door_version(document)
    return render_document(_with_needs_you(document))


@pytest.mark.parametrize("name", BASELINE_CALLS)
def test_the_document_is_what_it_was(name: str, rebuilt: dict[str, str]) -> None:
    assert rebuilt[name] == _expected(name)


def test_every_captured_file_is_compared() -> None:
    captured = {path.stem for path in BASELINE_DIR.glob("*.json")}

    assert captured == set(BASELINE_CALLS)


def test_two_captures_are_identical(tmp_path: Path) -> None:
    assert capture(tmp_path / "first") == capture(tmp_path / "second")
