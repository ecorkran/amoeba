"""``list members`` reads names, origin and checkouts from the store (261 D11, D13)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from hub.call_support import machine_with_token
from store.seed import insert_checkout
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations import list_registry
from amoeba.operations.list_registry import MembersView, members_view
from amoeba.store.errors import NoActingMachineError
from amoeba.store.machines import ActingMachine, the_owner
from amoeba.store.store import Store
from operations.set_up_support import seed_member

NOW = datetime(2026, 11, 22, 9, 0, tzinfo=UTC)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _view(store: Store) -> MembersView:
    return members_view(store, user_config(), program=None)


def _seed_two_machines(store: Store) -> tuple[ActingMachine, ActingMachine]:
    """``forge`` with a checkout and a wake command on ``local`` and on ``beta``."""
    seed_member(store, "demo", "forge-id", "forge", path="/local/forge")
    with store.write() as transaction:
        transaction.execute(
            "UPDATE checkouts SET wake_command = 'local-wake' "
            "WHERE member_id = 'forge-id'"
        )
        machine_with_token(transaction, "beta", "f" * 64, NOW)
        beta = int(
            transaction.execute(
                "SELECT machine_id FROM machines WHERE name = 'beta'"
            ).fetchone()[0]
        )
        owner = the_owner(transaction)
        local = ActingMachine(
            int(
                transaction.execute(
                    "SELECT machine_id FROM machines WHERE name = 'local'"
                ).fetchone()[0]
            ),
            owner,
        )
    store.act_as(ActingMachine(beta, owner))
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id="forge-id",
            cf_project_id="cf-beta",
            path="/beta/forge",
            wake_command="beta-wake",
            now=NOW - timedelta(days=1),
        )
    return local, ActingMachine(beta, owner)


def test_two_machines_checkouts_are_listed_and_path_is_the_calling_machines(
    store: Store,
) -> None:
    local, beta = _seed_two_machines(store)

    store.act_as(beta)
    on_beta = _view(store).members[0]
    store.act_as(local)
    on_local = _view(store).members[0]

    assert [(c.machine, c.path) for c in on_local.checkouts] == [
        ("local", "/local/forge"),
        ("beta", "/beta/forge"),
    ]
    assert (on_local.path, on_local.wake_command) == ("/local/forge", "local-wake")
    assert (on_beta.path, on_beta.wake_command) == ("/beta/forge", "beta-wake")
    assert [c.wake_command for c in on_beta.checkouts] == ["local-wake", "beta-wake"]


def test_the_owner_gets_every_checkout_and_no_wake_command(
    store: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    local, _beta = _seed_two_machines(store)
    store.act_as(local)
    for_machine = _view(store).members[0]

    def not_asked(*_args: object) -> None:
        raise AssertionError("a read for the owner asked for the calling machine's")

    monkeypatch.setattr(list_registry, "wake_command_of", not_asked)
    monkeypatch.setattr(list_registry, "first_checkout_on", not_asked)
    store.act_as_owner(local.owner_id)
    view = _view(store)
    row = view.members[0]

    assert (row.path, row.in_context_forge, row.wake_command) == (None, False, None)
    assert [(c.machine, c.path, c.wake_command) for c in row.checkouts] == [
        ("local", "/local/forge", None),
        ("beta", "/beta/forge", None),
    ]
    assert "local-wake" not in view.model_dump_json()
    assert "beta-wake" not in view.model_dump_json()
    machines_own = {"path", "in_context_forge", "wake_command", "checkouts"}
    assert row.model_dump(exclude=machines_own) == for_machine.model_dump(
        exclude=machines_own
    )


def test_with_no_caller_the_members_are_not_listed(tmp_path: Path) -> None:
    path = tmp_path / "amoeba.sqlite3"
    with open_local_store(path) as opened:
        seed_member(opened, "demo", "forge-id", "forge")
    with Store.open(path) as no_caller, pytest.raises(NoActingMachineError):
        _view(no_caller)


def test_a_member_with_no_checkout_and_one_named_by_its_id_are_both_shown(
    store: Store,
) -> None:
    seed_member(store, "demo", "5f0c1e", "5f0c1e")
    with store.write() as transaction:
        transaction.execute("DELETE FROM checkouts")

    row = _view(store).members[0]

    assert (row.name, row.project_id, row.checkouts) == ("5f0c1e", "5f0c1e", ())
    assert (row.path, row.in_context_forge) == (None, False)
