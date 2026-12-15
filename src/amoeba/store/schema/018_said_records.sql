-- The user's words on record (slice 271, D5). Times are UTC ISO-8601 text.
--
-- said_records: one row per entry of the user's in a session's transcript: what they
-- typed or chose, the agent's text before it, and where and when. A row is written
-- once and deleted when expires_at passes. The machine and project are kept as text,
-- so a record outlives both until it expires.
--
-- messages keeps the number and the entry id of the record it names, with no foreign
-- key: a message outlives the record. The migration only adds.

CREATE TABLE said_records (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL,
    entry_uuid   TEXT NOT NULL,
    machine      TEXT NOT NULL,
    project_id   TEXT,
    directory    TEXT NOT NULL,
    text         TEXT NOT NULL,
    text_cut     INTEGER NOT NULL CHECK (text_cut IN (0, 1)),
    question     TEXT,
    question_cut INTEGER NOT NULL CHECK (question_cut IN (0, 1)),
    written_at   TEXT NOT NULL,
    expires_at   TEXT NOT NULL,
    owner_id     INTEGER REFERENCES owners (owner_id),
    UNIQUE (session_id, entry_uuid)
);

CREATE TRIGGER said_records_owner_required BEFORE INSERT ON said_records
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'said_records: owner_id is required; the store has no acting machine');
END;

CREATE INDEX said_records_expires ON said_records (expires_at);

CREATE INDEX said_records_place ON said_records (machine, project_id, id);

ALTER TABLE messages ADD COLUMN said_id INTEGER;

ALTER TABLE messages ADD COLUMN said_entry_uuid TEXT;
