"""``Store.open_for_reading`` and the two read openers (slice 380, D4)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import pytest
from hub.call_support import build_rig
from operations.layout_support import make_layout
from store_open import open_local_store

from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.config.home import StateLayout
from amoeba.hub.store_open import open_hub_store_for_reading
from amoeba.operations.local_store import open_state_store_for_reading
from amoeba.store.errors import (
    HubHomeError,
    HubStoreMissingError,
    LocalStoreClosedError,
    StoreError,
    StorePermissionError,
    StoreSchemaError,
)
from amoeba.store.store import Store
from store.schema_18 import build_schema_18_store


def _make_a_store(path: Path) -> None:
    open_local_store(path).close()


def _wal_files(path: Path) -> list[Path]:
    return [other for other in path.parent.iterdir() if other.name.endswith("-wal")]


def test_an_insert_and_a_write_transaction_on_the_reading_connection_are_refused(
    tmp_path: Path,
) -> None:
    path = tmp_path / "amoeba.sqlite3"
    _make_a_store(path)

    with Store.open_for_reading(path) as store:
        with store.read() as transaction:
            with pytest.raises(StorePermissionError, match="readonly"):
                transaction.execute(
                    "INSERT INTO owners (name, created_at) VALUES ('second', 'now')"
                )
        with pytest.raises(StorePermissionError, match="readonly"):
            with store.write():
                pass


def test_a_missing_file_is_not_created(tmp_path: Path) -> None:
    path = tmp_path / "state" / "amoeba.sqlite3"

    with pytest.raises(StorePermissionError):
        Store.open_for_reading(path)

    assert not path.exists()
    assert not path.parent.exists()


def test_a_store_at_schema_18_raises_the_schema_error_and_is_left_alone(
    tmp_path: Path,
) -> None:
    path = tmp_path / "old.sqlite3"
    build_schema_18_store(path)
    before = path.read_bytes()

    with pytest.raises(StoreSchemaError, match="schema 18"):
        Store.open_for_reading(path)

    assert path.read_bytes() == before


def test_a_read_completes_while_another_connection_holds_the_write_lock(
    tmp_path: Path,
) -> None:
    path = tmp_path / "amoeba.sqlite3"
    _make_a_store(path)

    with closing(sqlite3.connect(path, isolation_level=None)) as writer:
        writer.execute("BEGIN IMMEDIATE")
        with Store.open_for_reading(path, busy_timeout_seconds=0.2) as store:
            with store.read() as transaction:
                owners = transaction.execute("SELECT COUNT(*) FROM owners").fetchone()
        writer.execute("ROLLBACK")

    assert owners[0] == 1


def test_a_reading_connection_that_closes_last_leaves_no_log_file(
    tmp_path: Path,
) -> None:
    path = tmp_path / "amoeba.sqlite3"
    writer = open_local_store(path)
    with writer.write() as transaction:
        transaction.execute(
            "INSERT INTO programs (program_id, registered_at, updated_at, owner_id) "
            "VALUES ('p', 'now', 'now', (SELECT owner_id FROM owners))"
        )
    reader = Store.open_for_reading(path)
    with reader.read() as transaction:
        transaction.execute("SELECT COUNT(*) FROM programs").fetchone()
    writer.close()
    assert _wal_files(path), "the log is still there while the reader is open"

    reader.close()

    assert _wal_files(path) == []


# --- the two read openers --------------------------------------------------------


def test_the_hub_opener_reads_an_unnamed_member_and_writes_nothing(
    tmp_path: Path,
) -> None:
    rig = build_rig(tmp_path)
    with closing(sqlite3.connect(rig.layout.store_path)) as connection:
        connection.execute("UPDATE members SET name = NULL")
        connection.commit()
    path = rig.layout.store_path
    before_bytes = path.read_bytes()
    before_rows = _all_rows(path)

    with patch("amoeba.hub.store_open.name_by_id", side_effect=AssertionError("wrote")):
        with open_hub_store_for_reading(rig.layout) as store:
            with store.read() as transaction:
                names = [r[0] for r in transaction.execute("SELECT name FROM members")]

    assert names
    assert set(names) == {None}
    assert path.read_bytes() == before_bytes
    assert _all_rows(path) == before_rows


def _all_rows(path: Path) -> dict[str, list[tuple[object, ...]]]:
    with closing(sqlite3.connect(path)) as connection:
        tables = [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%'"
            )
        ]
        return {
            table: connection.execute(f"SELECT * FROM {table}").fetchall()  # noqa: S608 - a table name from the store's own catalog
            for table in tables
        }


def test_the_hub_opener_refuses_a_client_home_and_a_missing_store(
    tmp_path: Path,
) -> None:
    layout = make_layout(tmp_path)
    with pytest.raises(HubStoreMissingError):
        open_hub_store_for_reading(layout)
    assert not layout.state_home.exists()

    write_client_file(
        layout.client_file,
        ClientFile(address="hub.example:8443", machine="a", token="t"),
    )
    with pytest.raises(LocalStoreClosedError, match="client file"):
        open_hub_store_for_reading(layout)


def test_the_state_opener_refuses_a_joined_home_with_the_client_file_message(
    tmp_path: Path,
) -> None:
    layout = _layout_with_a_store(tmp_path)
    write_client_file(
        layout.client_file,
        ClientFile(address="hub.example:8443", machine="a", token="t"),
    )

    with pytest.raises(LocalStoreClosedError, match="hub.example:8443"):
        open_state_store_for_reading(layout)


def test_the_state_opener_refuses_a_hub_home(tmp_path: Path) -> None:
    layout = _layout_with_a_store(tmp_path)
    layout.hub_file.parent.mkdir(parents=True, exist_ok=True)
    layout.hub_file.write_text("bind: 127.0.0.1\n", encoding="utf-8")

    with pytest.raises(HubHomeError):
        open_state_store_for_reading(layout)


def test_the_state_opener_refuses_a_set_aside_store_with_no_store(
    tmp_path: Path,
) -> None:
    layout = make_layout(tmp_path)
    layout.state_home.mkdir(parents=True)
    (layout.state_home / "amoeba.sqlite3.set-aside-20261121T100000Z").write_bytes(b"")

    with pytest.raises(LocalStoreClosedError, match="amoeba leave"):
        open_state_store_for_reading(layout)


def test_the_state_opener_with_no_store_says_amoeba_view_makes_it(
    tmp_path: Path,
) -> None:
    layout = make_layout(tmp_path)

    with pytest.raises(StoreError, match="amoeba view"):
        open_state_store_for_reading(layout)

    assert not layout.store_path.exists()


def test_the_state_opener_reads_without_naming_or_adding_a_machine(
    tmp_path: Path,
) -> None:
    layout = make_layout(tmp_path)
    layout.state_home.mkdir(parents=True)
    with closing(sqlite3.connect(layout.store_path)) as connection:
        from amoeba.store.migrations import migrate

        connection.isolation_level = None
        connection.execute("PRAGMA journal_mode=WAL")
        migrate(connection)

    with open_state_store_for_reading(layout) as store, store.read() as transaction:
        machines = transaction.execute("SELECT COUNT(*) FROM machines").fetchone()

    assert machines[0] == 0


def _layout_with_a_store(root: Path) -> StateLayout:
    layout = make_layout(root)
    layout.state_home.mkdir(parents=True)
    _make_a_store(layout.store_path)
    return layout
