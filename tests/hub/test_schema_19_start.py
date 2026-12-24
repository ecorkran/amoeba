"""A hub whose store is at schema 19 starts: its own backup, then the migration that
adds the session reports (slice 381; 260 D15)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from store.schema_19 import SCHEMA_NINETEEN, build_schema_19_store

from amoeba.config.home import StateLayout
from amoeba.hub.certificate import make_certificate
from amoeba.hub.start import prepare_start
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION
from hub.call_support import NOW
from hub.start_support import hub_home


@pytest.fixture
def home(tmp_path: Path) -> tuple[StateLayout, Path]:
    return hub_home(tmp_path)


def _version(store: Path) -> object:
    with closing(sqlite3.connect(store)) as connection:
        return connection.execute("SELECT version FROM schema_meta").fetchone()[0]


def test_it_backs_up_then_migrates(home: tuple[StateLayout, Path]) -> None:
    layout, backup_dir = home
    make_certificate(layout.hub_cert, layout.hub_key)
    build_schema_19_store(layout.store_path)

    prepared = prepare_start(layout, now=NOW, start_log=lambda _config: None)
    prepared.listener.close()

    (backup,) = (backup_dir / "pre-migration").glob(f"*-v{SCHEMA_NINETEEN}")
    assert _version(backup / layout.store_path.name) == SCHEMA_NINETEEN
    assert _version(layout.store_path) == EXPECTED_SCHEMA_VERSION
