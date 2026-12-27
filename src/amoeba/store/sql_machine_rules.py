"""SQL for ``machine_rules`` and the claim its rules are stored under (slice 385, D3,
D5). Values bind with ``?``."""

from __future__ import annotations

from typing import Final

# Parameters: machine id, owner id, reported_at, document.
PUT_MACHINE_RULES: Final = (
    "INSERT INTO machine_rules (machine_id, owner_id, reported_at, document) "
    "VALUES (?, ?, ?, ?) ON CONFLICT (machine_id) DO UPDATE SET "
    "reported_at = excluded.reported_at, document = excluded.document"
)
SELECT_ALL_MACHINE_RULES: Final = (
    "SELECT machine_rules.machine_id, machines.name, machine_rules.reported_at, "
    "machine_rules.document FROM machine_rules "
    "JOIN machines ON machines.machine_id = machine_rules.machine_id "
    "ORDER BY machines.name"
)
SELECT_RULES_CLAIM: Final = "SELECT rules_claim_id FROM machines WHERE machine_id = ?"
END_RULES_CLAIM: Final = (
    "UPDATE machines SET rules_claim_id = NULL WHERE machine_id = ?"
)
