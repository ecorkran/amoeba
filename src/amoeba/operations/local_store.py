"""The local store's opener and its guards (slice 266, D2; slice 260, D2).

``open_state_store`` is the only function that opens the store on a machine that is
not joined; the hub has its own opener in ``hub.store_open``.
"""

from __future__ import annotations

from amoeba.client.client_file import read_client_address
from amoeba.config.home import StateLayout
from amoeba.store.errors import HubHomeError, LocalStoreClosedError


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
