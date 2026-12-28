"""Reading and writing the files of the replay set."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel

from amoeba.wire.atomic_file import PRIVATE_FILE_MODE
from replay.errors import ReplayError
from replay.files import SetFiles
from replay.records import Entry, Label, RunInfo, RunResult, Sample


def _bytes_of(model: BaseModel) -> bytes:
    # ASCII escapes: a transcript may hold half a character, which UTF-8 cannot.
    return json.dumps(model.model_dump(mode="json")).encode("ascii")


def _parsed[M: BaseModel](text: bytes, model: type[M]) -> M:
    """Raises ``ValueError`` for text that is no JSON or not of ``model``."""
    return model.model_validate(json.loads(text))


def _read[M: BaseModel](path: Path, model: type[M], way_out: str = "") -> M:
    """``way_out`` is what else can be done about a file that cannot be read."""
    try:
        return _parsed(path.read_bytes(), model)
    except (OSError, ValueError):
        # The error's own text could hold the entry's.
        raise ReplayError(
            f"{path} cannot be read; {way_out}`clear --yes` deletes the set without "
            "reading it"
        ) from None


def read_entry(files: SetFiles, entry_id: str) -> Entry:
    """Raises ``ReplayError``, which names the file, when it cannot be read."""
    return _read(files.entry(entry_id), Entry)


def write_entry(files: SetFiles, entry: Entry) -> None:
    files.write(files.entry(entry.id), _bytes_of(entry))


def read_label(
    files: SetFiles, entry_id: str, on_unreadable: Callable[[str], None]
) -> Label | None:
    """The entry's label; ``None`` when there is none, or none that can be read, since
    it can be made again: then ``on_unreadable`` is told the entry's id."""
    path = files.label(entry_id)
    if not path.exists():
        return None
    try:
        return _parsed(path.read_bytes(), Label)
    except (OSError, ValueError):
        on_unreadable(entry_id)  # told, and made again by the next `label`
        return None


def write_label(files: SetFiles, entry_id: str, label: Label) -> None:
    files.write(files.label(entry_id), _bytes_of(label))


def read_sample(files: SetFiles) -> Sample | None:
    """The sample; ``None`` before the first is picked."""
    return _read(files.sample, Sample) if files.sample.exists() else None


def write_sample(files: SetFiles, sample: Sample) -> None:
    files.write(files.sample, _bytes_of(sample))


def read_run(files: SetFiles, run_id: str) -> RunInfo:
    way_out = f"`clear --run {run_id} --yes` deletes this run alone, and "
    return _read(files.run_info(run_id), RunInfo, way_out)


def write_run(files: SetFiles, info: RunInfo) -> None:
    files.write(files.run_info(info.id), _bytes_of(info))


def read_results(files: SetFiles, run_id: str) -> list[RunResult]:
    """The run's results so far. A line that a killed command cut is not there."""
    path = files.results(run_id)
    if not path.exists():
        return []
    found: list[RunResult] = []
    for line in path.read_bytes().split(b"\n"):
        try:
            found.append(_parsed(line, RunResult))
        except ValueError:
            continue  # cut, or the empty end of the file: that judgement runs again
    return found


def append_result(files: SetFiles, run_id: str, result: RunResult) -> None:
    """Add one result, on the disk when this returns."""
    path = files.results(run_id)
    with open(path, "ab", opener=_private) as file:
        # The line end goes first, so one that was cut before never joins this one.
        file.write(b"\n" + _bytes_of(result))
        file.flush()


def _private(path: str, flags: int) -> int:
    return os.open(path, flags, PRIVATE_FILE_MODE)
