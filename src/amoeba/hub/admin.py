"""The hub's admin commands (slice 260, D13): invite, machines, hub rm, backup;
and ``empty`` (slice 264, D5).

Each opens the store with ``open_hub_store``, which never creates one, so run on a hub
that has not finished its first start each raises ``HubStoreMissingError`` and writes
no file. ``invite`` opens the store before it reads the certificate, so a hub that never
started reports the missing store first.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from pathlib import Path

from amoeba.config.home import StateLayout
from amoeba.hub.backups import BackupKind, BackupSource, take_backup
from amoeba.hub.errors import HubStartError
from amoeba.hub.hub_config import load_hub_config
from amoeba.hub.store_open import open_hub_store
from amoeba.operations.status_machines import is_behind as is_behind_the_hub
from amoeba.store.adoption import empty_records, non_empty, record_counts
from amoeba.store.machine_invites import set_invite
from amoeba.store.machine_removal import close_machine_work
from amoeba.store.machines import (
    MachineRow,
    list_machines,
    machine_id_by_name,
    remove_machine,
)
from amoeba.wire.join_code import derive_key, format_code, new_code
from amoeba.wire.protocol import is_machine_name
from amoeba.wire.times import DOOR_VERSION


class AdminRejection(Exception):
    """The command refused the request (exit 1): a malformed name or no such machine."""


@dataclass(frozen=True)
class Invited:
    """What `invite` made: the machine's waiting code, when it ends, and whether the
    machine is new. ``address`` is the hub's, for the machine's `join` command."""

    machine: str
    is_new: bool
    address: str
    #: The code as shown to a person (``K7QM-3XRT``); stored nowhere.
    code: str
    expires_at: datetime
    #: The configured minutes a code lasts (``invite_minutes``).
    minutes: float


def _certificate_pem(layout: StateLayout) -> str:
    if not layout.hub_cert.exists():
        raise HubStartError(
            f"the hub has no certificate at {layout.hub_cert}; run `amoeba hub serve` "
            "first, which makes it on a first start"
        )
    return layout.hub_cert.read_text(encoding="utf-8")


def invite(layout: StateLayout, name: str, now: datetime) -> Invited:
    """Make the machine, or give an existing one a new code, and return the code. A
    re-invite ends the old token and any waiting code at once (270 D3).

    The code is stretched into its key before the write transaction opens, so no lock
    is held during the stretch.

    Raises:
        AdminRejection: The name is malformed.
        HubStoreMissingError: The hub has not started yet.
        HubConfigError: ``hub.yaml`` is missing or bad.
        HubStartError: The hub's certificate is missing.
    """
    if not is_machine_name(name):
        raise AdminRejection(
            f"{name!r} is not a machine name: lower-case letters, digits, '.', '_' "
            "and '-', starting with a letter or digit, at most 64 characters"
        )
    with open_hub_store(layout) as store:
        config = load_hub_config(layout.hub_file)
        pem = _certificate_pem(layout)
        code = new_code()
        key = derive_key(code, name, pem)
        expires_at = now + timedelta(minutes=config.invite_minutes)
        with store.write() as transaction:
            is_new = set_invite(transaction, name, key, expires_at, now)
    return Invited(
        name,
        is_new,
        config.address,
        format_code(code),
        expires_at,
        config.invite_minutes,
    )


def is_behind(door_version: int | None) -> bool | None:
    """Whether a machine's door version differs from the hub's (so its sessions cannot
    take a wake, 263 D6); ``None`` when none is recorded."""
    return is_behind_the_hub(door_version, DOOR_VERSION)


def machines(layout: StateLayout, now: datetime) -> list[MachineRow]:
    """Every machine: name, whether it has a token, last call and client version.

    A code whose end time has passed shows as none (270 D8); the columns stay set until
    the next invite or exchange, so this stays a read."""
    with open_hub_store(layout) as store, store.read() as transaction:
        rows = list_machines(transaction)
    return [
        replace(row, code_expires_at=None)
        if row.code_expires_at is not None and row.code_expires_at <= now
        else row
        for row in rows
    ]


def rm_machine(layout: StateLayout, name: str, now: datetime) -> None:
    """Close what waits on the machine (its open questions, undelivered answers and
    unended wakes, 262 D13), then delete it, its sessions, checkouts and kept results,
    all in one transaction.

    Raises:
        AdminRejection: There is no such machine.
    """
    with open_hub_store(layout) as store, store.write() as transaction:
        machine_id = machine_id_by_name(transaction, name)
        if machine_id is None:
            raise AdminRejection(f"no machine named {name!r}")
        close_machine_work(transaction, machine_id, name, now)
        if not remove_machine(transaction, name, now):
            raise AdminRejection(f"no machine named {name!r}")


@dataclass(frozen=True)
class Emptied:
    """What `empty` did: whether it deleted, the backup it took first, the counts.

    Without confirmation ``emptied`` is false, ``backup`` is ``None`` and ``counts``
    holds only the tables that have rows; nothing was changed.
    """

    emptied: bool
    backup: Path | None
    counts: dict[str, int]


def empty(layout: StateLayout, now: datetime, *, confirmed: bool) -> Emptied:
    """Delete every record of the hub (264 D5); machines and their tokens stay.

    Not confirmed, it only reads the counts. Confirmed, it takes one write transaction
    that holds the hub's write lock from start to end, takes a timed backup inside it,
    then deletes.

    Raises:
        HubStoreMissingError: The hub has no store.
        HubConfigError: ``hub.yaml`` is missing or bad.
        BackupError: The backup failed; nothing was deleted.
        LocalStoreClosedError: A loading mark is set (an adoption is loading); no
            backup is taken.
    """
    if not confirmed:
        with open_hub_store(layout) as store, store.read() as transaction:
            return Emptied(False, None, non_empty(record_counts(transaction)))
    with open_hub_store(layout) as store, store.write() as transaction:
        # The backup is taken with the write lock held, so no call commits between
        # it and the delete: what is deleted is exactly what the backup holds. A
        # failed backup rolls back with nothing deleted.
        made = backup(layout, now)
        deleted = empty_records(transaction)
    return Emptied(True, made, deleted)


def backup(layout: StateLayout, now: datetime) -> Path:
    """Take a timed backup now and return its directory; safe while the hub serves.

    Raises:
        HubStoreMissingError: The hub has no store to back up.
        HubConfigError: ``hub.yaml`` is missing or bad.
        BackupError: The backup failed.
    """
    open_hub_store(layout).close()
    config = load_hub_config(layout.hub_file)
    return take_backup(
        BackupKind.TIMED,
        backup_dir=config.backup_path,
        source=BackupSource(layout.store_path, layout.hub_cert, layout.hub_key),
        keep=config.backups_kept,
        now=now,
    )
