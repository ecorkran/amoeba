"""The owner as a caller with no machine: what a signed-in page reads (380, D5)."""

from __future__ import annotations

from pathlib import Path

import pytest
from hub.call_support import ALPHA_TOKEN, BETA_TOKEN, build_rig
from store_open import open_local_store

from amoeba.operations.list_registry import machines_view
from amoeba.operations.status_machines import read_machines
from amoeba.store.callers import ActingOwner
from amoeba.store.errors import NoActingMachineError
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    acting_machine_name,
    the_owner,
)
from amoeba.store.store import Store

DOOR = 7


def _owner_of(store: Store) -> int:
    with store.read() as transaction:
        return the_owner(transaction)


def test_a_hub_store_read_as_the_owner_lists_every_machine_and_none_calling(
    tmp_path: Path,
) -> None:
    rig = build_rig(tmp_path)
    with rig.open_store() as store:
        store.act_as_owner(_owner_of(store))

        entries = read_machines(store, DOOR)

    assert [entry.name for entry in entries] == ["alpha", "beta"]
    assert [entry.calling for entry in entries] == [False, False]


def test_machines_view_as_the_owner_has_no_calling_row(tmp_path: Path) -> None:
    rig = build_rig(tmp_path)
    with rig.open_store() as store:
        store.act_as_owner(_owner_of(store))

        view = machines_view(store, DOOR)

    assert {line.calling for line in view.machines} == {False}
    assert {line.local for line in view.machines} == {False}


def test_a_local_store_read_as_the_owner_lists_local(tmp_path: Path) -> None:
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        store.act_as_owner(_owner_of(store))

        entries = read_machines(store, DOOR)
        view = machines_view(store, DOOR)

    assert [entry.name for entry in entries] == [LOCAL_MACHINE_NAME]
    assert entries[0].calling is False
    assert [line.local for line in view.machines] == [True]


def test_a_machine_with_no_token_is_not_listed_on_a_hub_for_a_machine_caller(
    tmp_path: Path,
) -> None:
    rig = build_rig(tmp_path)
    machine = rig.machine(BETA_TOKEN)
    assert machine is not None
    with rig.open_store() as store:
        store.act_as(machine)

        entries = read_machines(store, DOOR)

    assert {entry.name: entry.calling for entry in entries} == {
        "alpha": False,
        "beta": True,
    }


def test_with_no_caller_set_read_machines_raises(tmp_path: Path) -> None:
    rig = build_rig(tmp_path)
    with rig.open_store() as store, pytest.raises(NoActingMachineError):
        read_machines(store, DOOR)


def test_the_acting_machine_name_and_the_inserts_refuse_an_owner(
    tmp_path: Path,
) -> None:
    rig = build_rig(tmp_path)
    with rig.open_store() as store:
        owner_id = _owner_of(store)
        store.act_as_owner(owner_id)
        with store.read() as transaction:
            assert transaction.caller == ActingOwner(owner_id=owner_id)
            with pytest.raises(NoActingMachineError, match="owner"):
                acting_machine_name(transaction)
            with pytest.raises(NoActingMachineError, match="owner"):
                transaction.acting("view_codes")


def test_the_caller_accessor_never_raises(tmp_path: Path) -> None:
    rig = build_rig(tmp_path)
    machine = rig.machine(ALPHA_TOKEN)
    assert machine is not None
    with rig.open_store() as store:
        with store.read() as transaction:
            assert transaction.caller is None
        store.act_as(machine)
        with store.read() as transaction:
            assert transaction.caller == machine
