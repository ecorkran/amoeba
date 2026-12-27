"""The activity tests' own fixtures hold what they are used for."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityEvent
from store.activity_random import RandomRows
from store.activity_support import in_order, seed_every_event
from store.activity_world import at, build_world


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def test_the_seeded_lines_have_every_event_in_the_lists_order(store: Store) -> None:
    lines = seed_every_event(store)

    assert {line.event for line in lines} == set(ActivityEvent)
    assert in_order(reversed(lines)) == lines


def test_random_rows_have_every_event_and_shared_times(store: Store) -> None:
    build_world(store)

    lines = RandomRows(store, seed=1).add(120, at(0))

    assert {line.event for line in lines} == set(ActivityEvent)
    assert len({line.identity for line in lines}) == len(lines)
    assert len({line.at for line in lines}) < len(lines) / 4
