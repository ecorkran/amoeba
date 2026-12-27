"""SQL for owners, machines, kept results and the closed mark (slice 260, D12).

Values always bind with ``?``; nothing here is built from a runtime value.
"""

from __future__ import annotations

from typing import Final

SELECT_OWNER_IDS: Final = "SELECT owner_id FROM owners ORDER BY owner_id"
SELECT_MACHINE_BY_NAME: Final = (
    "SELECT machine_id, owner_id FROM machines WHERE name = ?"
)
INSERT_MACHINE_NO_TOKEN: Final = (
    "INSERT INTO machines (name, owner_id, token_hash, created_at) "
    "VALUES (?, ?, NULL, ?)"
)
# Two columns only: `set_aside._mark_of` reads a store set aside by an older release
# on a read-only connection with no migration, so there is no `reason` column yet.
SELECT_CLOSED_MARK: Final = "SELECT hub_address, closed_at FROM closed_mark"
# Read only by `Store._refuse_if_closed`, which runs on a migrated store (264 D6).
SELECT_CLOSED_MARK_REASON: Final = "SELECT hub_address, reason FROM closed_mark"
# Parameters: hub address, time, reason. The one row has the fixed key 1 (D12).
REPLACE_CLOSED_MARK: Final = (
    "INSERT OR REPLACE INTO closed_mark (mark_key, hub_address, closed_at, reason) "
    "VALUES (1, ?, ?, ?)"
)
DELETE_CLOSED_MARK: Final = "DELETE FROM closed_mark"
# Parameters: reason. Clears only a mark of that reason (264 D3).
DELETE_MARK_WITH_REASON: Final = "DELETE FROM closed_mark WHERE reason = ?"

# --- machines with a token (slice 260, D3, D8, D13) -----------------------------

SELECT_MACHINE_BY_TOKEN: Final = (
    "SELECT machine_id, owner_id FROM machines WHERE token_hash = ?"
)
# Parameters: time, client version, door version, token hash. A null version leaves
# the stored one as it was.
TOUCH_MACHINE: Final = (
    "UPDATE machines SET last_called_at = ?, "
    "client_version = COALESCE(?, client_version), "
    "door_version = COALESCE(?, door_version) WHERE token_hash = ?"
)
# Parameters: time, token hash. A session's tick or exit call (263 D6).
TOUCH_MACHINE_TIME_ONLY: Final = (
    "UPDATE machines SET last_called_at = ? WHERE token_hash = ?"
)
SELECT_MACHINES_CALLED: Final = (
    "SELECT machine_id, name, last_called_at FROM machines ORDER BY machine_id"
)
SELECT_MACHINE_NAME: Final = "SELECT name FROM machines WHERE machine_id = ?"
SELECT_MACHINES: Final = (
    "SELECT name, token_hash IS NOT NULL, last_called_at, client_version, "
    "door_version, "
    "CASE WHEN invite_key IS NULL THEN NULL ELSE invite_expires_at END, "
    "machine_id, report_problem FROM machines ORDER BY name"
)
DELETE_MACHINE_SESSIONS: Final = (
    "DELETE FROM sessions WHERE machine_id = (SELECT machine_id FROM machines "
    "WHERE name = ?)"
)
DELETE_MACHINE_RESULTS: Final = (
    "DELETE FROM call_results WHERE machine_id = (SELECT machine_id FROM machines "
    "WHERE name = ?)"
)
DELETE_MACHINE: Final = "DELETE FROM machines WHERE name = ?"
DELETE_MACHINE_RUNS: Final = (
    "DELETE FROM machine_runs WHERE machine_id = (SELECT machine_id FROM machines "
    "WHERE name = ?)"
)
DELETE_MACHINE_RULES: Final = (
    "DELETE FROM machine_rules WHERE machine_id = (SELECT machine_id FROM machines "
    "WHERE name = ?)"
)

# --- a waiting join code (slice 270, D3) ----------------------------------------

# Parameters: name, owner, time made, key, end time. A new machine has no token.
INSERT_INVITED_MACHINE: Final = (
    "INSERT INTO machines (name, owner_id, token_hash, created_at, invite_key, "
    "invite_expires_at, invite_wrong_tries) VALUES (?, ?, NULL, ?, ?, ?, 0)"
)
# Parameters: key, end time, name. Ends the old token at once and the old code too.
SET_INVITE: Final = (
    "UPDATE machines SET token_hash = NULL, invite_key = ?, invite_expires_at = ?, "
    "invite_wrong_tries = 0 WHERE name = ?"
)
# Parameters: name.
SELECT_INVITE: Final = (
    "SELECT invite_key, invite_expires_at, invite_wrong_tries FROM machines "
    "WHERE name = ?"
)
COUNT_WRONG_TRY: Final = (
    "UPDATE machines SET invite_wrong_tries = invite_wrong_tries + 1 WHERE name = ?"
)
SELECT_WRONG_TRIES: Final = "SELECT invite_wrong_tries FROM machines WHERE name = ?"
CLEAR_INVITE: Final = (
    "UPDATE machines SET invite_key = NULL, invite_expires_at = NULL, "
    "invite_wrong_tries = 0 WHERE name = ?"
)
# Parameters: now. Clears every code whose end time is at or before now.
CLEAR_EXPIRED_INVITES: Final = (
    "UPDATE machines SET invite_key = NULL, invite_expires_at = NULL, "
    "invite_wrong_tries = 0 WHERE invite_key IS NOT NULL AND invite_expires_at <= ?"
)
# Parameters: token hash, name. Sets the token and clears the code in one statement.
SPEND_INVITE: Final = (
    "UPDATE machines SET token_hash = ?, invite_key = NULL, "
    "invite_expires_at = NULL, invite_wrong_tries = 0 WHERE name = ?"
)
