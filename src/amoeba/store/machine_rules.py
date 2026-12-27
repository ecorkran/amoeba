"""The document each machine last reported about its rules files (slice 385, D5).

One row per machine, replaced by each report of that machine. The store holds the
document as the text it was given; the operation that reads it validates it.

``machine_runs.claim_report`` sets the claim the rules are stored under, and only
storing them ends it (D3).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from amoeba.store import sql_machine_rules
from amoeba.store.row_values import (
    decode_timestamp,
    encode_timestamp,
    integer,
    optional_text,
    text,
)
from amoeba.store.store import Transaction


@dataclass(frozen=True)
class MachineRules:
    """One machine's stored rules report."""

    machine_id: int
    machine: str
    reported_at: datetime
    document: str


def put_machine_rules(transaction: Transaction, document: str, now: datetime) -> None:
    """Store ``document`` as the acting machine's rules report, replacing its last one,
    and end the claim it was read under."""
    acting = transaction.acting("machine_rules")
    transaction.execute(
        sql_machine_rules.PUT_MACHINE_RULES,
        (acting.machine_id, acting.owner_id, encode_timestamp(now), document),
    )
    transaction.execute(sql_machine_rules.END_RULES_CLAIM, (acting.machine_id,))


def all_machine_rules(transaction: Transaction) -> tuple[MachineRules, ...]:
    """Every stored rules report, by machine name."""
    return tuple(
        MachineRules(
            machine_id=integer(row[0], "machine_rules.machine_id"),
            machine=text(row[1], "machines.name"),
            reported_at=decode_timestamp(row[2], "machine_rules.reported_at"),
            document=text(row[3], "machine_rules.document"),
        )
        for row in transaction.execute(sql_machine_rules.SELECT_ALL_MACHINE_RULES)
    )


def rules_claim_of(transaction: Transaction, machine_id: int) -> str | None:
    """The claim the machine's next rules may be stored under, or ``None``."""
    row = transaction.execute(
        sql_machine_rules.SELECT_RULES_CLAIM, (machine_id,)
    ).fetchone()
    return None if row is None else optional_text(row[0], "machines.rules_claim_id")
