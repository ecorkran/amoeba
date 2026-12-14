"""The laptop home the adoption tests start from (slice 264, D8)."""

from __future__ import annotations

from pathlib import Path

import pytest
from laptop_home import (
    NAME_THE_STUB_GIVES,
    RUNTIME_TABLES,
    UNNAMED_MEMBER,
    LaptopHome,
    make_laptop_home,
)

from amoeba.config.user_config import load_user_config
from amoeba.operations.local_store import open_state_store
from amoeba.store.adoption import RECORD_TABLES


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LaptopHome:
    return make_laptop_home(tmp_path, monkeypatch)


def test_the_home_holds_a_row_in_every_record_table(home: LaptopHome) -> None:
    counts = home.counts()

    assert tuple(counts) == RECORD_TABLES
    assert all(count > 0 for count in counts.values()), counts


def test_the_home_is_not_joined_and_has_a_config_that_loads(home: LaptopHome) -> None:
    assert not home.layout.client_file.exists()
    assert not home.layout.hub_file.exists()
    load_user_config(home.config)


def test_the_local_opener_calls_cf_to_name_the_unnamed_member(
    home: LaptopHome,
) -> None:
    assert home.cf_calls() == []

    with open_state_store(home.layout) as store, store.read() as transaction:
        name = transaction.execute(
            "SELECT name FROM members WHERE project_id = ?", (UNNAMED_MEMBER,)
        ).fetchone()[0]
        runtime = {
            table: transaction.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]  # noqa: S608 - this test's own tuple
            for table in RUNTIME_TABLES
        }

    assert name == NAME_THE_STUB_GIVES
    assert home.cf_calls() == ["free list projects --json"]
    assert home.cf_calls_with_the_lock_held() == []
    assert all(count == 1 for count in runtime.values()), runtime
