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
#: Squadron's status text of a run that goes on (a test pins it to the listing reader's,
#: which the store may not import).
RUNNING_STATUS: Final = "running"
#: The liveness of a running run whose process is there (pinned the same way).
LIVE: Final = "live"
#: When a machine last reported, if that report has a run as running with its process
#: there. A report from before the liveness was in it does not say, and counts. A
#: document that is not JSON, or that holds something else where the runs are, has none.
#: Parameters: machine name, run id.
SELECT_RUNNING_AT: Final = (
    "SELECT machine_runs.reported_at FROM machine_runs "
    "JOIN machines ON machines.machine_id = machine_runs.machine_id, "
    "json_each(CASE WHEN json_valid(machine_runs.document) "
    "THEN machine_runs.document ELSE '{}' END, '$.open_runs') AS run "
    "WHERE machines.name = ? AND CASE WHEN run.type = 'object' "
    "THEN json_extract(run.value, '$.run_id') = ? "
    f"AND json_extract(run.value, '$.status') = '{RUNNING_STATUS}' "
    f"AND coalesce(json_extract(run.value, '$.liveness'), '{LIVE}') = '{LIVE}' END"
)
DELETE_MACHINE_RUNS_BY_ID: Final = "DELETE FROM machine_runs WHERE machine_id = ?"

# --- the claim on a machine's next report (383 D6) --------------------------------

# Parameters: the cutoff three times. True when the last claim is not newer than the
# cutoff, and the last runs or the last rules are not either: ``status`` stores runs and
# never rules, so fresh runs do not hold the rules off (385 D3).
_REPORT_DUE: Final = (
    "(machines.report_claimed_at IS NULL OR machines.report_claimed_at <= ?) "
    "AND (NOT EXISTS (SELECT 1 FROM machine_runs "
    "WHERE machine_runs.machine_id = machines.machine_id "
    "AND machine_runs.reported_at > ?) "
    "OR NOT EXISTS (SELECT 1 FROM machine_rules "
    "WHERE machine_rules.machine_id = machines.machine_id "
    "AND machine_rules.reported_at > ?))"
)
# Parameters: machine id, the cutoff three times.
SELECT_REPORT_DUE: Final = (
    f"SELECT 1 FROM machines WHERE machines.machine_id = ? AND {_REPORT_DUE}"
)
# Parameters: claim id twice, time, machine id, the cutoff three times. One claim
# covers the runs and the rules (385 D3); each part ends its own.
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
