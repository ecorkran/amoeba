"""``report_release`` never runs ``cf`` while it holds the write lock (slice 227, D2).

The timing in ``test_report_release_load`` cannot see a ``cf`` call that moved inside
the transaction: a fake ``cf`` returns at once. So the fake ``cf`` here asks the
database, from a second connection with no wait, whether anyone holds the write lock
at the moment it is called.
"""

from __future__ import annotations

import subprocess
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader
from laptop_home import make_laptop_home
from operations.release_support import (
    PROVIDER_DIR,
    SettableClock,
    release_cf,
    release_deps,
)
from store.release_support import FULL_HASH, seed_members
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.names import OperationName
from amoeba.operations.report_release_models import ReportOutcome, ReportReleaseResult
from amoeba.store.vocabulary import Door
from amoeba.wiring_adopt import AdoptReport, adopt
from amoeba.wiring_gather import place_served
from load.lock_probe import write_lock_is_held


@dataclass
class LockProbingCf:
    """The release ``cf`` double, recording whether the write lock was held at each
    call."""

    database: Path
    lock_held_at_call: list[bool] = field(default_factory=lambda: [])

    def __call__(
        self, argv: Sequence[str], **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        self.lock_held_at_call.append(write_lock_is_held(self.database))
        return release_cf()(argv, **kwargs)


def test_the_probe_sees_a_held_write_lock(tmp_path: Path) -> None:
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        assert not write_lock_is_held(store.path)
        with store.write():
            assert write_lock_is_held(store.path)


def test_report_release_resolves_the_member_without_holding_the_write_lock(
    tmp_path: Path,
) -> None:
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        seed_members(store)
        cf = LockProbingCf(store.path)
        deps = release_deps(tmp_path, SettableClock(), cf=cf)

        result = place_served(
            OperationName.REPORT_RELEASE,
            store,
            {"commit": FULL_HASH, "changed": "a change", "touched": ["api"]},
            PROVIDER_DIR,
            Door.CLI,
            deps,
            lambda: user_config(),
        )

    assert isinstance(result, ReportReleaseResult)
    assert result.outcome == ReportOutcome.RECORDED
    assert cf.lock_held_at_call, "the placement's gather asks cf for the directory"
    assert not any(cf.lock_held_at_call)


def test_adopt_names_the_unnamed_member_without_holding_the_write_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The laptop home's unnamed member makes the opener call ``cf``; the stub logs
    whether the store's write lock was held at that call (slice 264, D2)."""
    home = make_laptop_home(tmp_path, monkeypatch)
    with InProcessHub(tmp_path / "hub", seeded=False) as hub:
        report = adopt(hub.address, "alpha", code_reader(hub, "alpha"))

    assert isinstance(report, AdoptReport), report
    assert home.cf_calls(), "the opener asks cf to name the unnamed member"
    assert home.cf_calls_with_the_lock_held() == []
