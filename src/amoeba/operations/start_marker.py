"""The start gate's marker (slice 268, D1).

The stand-in writes ``<state home>/start-gate/<session_id>.json`` before it keeps a
session's turn going. While it stands, and the user has typed nothing since, the gate
refuses start commands in that session. A killed write leaves ``<id>.json.tmp``, which
the session's next write replaces and pruning removes by age.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, cast

from amoeba.wire.atomic_file import PRIVATE_FILE_MODE, write_through_rename

START_GATE_DIR_NAME: Final = "start-gate"
#: The session ids a marker file may be named after.
SESSION_ID_PATTERN: Final = re.compile(r"[A-Za-z0-9-]{1,64}")
MARKER_SUFFIX: Final = ".json"
SESSION_ID_FIELD: Final = "session_id"
PM_ENTRY_ID_FIELD: Final = "pm_entry_id"


@dataclass(frozen=True)
class StartMarker:
    session_id: str
    #: The uuid of the user's newest transcript entry when the marker was written.
    pm_entry_id: str


class MarkerError(ValueError):
    """A session id that cannot name a marker, or a file that is not one."""


def marker_path(state_home: Path, session_id: object) -> Path:
    """Where ``session_id``'s marker is.

    Raises:
        MarkerError: ``session_id`` is not a usable session id.
    """
    if not isinstance(session_id, str) or not SESSION_ID_PATTERN.fullmatch(session_id):
        raise MarkerError(f"unusable session id: {session_id!r}")
    return state_home / START_GATE_DIR_NAME / f"{session_id}{MARKER_SUFFIX}"


def write_marker(state_home: Path, session_id: object, pm_entry_id: str) -> Path:
    """Write the session's marker, replacing the one before it; its path.

    Raises:
        MarkerError: ``session_id`` is not a usable session id.
        OSError: The file could not be written.
    """
    path = marker_path(state_home, session_id)
    marker = StartMarker(session_id=path.stem, pm_entry_id=pm_entry_id)
    data = json.dumps(asdict(marker)).encode("utf-8")
    write_through_rename(path, data, PRIVATE_FILE_MODE)
    return path


def read_marker(path: Path) -> StartMarker | None:
    """The marker at ``path``, or ``None`` when there is no file.

    Raises:
        MarkerError: The file is not a marker.
        OSError: The file could not be read.
    """
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return None  # no marker: nothing is gated
    try:
        document: object = json.loads(data)
    except ValueError as error:  # not JSON, or not text
        raise MarkerError(f"{path} is not JSON: {error}") from error
    if not isinstance(document, dict):
        raise MarkerError(f"{path} is not a JSON object")
    fields = cast("dict[str, object]", document)
    session_id = fields.get(SESSION_ID_FIELD)
    pm_entry_id = fields.get(PM_ENTRY_ID_FIELD)
    if not isinstance(session_id, str) or not isinstance(pm_entry_id, str):
        raise MarkerError(f"{path} is missing a field")
    return StartMarker(session_id=session_id, pm_entry_id=pm_entry_id)


def delete_marker(path: Path) -> None:
    """Remove the marker; silent when it is already gone."""
    path.unlink(missing_ok=True)
