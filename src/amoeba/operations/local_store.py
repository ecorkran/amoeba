"""The local store's opener and its guards (slice 266, D2; slice 260, D2).

``open_state_store`` is the only function that opens the store on a machine that is
not joined; the hub has its own opener in ``hub.store_open``.
"""

from __future__ import annotations

import stat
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
#: The lock file releases up to the one above made for the move. An empty one in the
#: state home is deleted on open.
LEFTOVER_MOVE_LOCK_NAME: Final = ".state-move.lock"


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
        "read, and nothing was changed. Run `uv tool install "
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


def _delete_leftover_move_lock(layout: StateLayout) -> None:
    """Delete the move's lock file when it is an empty regular file."""
    lock = layout.state_home / LEFTOVER_MOVE_LOCK_NAME
    try:
        found = lock.lstat()
    except FileNotFoundError:
        # No state home yet, or no lock left behind: nothing to delete.
        return
    if stat.S_ISREG(found.st_mode) and found.st_size == 0:
        # Another process opening the store may have deleted it just now.
        lock.unlink(missing_ok=True)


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
    _delete_leftover_move_lock(layout)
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
