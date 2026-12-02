-- Join by code (slice 270, D2, D3). Adds only: it deletes and rebuilds nothing.
--
-- A waiting join code is three columns on the machine's row, written by
-- `amoeba hub invite` and read and cleared by the hub's join exchange:
--   invite_key         the 32-byte scrypt key of the waiting code; null when none.
--   invite_expires_at  when the code ends, on the hub's clock.
--   invite_wrong_tries wrong proofs since the invite; the fifth clears the code.
-- All three are unused (null, null, 0) on a local store.

ALTER TABLE machines ADD COLUMN invite_key BLOB;
ALTER TABLE machines ADD COLUMN invite_expires_at TEXT;
ALTER TABLE machines ADD COLUMN invite_wrong_tries INTEGER NOT NULL DEFAULT 0;
