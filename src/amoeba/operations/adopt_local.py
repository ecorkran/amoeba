"""The laptop's side of ``amoeba adopt`` (slice 264, D1 and Data Flow steps 5 to 8).

``check_laptop`` looks at the laptop and writes nothing. ``hand_over`` opens the local
store, holds its write lock, copies it, sends the copy through the injected ``upload``
and, in the transaction that holds the lock, writes the closed mark that names the hub.
The one commit that sets the mark also releases the lock, so no write can come between
the hub's reply and the mark. Any failure before that commit rolls back: nothing is
marked, and the copy is deleted whatever happens.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Final

from amoeba.client.client_file import read_client_address
from amoeba.config.home import StateLayout
from amoeba.operations.local_store import (
    open_state_store,
    refuse_hub_home,
    refuse_old_store,
)
from amoeba.store.adoption import holds_other_machines, record_counts
from amoeba.store.errors import AdoptStoreError
from amoeba.store.machines import write_closed_mark
from amoeba.store.relocate import SIDECAR_SUFFIXES, backup_store
from amoeba.store.set_aside import closed_mark_address, set_aside_stores
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.atomic_file import PRIVATE_FILE_MODE
from amoeba.wire.protocol import RefusalCode

#: How much of the copy is read for each step of its SHA-256.
HASH_CHUNK_BYTES: Final = 1024 * 1024
JOIN_COMMAND: Final = "`amoeba join <address> --id <machine>`"
JOIN_SET_ASIDE_COMMAND: Final = (
    "`amoeba join <address> --id <machine> --set-aside-local`"
)
LEAVE_COMMAND: Final = "`amoeba leave`"


class AdoptRejectCode(StrEnum):
    """Why `adopt` was rejected (exit 1): the laptop's three, and the hub's two."""

    ALREADY_JOINED = "already_joined"
    NO_STORE = "no_store"
    STORE_CLOSED = "store_closed"
    HUB_NOT_EMPTY = RefusalCode.HUB_NOT_EMPTY.value
    SCHEMA_DIFFERS = RefusalCode.SCHEMA_DIFFERS.value


@dataclass(frozen=True)
class AdoptRejected:
    """A rejection: a code and the message that names the way on."""

    code: AdoptRejectCode
    message: str


@dataclass(frozen=True)
class AdoptHooks:
    """Seams for tests to cut `adopt` off; production passes none (264 D8)."""

    #: Called once the hub has answered `loaded`, before the mark is written.
    after_upload_reply: Callable[[], None] | None = None
    #: Called once the mark is committed and the lock released.
    after_mark: Callable[[], None] | None = None


@dataclass(frozen=True)
class HandOver:
    """What `hand_over` did: the counts it sent and the hub's answer."""

    counts: dict[str, int]
    upload: dict[str, object]


#: Sends the copy: the file, its SHA-256 and its counts; returns the hub's result.
Upload = Callable[[Path, str, dict[str, int]], dict[str, object]]


def check_laptop(layout: StateLayout) -> AdoptRejected | None:
    """D1 rows 1 to 4 in order; ``None`` when the laptop may go on. Writes nothing.

    Raises:
        HubHomeError: The home is a hub's (row 1).
        StoreError: The only store is a pre-228 one, so it cannot be adopted yet.
    """
    refuse_hub_home(layout)
    if layout.client_file.exists():
        hub = read_client_address(layout.client_file)
        return AdoptRejected(
            AdoptRejectCode.ALREADY_JOINED,
            f"this machine is already joined to the hub at {hub}; run "
            f"{LEAVE_COMMAND} first. A new token for a joined machine is "
            f"{JOIN_COMMAND}",
        )
    if not layout.store_path.exists():
        refuse_old_store(layout)
        return AdoptRejected(AdoptRejectCode.NO_STORE, _no_store_message(layout))
    hub = closed_mark_address(layout.store_path)
    if hub is not None:
        return AdoptRejected(
            AdoptRejectCode.STORE_CLOSED,
            f"the store at {layout.store_path} was handed over to the hub at {hub}. "
            f"{JOIN_SET_ASIDE_COMMAND} finishes joining that hub; {LEAVE_COMMAND} "
            "puts the machine back on this store",
        )
    return None


def _no_store_message(layout: StateLayout) -> str:
    text = f"there is no store at {layout.store_path}, so there is nothing to adopt; "
    aside = set_aside_stores(layout.store_path)
    if aside:
        return (
            f"{text}{aside[-1]} is a store set aside by an earlier join, and "
            f"{LEAVE_COMMAND} puts it back. To join a hub with no records of "
            f"your own, run {JOIN_COMMAND}"
        )
    return f"{text}to join a hub, run {JOIN_COMMAND}"


def delete_adoption_copy(copy_path: Path) -> list[Path]:
    """Delete the copy and its side files; returns what was there."""
    removed: list[Path] = []
    for candidate in (
        copy_path,
        *(Path(f"{copy_path}{suffix}") for suffix in SIDECAR_SUFFIXES),
    ):
        if candidate.exists():
            candidate.unlink()
            removed.append(candidate)
    return removed


def _sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(HASH_CHUNK_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def _make_copy(store_path: Path, copy_path: Path) -> str:
    """Copy the store to ``copy_path`` (mode 0600) on a read-only second connection
    and return the file's SHA-256. Any failure names the copy's path."""
    delete_adoption_copy(copy_path)
    try:
        descriptor = os.open(
            copy_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, PRIVATE_FILE_MODE
        )
        os.close(descriptor)
        backup_store(store_path, copy_path)
        return _sha256_of(copy_path)
    except (sqlite3.Error, OSError) as error:
        raise AdoptStoreError(
            f"cannot copy the store at {store_path} to {copy_path}: {error}"
        ) from error


def hand_over(
    layout: StateLayout,
    hub_address: str,
    upload: Upload,
    now: datetime,
    hooks: AdoptHooks = AdoptHooks(),  # noqa: B008  frozen, no state to share
) -> HandOver:
    """Data Flow steps 5 to 8: open, lock, count, copy, upload, mark.

    Raises:
        AdoptStoreError: There is no store, it holds other machines, or the copy or
            its hash failed.
        LocalStoreClosedError: The store was marked meanwhile.
        StoreError, ContextForgeError: From the opener, which names members.
        Whatever ``upload`` raises: the lock is released and nothing is marked.
    """
    if not layout.store_path.exists():
        raise AdoptStoreError(f"there is no store at {layout.store_path} to adopt")
    with open_state_store(layout) as store:
        try:
            with store.write() as transaction:
                if holds_other_machines(transaction):
                    raise AdoptStoreError(
                        f"the store at {layout.store_path} already holds other "
                        "machines and cannot be adopted"
                    )
                counts = record_counts(transaction)
                sha256 = _make_copy(layout.store_path, layout.adoption_copy)
                result = upload(layout.adoption_copy, sha256, counts)
                if hooks.after_upload_reply is not None:
                    hooks.after_upload_reply()
                write_closed_mark(
                    transaction, hub_address, now, ClosedMarkReason.HANDED_OVER
                )
        finally:
            delete_adoption_copy(layout.adoption_copy)
    if hooks.after_mark is not None:
        hooks.after_mark()
    return HandOver(counts=counts, upload=result)
