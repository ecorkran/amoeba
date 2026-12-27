"""SQL for ``machine_runs`` (slice 263, D11) and the claim on a machine's next report
(383 D6). Values bind with ``?``."""

from __future__ import annotations

from typing import Final

# Parameters: machine id, owner id, reported_at, document, reported_at, document.
PUT_MACHINE_RUNS: Final = (
    "INSERT INTO machine_runs (machine_id, owner_id, reported_at, document) "
    "VALUES (?, ?, ?, ?) ON CONFLICT (machine_id) DO UPDATE SET "
    "reported_at = excluded.reported_at, document = excluded.document"
)
_SELECT: Final = (
    "SELECT machine_runs.machine_id, machines.name, machine_runs.reported_at, "
    "machine_runs.document FROM machine_runs "
    "JOIN machines ON machines.machine_id = machine_runs.machine_id"
)
SELECT_MACHINE_RUNS: Final = f"{_SELECT} WHERE machine_runs.machine_id = ?"
SELECT_ALL_MACHINE_RUNS: Final = f"{_SELECT} ORDER BY machines.name"
DELETE_MACHINE_RUNS_BY_ID: Final = "DELETE FROM machine_runs WHERE machine_id = ?"

# --- the claim on a machine's next report (383 D6) --------------------------------

# Parameters: the cutoff twice. True when neither the last claim nor the last report is
# newer than the cutoff.
_REPORT_DUE: Final = (
    "(machines.report_claimed_at IS NULL OR machines.report_claimed_at <= ?) "
    "AND NOT EXISTS (SELECT 1 FROM machine_runs "
    "WHERE machine_runs.machine_id = machines.machine_id "
    "AND machine_runs.reported_at > ?)"
)
# Parameters: machine id, the cutoff twice.
SELECT_REPORT_DUE: Final = (
    f"SELECT 1 FROM machines WHERE machines.machine_id = ? AND {_REPORT_DUE}"
)
# Parameters: claim id twice, time, machine id, the cutoff twice. One claim covers the
# runs and the rules (385 D3); each part ends its own.
CLAIM_REPORT: Final = (
    "UPDATE machines SET report_claim_id = ?, rules_claim_id = ?, "
    "report_claimed_at = ? "
    f"WHERE machines.machine_id = ? AND {_REPORT_DUE}"
)
SELECT_REPORT_CLAIM: Final = (
    "SELECT report_claim_id, report_claimed_at FROM machines WHERE machine_id = ?"
)
# Parameters: the problem or null, machine id. The claim's time stays: it is what the
# next report's interval is counted from.
END_REPORT_CLAIM: Final = (
    "UPDATE machines SET report_claim_id = NULL, report_problem = ? "
    "WHERE machine_id = ?"
)
