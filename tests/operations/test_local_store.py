"""The local store's opener: the refusal of pre-228 state and the leftover lock file
(slice 266, D2). The joined, hub and set-aside guards are in ``test_store_guard.py``.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from store.relocate_support import seed_store

from amoeba.config.home import StateLayout
from amoeba.operations.local_store import (
    LAST_RELEASE_THAT_MOVES_STATE,
    LEFTOVER_MOVE_LOCK_NAME,
    open_state_store,
)
from amoeba.store.errors import LocalStoreClosedError, StoreError
from amoeba.wire.protocol import UPGRADE_COMMAND
from operations.layout_support import make_layout


@pytest.fixture
def layout(tmp_path: Path) -> StateLayout:
    return make_layout(tmp_path)


def _seed_old_store(layout: StateLayout) -> Path:
    assert layout.old_store is not None
    return seed_store(layout.old_store.parent)


def _contents(root: Path) -> dict[str, bytes | None]:
    """Every path under ``root``, with each file's bytes."""
    return {
        str(path.relative_to(root)): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
    }


@pytest.mark.parametrize("state_home_exists", [False, True])
def test_an_old_store_and_no_store_is_refused_and_nothing_changes(
    layout: StateLayout, tmp_path: Path, state_home_exists: bool
) -> None:
    old_store = _seed_old_store(layout)
    if state_home_exists:
        layout.state_home.mkdir(parents=True)
        (layout.state_home / LEFTOVER_MOVE_LOCK_NAME).touch()
    before = _contents(tmp_path)

    with pytest.raises(StoreError) as raised:
        open_state_store(layout)

    message = str(raised.value)
    assert str(old_store) in message
    assert f"amoeba-ai=={LAST_RELEASE_THAT_MOVES_STATE}" in message
    assert "amoeba list" in message
    assert UPGRADE_COMMAND in message
    assert _contents(tmp_path) == before


def test_an_old_store_beside_a_store_opens_the_store(layout: StateLayout) -> None:
    open_state_store(layout).close()
    old_store = _seed_old_store(layout)
    before = old_store.read_bytes()

    open_state_store(layout).close()

    assert old_store.read_bytes() == before


def test_an_old_store_beside_a_set_aside_store_names_leave(
    layout: StateLayout,
) -> None:
    _seed_old_store(layout)
    layout.state_home.mkdir(parents=True)
    (layout.state_home / "amoeba.sqlite3.set-aside-20261121T100000Z").touch()

    with pytest.raises(LocalStoreClosedError, match="amoeba leave"):
        open_state_store(layout)

    assert not layout.store_path.exists()


def test_with_no_old_store_path_a_new_store_is_made(layout: StateLayout) -> None:
    open_state_store(replace(layout, old_store=None)).close()

    assert layout.store_path.exists()


@pytest.mark.parametrize(("content", "stays"), [("", False), ("something", True)])
def test_the_leftover_move_lock_goes_only_when_it_is_empty(
    layout: StateLayout, content: str, stays: bool
) -> None:
    layout.state_home.mkdir(parents=True)
    lock = layout.state_home / LEFTOVER_MOVE_LOCK_NAME
    lock.write_text(content, encoding="utf-8")

    open_state_store(layout).close()

    assert lock.exists() is stays


def test_an_open_with_no_state_home_works(layout: StateLayout) -> None:
    assert not layout.state_home.exists()

    open_state_store(layout).close()

    assert layout.store_path.exists()
