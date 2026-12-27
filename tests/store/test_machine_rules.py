"""Each machine's stored rules report and the claim it is stored under (slice 385, D3,
D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.callers import ActingMachine
from amoeba.store.machine_rules import (
    MachineRules,
    all_machine_rules,
    put_machine_rules,
    rules_claim_of,
)
from amoeba.store.machine_runs import claim_report, put_machine_runs, report_claim_of
from amoeba.store.store import Store

NOW = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)
LATER = NOW + timedelta(hours=1)
SECONDS = 180.0


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


@pytest.fixture
def machines(store: Store) -> tuple[ActingMachine, ActingMachine]:
    """``alpha`` and ``beta``, each with a claim on its next report."""
    with store.write() as transaction:
        owner = transaction.acting("machines").owner_id
        found: list[ActingMachine] = []
        for name in ("alpha", "beta"):
            cursor = transaction.execute(
                "INSERT INTO machines (name, owner_id, created_at) VALUES (?, ?, ?)",
                (name, owner, NOW.isoformat()),
            )
            assert cursor.lastrowid is not None
            found.append(ActingMachine(machine_id=cursor.lastrowid, owner_id=owner))
            assert claim_report(
                transaction, cursor.lastrowid, f"claim-{name}", NOW, SECONDS
            )
    return found[0], found[1]


def _claims(store: Store, machine: ActingMachine) -> tuple[str | None, str | None]:
    """The machine's claim on its runs and on its rules."""
    with store.read() as transaction:
        runs = report_claim_of(transaction, machine.machine_id)
        rules = rules_claim_of(transaction, machine.machine_id)
    return (None if runs is None else runs.claim_id), rules


def _put(store: Store, machine: ActingMachine, document: str, now: datetime) -> None:
    store.act_as(machine)
    with store.write() as transaction:
        put_machine_rules(transaction, document, now)


def test_one_claim_covers_the_runs_and_the_rules(
    store: Store, machines: tuple[ActingMachine, ActingMachine]
) -> None:
    alpha, beta = machines

    assert _claims(store, alpha) == ("claim-alpha", "claim-alpha")
    assert _claims(store, beta) == ("claim-beta", "claim-beta")


def test_each_put_replaces_the_machines_one_row(
    store: Store, machines: tuple[ActingMachine, ActingMachine]
) -> None:
    alpha, beta = machines
    _put(store, alpha, "first", NOW)
    _put(store, beta, "other", NOW)

    _put(store, alpha, "second", LATER)

    with store.read() as transaction:
        assert all_machine_rules(transaction) == (
            MachineRules(alpha.machine_id, "alpha", LATER, "second"),
            MachineRules(beta.machine_id, "beta", NOW, "other"),
        )


def test_storing_the_rules_ends_only_that_machines_claim_on_them(
    store: Store, machines: tuple[ActingMachine, ActingMachine]
) -> None:
    alpha, beta = machines

    _put(store, alpha, "{}", NOW)

    assert _claims(store, alpha) == ("claim-alpha", None)
    assert _claims(store, beta) == ("claim-beta", "claim-beta")


def test_storing_the_runs_leaves_the_claim_on_the_rules(
    store: Store, machines: tuple[ActingMachine, ActingMachine]
) -> None:
    alpha, _beta = machines
    store.act_as(alpha)

    with store.write() as transaction:
        put_machine_runs(transaction, "{}", NOW)

    assert _claims(store, alpha) == (None, "claim-alpha")


def test_a_machine_that_is_not_there_has_no_claim(store: Store) -> None:
    with store.read() as transaction:
        assert rules_claim_of(transaction, 999) is None
