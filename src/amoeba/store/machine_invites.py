"""A machine's waiting join code (slice 270, D3).

``amoeba hub invite`` sets one with ``set_invite``; the hub's join exchange reads it
with ``read_invite``, counts wrong proofs, and clears it or spends it. Every function
runs in the caller's transaction. The key is the stretched code (``wire/join_code``),
never the code itself.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_machines
from amoeba.store.errors import StoreError
from amoeba.store.machines import the_owner
from amoeba.store.row_values import (
    encode_timestamp,
    integer,
    optional_timestamp,
)

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


@dataclass(frozen=True)
class MachineInvite:
    """The code columns of one machine; ``key`` is ``None`` when no code waits."""

    key: bytes | None
    expires_at: datetime | None
    wrong_tries: int


def set_invite(
    transaction: Transaction,
    name: str,
    key: bytes,
    expires_at: datetime,
    now: datetime,
) -> bool:
    """Make the machine with a waiting code, or replace an existing one's code.

    An existing machine's token hash is nulled (the old token ends at once, 260), and
    its key, end time and wrong tries are overwritten, so an earlier code no longer
    matches. Returns whether the machine is new.
    """
    end = encode_timestamp(expires_at)
    if transaction.execute(sql_machines.SELECT_MACHINE_BY_NAME, (name,)).fetchone():
        transaction.execute(sql_machines.SET_INVITE, (key, end, name))
        return False
    transaction.execute(
        sql_machines.INSERT_INVITED_MACHINE,
        (name, the_owner(transaction), encode_timestamp(now), key, end),
    )
    return True


def read_invite(transaction: Transaction, name: str) -> MachineInvite | None:
    """The machine's code columns, or ``None`` when there is no such machine."""
    row = transaction.execute(sql_machines.SELECT_INVITE, (name,)).fetchone()
    if row is None:
        return None
    key = row[0]
    if key is not None and not isinstance(key, bytes):
        raise StoreError("machines.invite_key is not a BLOB")
    return MachineInvite(
        key=key,
        expires_at=optional_timestamp(row[1], "machines.invite_expires_at"),
        wrong_tries=integer(row[2], "machines.invite_wrong_tries"),
    )


def count_wrong_try(transaction: Transaction, name: str) -> int:
    """Add one wrong try to the machine and return the new count."""
    transaction.execute(sql_machines.COUNT_WRONG_TRY, (name,))
    row = transaction.execute(sql_machines.SELECT_WRONG_TRIES, (name,)).fetchone()
    if row is None:
        raise StoreError(f"no machine named {name!r} to count a wrong try for")
    return integer(row[0], "machines.invite_wrong_tries")


def clear_invite(transaction: Transaction, name: str) -> None:
    """End the waiting code: key and end time null, tries 0."""
    transaction.execute(sql_machines.CLEAR_INVITE, (name,))


def clear_expired_invites(transaction: Transaction, now: datetime) -> None:
    """End every waiting code whose time has passed, so no key outlives its code.

    A code nobody tries is otherwise never cleared; the hub runs this in each call's
    scope, as it deletes kept results that have expired.
    """
    transaction.execute(sql_machines.CLEAR_EXPIRED_INVITES, (encode_timestamp(now),))


def spend_invite(transaction: Transaction, name: str, token_hash: str) -> None:
    """Set the machine's token hash and clear its code, in one statement."""
    transaction.execute(sql_machines.SPEND_INVITE, (token_hash, name))
