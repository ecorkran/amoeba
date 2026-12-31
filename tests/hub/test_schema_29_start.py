"""A hub whose store is at schema 29 starts: its own backup, then the migration that
rebuilds the cases and the messages for the answers (slice 324; 260 D15)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from store.schema_29 import SCHEMA_TWENTY_NINE, build_schema_29_store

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
    build_schema_29_store(layout.store_path)

    prepared = prepare_start(layout, now=NOW, start_log=lambda _config: None)
    prepared.listener.close()

    (backup,) = (backup_dir / "pre-migration").glob(f"*-v{SCHEMA_TWENTY_NINE}")
    assert _version(backup / layout.store_path.name) == SCHEMA_TWENTY_NINE
    assert _version(layout.store_path) == EXPECTED_SCHEMA_VERSION
