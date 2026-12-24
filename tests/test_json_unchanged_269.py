"""Slice 269 changes how ``status`` and ``list`` print, not their ``-j`` documents.

Each document is rebuilt from ``readable_baseline``'s fixed store and compared, byte
for byte, with the captured one. The fields that hold the door version take the current
``DOOR_VERSION``, substituted by field path on the parsed document, so a later one is
not a difference.

The documents were captured before slice 269's first source change, and captured again
in slice 267, which changes what they hold: a member's ``program`` became ``programs``,
and a dependency names its ``program``. Nothing else differed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

import pytest
from readable_baseline import BASELINE_CALLS, BASELINE_DIR, capture, render_document

from amoeba.operations.names import OperationName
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


def _expected(name: str) -> str:
    captured = (BASELINE_DIR / f"{name}.json").read_text(encoding="utf-8")
    operation, request = BASELINE_CALLS[name]
    # A rejected ``list`` is a ``status`` document; a subject view holds no version.
    if operation is OperationName.LIST and "subject" in request:
        return captured
    document: dict[str, Any] = json.loads(captured)
    _at_current_door_version(document)
    return render_document(document)


@pytest.mark.parametrize("name", BASELINE_CALLS)
def test_the_document_is_what_it_was(name: str, rebuilt: dict[str, str]) -> None:
    assert rebuilt[name] == _expected(name)


def test_every_captured_file_is_compared() -> None:
    captured = {path.stem for path in BASELINE_DIR.glob("*.json")}

    assert captured == set(BASELINE_CALLS)


def test_two_captures_are_identical(tmp_path: Path) -> None:
    assert capture(tmp_path / "first") == capture(tmp_path / "second")
