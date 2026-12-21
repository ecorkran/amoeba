"""SQL for the browser page's one-time codes and sign-ins (slice 380, D1, D3, D8).

Both tables hold SHA-256 hashes only. A row is live while its ``expires_at`` is after
the time asked about, so a row the sweep has not yet deleted is already not there.
"""

from __future__ import annotations

from typing import Final

#: Parameters: code hash, owner, created, expires.
INSERT_CODE: Final = (
    "INSERT INTO view_codes (code_hash, owner_id, created_at, expires_at) "
    "VALUES (?, ?, ?, ?)"
)
#: Parameter: code hash. Select order: owner, expires.
SELECT_CODE: Final = "SELECT owner_id, expires_at FROM view_codes WHERE code_hash = ?"
#: Parameter: code hash.
DELETE_CODE: Final = "DELETE FROM view_codes WHERE code_hash = ?"
#: Parameters: sign-in hash, owner, created, expires.
INSERT_SIGN_IN: Final = (
    "INSERT INTO view_sign_ins (sign_in_hash, owner_id, created_at, expires_at) "
    "VALUES (?, ?, ?, ?)"
)
#: Parameters: sign-in hash, time.
SELECT_LIVE_SIGN_IN: Final = (
    "SELECT owner_id FROM view_sign_ins WHERE sign_in_hash = ? AND expires_at > ?"
)
#: Parameter: the time.
DELETE_EXPIRED_CODES: Final = "DELETE FROM view_codes WHERE expires_at <= ?"
#: Parameter: the time.
DELETE_EXPIRED_SIGN_INS: Final = "DELETE FROM view_sign_ins WHERE expires_at <= ?"
#: Parameter: the time. Counts the sign-ins that `--sign-out-all` really ends.
COUNT_LIVE_SIGN_INS: Final = "SELECT COUNT(*) FROM view_sign_ins WHERE expires_at > ?"
DELETE_ALL_CODES: Final = "DELETE FROM view_codes"
DELETE_ALL_SIGN_INS: Final = "DELETE FROM view_sign_ins"
