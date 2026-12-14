"""``backup_store`` (slice 228, D2 step 2)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store.errors import StoreError, StoreRelocateError
from amoeba.store.relocate import backup_store
from store.relocate_support import seed_store

SELECT_TABLE_NAMES: Final = (
    "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
)


def _rows(path: Path, statement: str) -> list[tuple[object, ...]]:
    with closing(sqlite3.connect(path)) as connection:
        return [tuple(row) for row in connection.execute(statement)]


def _all_tables(path: Path) -> dict[str, list[tuple[object, ...]]]:
    names = [str(name) for (name,) in _rows(path, SELECT_TABLE_NAMES)]
    return {name: _rows(path, f'SELECT * FROM "{name}"') for name in names}


@pytest.fixture
def target(tmp_path: Path) -> Path:
    return tmp_path / "copy.sqlite3"


def test_the_source_is_not_modified_and_the_copy_has_every_row(
    target: Path, tmp_path: Path
) -> None:
    old = seed_store(tmp_path / "source")
    before = _all_tables(old)

    backup_store(old, target)

    assert _all_tables(target) == before
    assert _all_tables(old) == before


def test_a_missing_source_raises_and_creates_no_target(
    target: Path, tmp_path: Path
) -> None:
    missing = tmp_path / "amoeba.sqlite3"

    with pytest.raises(sqlite3.Error):
        backup_store(missing, target)

    assert not target.exists()
    assert not missing.exists()


def test_a_relocate_error_is_a_store_error() -> None:
    assert issubclass(StoreRelocateError, StoreError)
