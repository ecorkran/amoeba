"""The local store's opener and its guards (slice 266, D2; slice 260, D2).

``open_state_store`` is the only function that opens the store on a machine that is
not joined; the hub has its own opener in ``hub.store_open``.
"""

from __future__ import annotations

import subprocess
from typing import Final

from amoeba.client.client_file import read_client_address
from amoeba.config.home import StateLayout
from amoeba.operations.naming import name_members
from amoeba.program_version import PACKAGE_NAME
from amoeba.store.errors import HubHomeError, LocalStoreClosedError, StoreError
from amoeba.store.machines import act_as_local, give_old_rows_the_machine
from amoeba.store.set_aside import set_aside_stores
from amoeba.store.store import Store
from amoeba.wire.protocol import UPGRADE_COMMAND

#: The last release that moves a store out of the config home (228 D2). The refusal
#: of old state names it, so it is never bumped with later releases.
LAST_RELEASE_THAT_MOVES_STATE: Final = "0.3.8"


def refuse_joined_or_hub_home(layout: StateLayout) -> None:
    """Refuse before any store or directory is touched (260 D2).

    A client file means this machine is joined: its store lives at the hub. A
    ``hub.yaml`` means this home is a hub's: its store is served, never written
    behind the door.

    Raises:
        LocalStoreClosedError: A client file exists; names the hub's address.
        HubHomeError: The config home holds ``hub.yaml``.
    """
    refuse_local_store_if_joined(layout)
    refuse_hub_home(layout)


def refuse_hub_home(layout: StateLayout) -> None:
    """Raise ``HubHomeError`` when the config home holds ``hub.yaml``. `adopt` calls
    it on its own, before it looks for a client file (264 D1)."""
    if layout.hub_file.exists():
        raise HubHomeError(
            f"this home is a hub's ({layout.hub_file} exists): its store is served "
            "by `amoeba hub serve`, so no other command opens it. Run ordinary "
            "commands from a machine joined to the hub"
        )


def refuse_local_store_if_joined(layout: StateLayout) -> None:
    """Raise ``LocalStoreClosedError`` naming the hub when a client file exists."""
    if layout.client_file.exists():
        address = read_client_address(layout.client_file)
        raise LocalStoreClosedError(
            f"this machine is joined to the hub at {address}, so there is no local "
            "store. Run `amoeba leave` to go back to a local store"
        )


def refuse_old_store(layout: StateLayout) -> None:
    """Refuse when the only store is where it was before slice 228. It only looks.

    A set-aside store means this machine has moved already and is joined or
    mid-join, so then nothing is refused here.

    Raises:
        StoreError: A store exists at ``layout.old_store``; names how to move it.
    """
    if layout.store_path.exists() or set_aside_stores(layout.store_path):
        return
    if layout.old_store is None or not layout.old_store.exists():
        return
    raise StoreError(
        f"the store at {layout.old_store} is from an amoeba older than this one can "
        "read, and no store was changed. Run `uv tool install "
        f"{PACKAGE_NAME}=={LAST_RELEASE_THAT_MOVES_STATE}`, then `amoeba list` once "
        f"to move it, then `{UPGRADE_COMMAND}`"
    )


def _refuse_set_aside_without_store(layout: StateLayout) -> None:
    """A set-aside store and no store: the machine is joined or mid-join (260 D4).

    Creating a store here would give the machine a second one beside the set-aside
    store, so the opener refuses and names the command that ends it.
    """
    if layout.store_path.exists():
        return
    aside = set_aside_stores(layout.store_path)
    if aside:
        raise LocalStoreClosedError(
            f"the local store was set aside at {aside[-1]} for a hub, and there is "
            "no store at "
            f"{layout.store_path}. Run `amoeba leave` to put it back"
        )


def open_state_store(layout: StateLayout) -> Store:
    """Open (and migrate) the store at the state home.

    The store acts as the machine ``local``, made on the first open (260 D12), so
    every record it inserts carries the install's one owner and machine.

    Raises:
        LocalStoreClosedError: This machine is joined, or its store was set aside.
        HubHomeError: This home is a hub's.
        StoreError: The only store is a pre-228 one.
    """
    refuse_joined_or_hub_home(layout)
    _refuse_set_aside_without_store(layout)
    refuse_old_store(layout)
    store = Store.open(layout.store_path)
    ready = False
    try:
        local = act_as_local(store)
        give_old_rows_the_machine(store, local)
        # Name the members from before migration 012 before anything reads one (261 D4).
        name_members(store, subprocess.run, subprocess.run)
        ready = True
    finally:
        # A store that cannot act as `local` or be named is closed, not handed out;
        # the failure propagates.
        if not ready:
            store.close()
    return store


def open_state_store_for_reading(layout: StateLayout) -> Store:
    """Open the local store for a page read, on a connection that cannot write (380 D4).

    The guards of ``open_state_store`` run at every read, so a machine that joins a hub
    while its loopback page is open gets the store's own message at the next read. It
    does not act as ``local``, give old rows a machine or name members: ``amoeba view``
    opens the store the ordinary way once, at its start, which does.

    Raises:
        LocalStoreClosedError: This machine is joined, or its store was set aside.
        HubHomeError: This home is a hub's.
        StoreError: The only store is a pre-228 one, or there is no store, which
            ``amoeba view`` makes.
    """
    refuse_joined_or_hub_home(layout)
    _refuse_set_aside_without_store(layout)
    refuse_old_store(layout)
    if not layout.store_path.exists():
        raise StoreError(
            f"there is no store at {layout.store_path}; `amoeba view` makes it when "
            "it starts"
        )
    return Store.open_for_reading(layout.store_path)
