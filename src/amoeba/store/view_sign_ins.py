"""One-time codes and sign-ins for the browser page (slice 380, D1, D2, D3, D8).

A code is spent once and a sign-in is only read, so using a sign-in writes nothing.
Both end by time, and ``sign_out_all`` ends them at once. The store keeps SHA-256
hashes only: ``new_secret`` makes the value the person holds, ``hash_token`` is what
is stored.
"""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import TYPE_CHECKING, Final

from amoeba.store import sql_view_sign_ins
from amoeba.store.machines import TOKEN_BYTES
from amoeba.store.row_values import decode_timestamp, encode_timestamp, integer

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

#: How long a code is good for (D1).
CODE_LIFETIME: Final = timedelta(minutes=5)


class CodeMiss(StrEnum):
    """Why a code cannot be used; the log's cause, never sent to the caller (D2)."""

    EXPIRED = "expired"
    NO_SUCH_CODE = "no_such_code"


@dataclass(frozen=True)
class CodeFound:
    """A live code and the owner it was made for."""

    owner_id: int


def new_secret() -> str:
    """A fresh code or cookie value: 256 random bits as URL-safe text."""
    return secrets.token_urlsafe(TOKEN_BYTES)


def insert_code(transaction: Transaction, code_hash: str, now: datetime) -> datetime:
    """Store a code's hash for the acting machine's owner; return when it ends."""
    owner_id = transaction.acting("view_codes").owner_id
    expires_at = now + CODE_LIFETIME
    transaction.execute(
        sql_view_sign_ins.INSERT_CODE,
        (code_hash, owner_id, encode_timestamp(now), encode_timestamp(expires_at)),
    )
    return expires_at


def find_code(
    transaction: Transaction, code_hash: str, now: datetime
) -> CodeFound | CodeMiss:
    """The code's owner, or why there is none. A spent code's row is gone, so it
    reads as ``no_such_code``."""
    row = transaction.execute(sql_view_sign_ins.SELECT_CODE, (code_hash,)).fetchone()
    if row is None:
        return CodeMiss.NO_SUCH_CODE
    if decode_timestamp(row[1], "view_codes.expires_at") <= now:
        return CodeMiss.EXPIRED
    return CodeFound(owner_id=integer(row[0], "view_codes.owner_id"))


def spend_code(transaction: Transaction, code_hash: str, now: datetime) -> int | None:
    """Read the row again, delete it, and return its owner when it had not expired.

    Run in a write transaction: of two callers with one code, the second finds no row.
    """
    found = find_code(transaction, code_hash, now)
    if found is CodeMiss.NO_SUCH_CODE:
        return None
    transaction.execute(sql_view_sign_ins.DELETE_CODE, (code_hash,))
    return None if isinstance(found, CodeMiss) else found.owner_id


def insert_sign_in(
    transaction: Transaction,
    sign_in_hash: str,
    owner_id: int,
    now: datetime,
    hours: int,
) -> datetime:
    """Store a sign-in for ``owner_id``, which was read from its code (D5).

    The one insert that takes its owner as an argument and does not ask
    ``Transaction.acting``: on a hub the transaction has no caller set.
    """
    expires_at = now + timedelta(hours=hours)
    transaction.execute(
        sql_view_sign_ins.INSERT_SIGN_IN,
        (sign_in_hash, owner_id, encode_timestamp(now), encode_timestamp(expires_at)),
    )
    return expires_at


def find_sign_in(
    transaction: Transaction, sign_in_hash: str, now: datetime
) -> int | None:
    """The owner of a sign-in that has not ended at ``now``. Writes nothing (D3)."""
    row = transaction.execute(
        sql_view_sign_ins.SELECT_LIVE_SIGN_IN, (sign_in_hash, encode_timestamp(now))
    ).fetchone()
    return None if row is None else integer(row[0], "view_sign_ins.owner_id")


def delete_expired_view(transaction: Transaction, now: datetime) -> None:
    """Delete every code and sign-in whose end has passed."""
    stamp = encode_timestamp(now)
    transaction.execute(sql_view_sign_ins.DELETE_EXPIRED_CODES, (stamp,))
    transaction.execute(sql_view_sign_ins.DELETE_EXPIRED_SIGN_INS, (stamp,))


def sign_out_all(transaction: Transaction, now: datetime) -> int:
    """Delete every code and sign-in; return how many sign-ins had not expired."""
    live = transaction.execute(
        sql_view_sign_ins.COUNT_LIVE_SIGN_INS, (encode_timestamp(now),)
    ).fetchone()
    transaction.execute(sql_view_sign_ins.DELETE_ALL_CODES)
    transaction.execute(sql_view_sign_ins.DELETE_ALL_SIGN_INS)
    return 0 if live is None else integer(live[0], "count")
