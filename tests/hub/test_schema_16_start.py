"""A hub whose store is at schema 16 starts: its own backup, then the migration that
moves each member's program into ``memberships`` (slice 267, D9; 260 D15)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store.schema_16 import MEMBER_PROGRAMS, SCHEMA_SIXTEEN, build_schema_16_store

from amoeba.config.home import StateLayout
from amoeba.hub.certificate import make_certificate
from amoeba.hub.start import prepare_start
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION
from hub.call_support import NOW
from hub.start_support import hub_home

#: The registry's rows. A member's ``updated_at`` is left out: the hub names a
#: nameless member when it opens the store, stamping that moment.
REGISTRY = {
    "programs": "SELECT * FROM programs",
    "members": (
        "SELECT project_id, name, origin, removed_at, registered_at FROM members"
    ),
    "memberships": "SELECT * FROM memberships",
    "dependency_pairs": "SELECT * FROM dependency_pairs",
}


@pytest.fixture
def home(tmp_path: Path) -> tuple[StateLayout, Path]:
    return hub_home(tmp_path)


def _start(
    layout: StateLayout, now: datetime = NOW, from_backup: Path | None = None
) -> None:
    prepared = prepare_start(
        layout, now=now, start_log=lambda _config: None, from_backup=from_backup
    )
    prepared.listener.close()


def _query(store: Path, query: str) -> list[tuple[object, ...]]:
    with closing(sqlite3.connect(store)) as connection:
        return [tuple(row) for row in connection.execute(query).fetchall()]


def _version(store: Path) -> object:
    return _query(store, "SELECT version FROM schema_meta")[0][0]


def _registry(store: Path) -> dict[str, list[str]]:
    return {
        table: sorted(map(repr, _query(store, query)))
        for table, query in REGISTRY.items()
    }


def test_it_backs_up_migrates_and_migrates_the_backup_the_same_way(
    home: tuple[StateLayout, Path],
) -> None:
    layout, backup_dir = home
    make_certificate(layout.hub_cert, layout.hub_key)
    build_schema_16_store(layout.store_path)

    _start(layout)

    (backup,) = (backup_dir / "pre-migration").glob(f"*-v{SCHEMA_SIXTEEN}")
    assert _version(backup / layout.store_path.name) == SCHEMA_SIXTEEN
    assert _version(layout.store_path) == EXPECTED_SCHEMA_VERSION
    memberships = "SELECT member_id, program_id FROM memberships ORDER BY member_id"
    assert _query(layout.store_path, memberships) == sorted(MEMBER_PROGRAMS.items())
    migrated = _registry(layout.store_path)

    # A restore refuses a directory holding a working hub: the store is moved away.
    layout.store_path.rename(backup_dir / "moved-store.sqlite3")
    # Later: its own pre-migration backup is named by the time of the start.
    _start(layout, NOW + timedelta(minutes=1), from_backup=backup)

    assert _version(layout.store_path) == EXPECTED_SCHEMA_VERSION
    assert _registry(layout.store_path) == migrated
