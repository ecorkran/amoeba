"""The start gate's marker file (slice 268, D1)."""

from __future__ import annotations

import stat
from pathlib import Path

import pytest

from amoeba.operations.start_marker import (
    START_GATE_DIR_NAME,
    MarkerError,
    StartMarker,
    delete_marker,
    marker_path,
    read_marker,
    write_marker,
)

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"


def test_a_written_marker_reads_back(tmp_path: Path) -> None:
    path = write_marker(tmp_path, SESSION, "entry-1")

    assert path == tmp_path / START_GATE_DIR_NAME / f"{SESSION}.json"
    assert read_marker(path) == StartMarker(session_id=SESSION, pm_entry_id="entry-1")
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_a_second_write_replaces_the_marker(tmp_path: Path) -> None:
    write_marker(tmp_path, SESSION, "entry-1")
    path = write_marker(tmp_path, SESSION, "entry-2")

    marker = read_marker(path)
    assert marker is not None
    assert marker.pm_entry_id == "entry-2"
    assert list(path.parent.iterdir()) == [path]


def test_no_file_is_no_marker(tmp_path: Path) -> None:
    assert read_marker(marker_path(tmp_path, SESSION)) is None


@pytest.mark.parametrize(
    "content",
    [
        b"{not json",
        b"\xff\xfe\x00",
        b'["session_id", "pm_entry_id"]',
        b'{"session_id": "s1"}',
        b'{"pm_entry_id": "e1"}',
        b'{"session_id": "s1", "pm_entry_id": 3}',
    ],
)
def test_a_file_that_is_not_a_marker_is_an_error(
    tmp_path: Path, content: bytes
) -> None:
    path = marker_path(tmp_path, SESSION)
    path.parent.mkdir(parents=True)
    path.write_bytes(content)

    with pytest.raises(MarkerError):
        read_marker(path)


@pytest.mark.parametrize(
    "session_id", [None, "", "a" * 65, "../x", "a/b", "a.json", "a\n", 7]
)
def test_an_unusable_session_id_names_no_marker(
    tmp_path: Path, session_id: object
) -> None:
    with pytest.raises(MarkerError):
        marker_path(tmp_path, session_id)
    with pytest.raises(MarkerError):
        write_marker(tmp_path, session_id, "entry-1")

    assert list(tmp_path.iterdir()) == []


def test_the_longest_session_id_is_usable(tmp_path: Path) -> None:
    assert marker_path(tmp_path, "a" * 64).name == "a" * 64 + ".json"


def test_deleting_a_marker_that_is_gone_is_silent(tmp_path: Path) -> None:
    path = write_marker(tmp_path, SESSION, "entry-1")

    delete_marker(path)
    delete_marker(path)

    assert not path.exists()
