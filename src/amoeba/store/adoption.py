"""The store's table list, and what adoption and `hub empty` do with it (slice 264).

``STORE_TABLES`` names every table of the store once, with its kind. The counts, the
emptiness check and the emptying are all built from it, so their SQL composes from
module-level constants only: no table name is read from ``sqlite_master`` or from a
request and put into SQL. A test asserts the tuple holds exactly the tables of a
freshly migrated store, so a table a later migration adds fails that test until it
is listed here.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Final

from amoeba.store.errors import StoreError
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.row_values import integer, optional_integer, optional_text, text

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


class TableKind(StrEnum):
    """What a table holds, for adoption's emptiness check and `hub empty` (D2)."""

    #: The PM's records: counted, must be empty before a load, emptied by `hub empty`.
    RECORD = "record"
    #: The hub's own and kept by `hub empty`: machines, their runs, the closed mark.
    HUB_KEPT = "hub_kept"
    #: The hub's own and emptied with the records: a session refers to a member, and a
    #: machine's rules describe its checkouts.
    HUB_EMPTIED = "hub_emptied"
    #: One fixed row, never counted and never emptied.
    FIXED_ROW = "fixed_row"


STORE_TABLES: Final[tuple[tuple[str, TableKind], ...]] = (
    ("programs", TableKind.RECORD),
    ("members", TableKind.RECORD),
    ("memberships", TableKind.RECORD),
    ("checkouts", TableKind.RECORD),
    ("dependency_pairs", TableKind.RECORD),
    ("releases", TableKind.RECORD),
    ("questions", TableKind.RECORD),
    ("answers", TableKind.RECORD),
    ("standing_answers", TableKind.RECORD),
    ("messages", TableKind.RECORD),
    ("deliveries", TableKind.RECORD),
    ("message_rejections", TableKind.RECORD),
    ("said_records", TableKind.RECORD),
    ("cases", TableKind.RECORD),
    ("mandates", TableKind.RECORD),
    ("mandate_steps", TableKind.RECORD),
    ("wakes", TableKind.RECORD),
    ("machines", TableKind.HUB_KEPT),
    ("machine_runs", TableKind.HUB_KEPT),
    ("closed_mark", TableKind.HUB_KEPT),
    ("sessions", TableKind.HUB_EMPTIED),
    ("session_reports", TableKind.HUB_EMPTIED),
    ("machine_rules", TableKind.HUB_EMPTIED),
    ("call_results", TableKind.HUB_EMPTIED),
    ("adoption", TableKind.HUB_EMPTIED),
    ("view_codes", TableKind.HUB_EMPTIED),
    ("view_sign_ins", TableKind.HUB_EMPTIED),
    ("schema_meta", TableKind.FIXED_ROW),
    ("owners", TableKind.FIXED_ROW),
    ("pm_marker", TableKind.FIXED_ROW),
)

RECORD_TABLES: Final = tuple(
    name for name, kind in STORE_TABLES if kind is TableKind.RECORD
)
#: Deleted by `hub empty`: the records, and the hub's own tables that refer to them.
EMPTIED_TABLES: Final = tuple(
    name
    for name, kind in STORE_TABLES
    if kind in (TableKind.RECORD, TableKind.HUB_EMPTIED)
)

# Built from the constants above only; no value or request text enters them.
COUNT_STATEMENTS: Final = {
    name: f"SELECT COUNT(*) FROM {name}" for name in RECORD_TABLES
}
DELETE_STATEMENTS: Final = {name: f"DELETE FROM {name}" for name in EMPTIED_TABLES}
#: Foreign keys are checked once, at the commit, so the deletes need no order.
DEFER_FOREIGN_KEYS: Final = "PRAGMA defer_foreign_keys = ON"

#: The load's rename of the copy's `local` machine in the records of the user's words,
#: which hold the machine's name. Parameters: the calling machine's name, `local`.
RENAME_SAID_MACHINE: Final = "UPDATE said_records SET machine = ? WHERE machine = ?"
#: The same for the user's messages, which hold the name of the machine they were sent
#: to (386). Parameters: the calling machine's name, `local`.
RENAME_MESSAGE_MACHINE: Final = (
    "UPDATE messages SET to_machine = ? WHERE to_machine = ?"
)
#: The same for the cases (320). Parameters: the calling machine's name, `local`.
RENAME_CASE_MACHINE: Final = "UPDATE cases SET machine = ? WHERE machine = ?"
#: The same for the mandates (325). Parameters: the calling machine's name, `local`.
RENAME_MANDATE_MACHINE: Final = "UPDATE mandates SET machine = ? WHERE machine = ?"

SELECT_ADOPTION: Final = (
    "SELECT loaded_sha256, loaded_at, counts FROM adoption WHERE adoption_key = 1"
)
# Parameters: SHA-256, time, counts JSON. Run by the load on a plain connection.
INSERT_ADOPTION: Final = (
    "INSERT INTO adoption (adoption_key, loaded_sha256, loaded_at, counts) "
    "VALUES (1, ?, ?, ?)"
)
SELECT_OTHER_MACHINE: Final = "SELECT 1 FROM machines WHERE name <> ? LIMIT 1"

# --- the load's preparation of the upload (D3 step 4) ----------------------------
SELECT_HUB_MACHINES: Final = (
    "SELECT name, token_hash, created_at, last_called_at, client_version, "
    "door_version, invite_key, invite_expires_at, invite_wrong_tries "
    "FROM machines ORDER BY machine_id"
)
#: The copy's tables that describe the laptop as it was before it joined: its programs,
#: and its checkouts' rules, which its next report brings.
COPY_RUNTIME_TABLES: Final = (
    "sessions",
    "session_reports",
    "machine_runs",
    "machine_rules",
    "call_results",
    "view_codes",
    "view_sign_ins",
)
DELETE_COPY_RUNTIME: Final = tuple(
    f"DELETE FROM {name}" for name in COPY_RUNTIME_TABLES
)
# Parameters: the calling machine's name, token hash, created_at, last_called_at,
# client_version, door_version, invite_key, invite_expires_at, invite_wrong_tries
# (as the hub holds them), then the name `local`. The copy's report claims go: its
# runs and rules are not loaded, so this machine's report is due at its next call.
RENAME_LOCAL_MACHINE: Final = (
    "UPDATE machines SET name = ?, token_hash = ?, created_at = ?, "
    "last_called_at = ?, client_version = ?, door_version = ?, invite_key = ?, "
    "invite_expires_at = ?, invite_wrong_tries = ?, report_claim_id = NULL, "
    "rules_claim_id = NULL, report_claimed_at = NULL, report_problem = NULL "
    "WHERE name = ?"
)
# Parameters: name, owner, then the eight values above that follow the name (token
# hash to wrong tries).
INSERT_HUB_MACHINE: Final = (
    "INSERT INTO machines (name, owner_id, token_hash, created_at, last_called_at, "
    "client_version, door_version, invite_key, invite_expires_at, "
    "invite_wrong_tries) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)


@dataclass(frozen=True)
class HubMachine:
    """One machine row as the hub holds it, for the load to carry into the copy."""

    name: str
    token_hash: str | None
    created_at: str
    last_called_at: str | None
    client_version: str | None
    door_version: int | None
    #: A code waiting for this machine (slice 270): carried so it survives the load.
    invite_key: bytes | None
    invite_expires_at: str | None
    invite_wrong_tries: int

    @property
    def values(self) -> tuple[str | int | bytes | None, ...]:
        """The columns after the name, in ``SELECT_HUB_MACHINES`` order."""
        return (
            self.token_hash,
            self.created_at,
            self.last_called_at,
            self.client_version,
            self.door_version,
            self.invite_key,
            self.invite_expires_at,
            self.invite_wrong_tries,
        )


@dataclass(frozen=True)
class AdoptionRow:
    """The one `adoption` row: what a hub loaded, and when."""

    loaded_sha256: str
    loaded_at: str
    counts: dict[str, int]


def record_counts(transaction: Transaction) -> dict[str, int]:
    """The row count of every record table, in ``STORE_TABLES`` order."""
    return {
        name: int(transaction.execute(statement).fetchone()[0])
        for name, statement in COUNT_STATEMENTS.items()
    }


def non_empty(counts: dict[str, int]) -> dict[str, int]:
    """Only the tables that have rows."""
    return {name: count for name, count in counts.items() if count > 0}


def empty_records(transaction: Transaction) -> dict[str, int]:
    """Delete every row of every emptied table, in the caller's write transaction.

    Returns the record tables' counts it deleted. The foreign-key check is deferred
    to the commit, so the order of the deletes does not matter: every table that
    refers to a record table is emptied in the same transaction (264 D5).
    """
    deleted = record_counts(transaction)
    transaction.execute(DEFER_FOREIGN_KEYS)
    for statement in DELETE_STATEMENTS.values():
        transaction.execute(statement)
    return deleted


def read_adoption(transaction: Transaction) -> AdoptionRow | None:
    """The `adoption` row, or ``None`` when no adoption was loaded."""
    row = transaction.execute(SELECT_ADOPTION).fetchone()
    if row is None:
        return None
    counts = json.loads(text(row[2], "adoption.counts"))
    return AdoptionRow(
        loaded_sha256=text(row[0], "adoption.loaded_sha256"),
        loaded_at=text(row[1], "adoption.loaded_at"),
        counts={str(name): int(count) for name, count in counts.items()},
    )


def _optional_bytes(value: object, column: str) -> bytes | None:
    if value is None or isinstance(value, bytes):
        return value
    raise StoreError(f"{column} is not a BLOB")


def read_hub_machines(transaction: Transaction) -> list[HubMachine]:
    """Every machine the hub holds, in id order."""
    return [
        HubMachine(
            name=text(row[0], "machines.name"),
            token_hash=optional_text(row[1], "machines.token_hash"),
            created_at=text(row[2], "machines.created_at"),
            last_called_at=optional_text(row[3], "machines.last_called_at"),
            client_version=optional_text(row[4], "machines.client_version"),
            door_version=optional_integer(row[5], "machines.door_version"),
            invite_key=_optional_bytes(row[6], "machines.invite_key"),
            invite_expires_at=optional_text(row[7], "machines.invite_expires_at"),
            invite_wrong_tries=integer(row[8], "machines.invite_wrong_tries"),
        )
        for row in transaction.execute(SELECT_HUB_MACHINES).fetchall()
    ]


def holds_other_machines(transaction: Transaction) -> bool:
    """Whether the store holds a machine other than ``local``: a hub's store, or one
    that was joined, and not a laptop's to adopt (D1, Data Flow step 5)."""
    row = transaction.execute(SELECT_OTHER_MACHINE, (LOCAL_MACHINE_NAME,)).fetchone()
    return row is not None
