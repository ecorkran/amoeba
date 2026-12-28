"""Where the replay set is, who may use it, and how it is deleted (slice 321, D2)."""

from __future__ import annotations

import fcntl
import os
import shutil
import uuid
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from amoeba.config.home import AmoebaHomeError, installed_state_home
from amoeba.operations.here import git_root
from amoeba.wire.atomic_file import (
    PRIVATE_FILE_MODE,
    TEMPORARY_SUFFIX,
    write_through_rename,
)
from replay.errors import ReplayError

SET_DIR_NAME: Final = "replay"
_PRIVATE_DIR_MODE: Final = 0o700
_SUFFIX: Final = ".json"


@dataclass(frozen=True)
class SetFiles:
    """The paths of the set under its directory."""

    root: Path

    @property
    def entries(self) -> Path:
        return self.root / "entries"

    @property
    def labels(self) -> Path:
        return self.root / "labels"

    @property
    def runs(self) -> Path:
        return self.root / "runs"

    @property
    def sample(self) -> Path:
        return self.root / "sample.json"

    @property
    def work(self) -> Path:
        """Past repos and the directories of model calls, while a command runs."""
        return self.root / "work"

    @property
    def lock(self) -> Path:
        return self.root / "lock"

    def entry(self, entry_id: str) -> Path:
        return self.entries / f"{entry_id}{_SUFFIX}"

    def label(self, entry_id: str) -> Path:
        return self.labels / f"{entry_id}{_SUFFIX}"

    def run_info(self, run_id: str) -> Path:
        return self.runs / run_id / "run.json"

    def results(self, run_id: str) -> Path:
        return self.runs / run_id / "results.jsonl"

    def entry_ids(self) -> list[str]:
        """Every entry's id, in order."""
        return _names(self.entries)

    def label_ids(self) -> list[str]:
        return _names(self.labels)

    def run_ids(self) -> list[str]:
        """Every run's id, oldest first: an id is its start time."""
        if not self.runs.is_dir():
            return []
        return sorted(path.name for path in self.runs.iterdir() if path.is_dir())

    def write(self, path: Path, data: bytes) -> None:
        """Write a file of the set so that a reader finds all of it or none."""
        self._make(path.parent)
        write_through_rename(path, data, PRIVATE_FILE_MODE)

    def new_work_directory(self, name: str) -> Path:
        """An empty directory in ``work/`` that no other call has."""
        self._make(self.work)
        directory = self.work / name
        directory.mkdir(mode=_PRIVATE_DIR_MODE)
        return directory

    @contextmanager
    def work_directory(self, kind: str) -> Generator[Path]:
        """An empty directory in ``work/`` that is removed when the block ends."""
        directory = self.new_work_directory(f"{kind}-{uuid.uuid4().hex}")
        try:
            yield directory
        finally:
            shutil.rmtree(directory)

    def _make(self, directory: Path) -> None:
        """Make ``directory`` and those above it in the set, each private."""
        if directory != self.root:
            self._make(directory.parent)
            directory.mkdir(mode=_PRIVATE_DIR_MODE, exist_ok=True)


def _names(directory: Path) -> list[str]:
    return sorted(path.stem for path in directory.glob(f"*{_SUFFIX}"))


def set_directory() -> Path:
    """The set's directory, in the installed Amoeba's state home.

    Raises:
        ReplayError: It is inside a git checkout, or the home cannot be named.
    """
    try:
        directory = (installed_state_home() / SET_DIR_NAME).resolve()
    except AmoebaHomeError as error:
        raise ReplayError(str(error)) from error
    checkout = git_root(directory)
    if checkout is not None:
        raise ReplayError(
            f"the replay set holds private text and is never kept in a git checkout: "
            f"{directory} is in {checkout}"
        )
    return directory


@contextmanager
def open_set() -> Generator[SetFiles]:
    """The set, for this command alone. ``work/`` is empty when it opens and gone when
    it closes, and what a killed command was writing is deleted.

    Raises:
        ReplayError: The directory is refused, or another command has the set.
    """
    files = SetFiles(set_directory())
    descriptor = _take_lock(files)
    try:
        _remove(files.work)
        for unfinished in files.root.rglob(f"*{TEMPORARY_SUFFIX}"):
            unfinished.unlink()
        _remove_runs_not_begun(files)
        yield files
    finally:
        _remove(files.work)
        os.close(descriptor)


def _remove_runs_not_begun(files: SetFiles) -> None:
    """Remove the directory of a run whose command was killed before it wrote what is
    run: nothing is in it."""
    for run_id in files.run_ids():
        directory = files.runs / run_id
        if not any(directory.iterdir()):
            directory.rmdir()


def _take_lock(files: SetFiles) -> int:
    """The open lock file. The system frees it when this process ends, however it
    ends."""
    while True:
        files.root.mkdir(mode=_PRIVATE_DIR_MODE, parents=True, exist_ok=True)
        files.root.chmod(_PRIVATE_DIR_MODE)
        descriptor = os.open(files.lock, os.O_RDWR | os.O_CREAT, PRIVATE_FILE_MODE)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(descriptor)
            raise ReplayError(
                "another replay command is running; only one may at a time"
            ) from None
        if os.fstat(descriptor).st_nlink > 0:
            return descriptor
        os.close(descriptor)  # `clear` deleted the file while this one opened it


def _remove(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)


def clear_all(files: SetFiles) -> None:
    """Delete the whole set. Nothing in it is read."""
    _remove(files.root)


def clear_labels(files: SetFiles) -> None:
    """Delete the labels, and the sample and the runs that rest on them."""
    _remove(files.labels)
    files.sample.unlink(missing_ok=True)
    _remove(files.runs)


def clear_run(files: SetFiles, run_id: str) -> None:
    """Delete one run.

    Raises:
        ReplayError: There is no such run.
    """
    known_run(files, run_id)
    _remove(files.runs / run_id)


def known_run(files: SetFiles, run_id: str) -> str:
    """``run_id``, when the set has it.

    Raises:
        ReplayError: There is no such run.
    """
    if run_id not in files.run_ids():
        raise ReplayError(f"there is no run {run_id!r}")
    return run_id
