-- The browser page's sign-in (slice 380, D1, D3, D8). Times are UTC ISO-8601 text.
--
-- view_codes: one row per one-time code `amoeba view` asked for, keyed by the SHA-256
-- of the code. The row is deleted when the code is spent or expires_at passes.
--
-- view_sign_ins: one row per browser signed in, keyed by the SHA-256 of the cookie's
-- value. owner_id is copied from the code that made it, which is how the owner is
-- known with no machine. The row ends at expires_at, fixed when it is written.
--
-- Neither table keeps a code or a cookie value, only hashes. The migration only adds.

CREATE TABLE view_codes (
    code_hash  TEXT PRIMARY KEY,
    owner_id   INTEGER REFERENCES owners (owner_id),
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

CREATE TRIGGER view_codes_owner_required BEFORE INSERT ON view_codes
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'view_codes: owner_id is required; the store has no acting machine');
END;

CREATE INDEX view_codes_expires ON view_codes (expires_at);

CREATE TABLE view_sign_ins (
    sign_in_hash TEXT PRIMARY KEY,
    owner_id     INTEGER REFERENCES owners (owner_id),
    created_at   TEXT NOT NULL,
    expires_at   TEXT NOT NULL
);

CREATE TRIGGER view_sign_ins_owner_required BEFORE INSERT ON view_sign_ins
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'view_sign_ins: owner_id is required; the store has no acting machine');
END;

CREATE INDEX view_sign_ins_expires ON view_sign_ins (expires_at);
