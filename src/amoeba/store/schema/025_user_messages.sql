-- Messages the user types to one session, and where recorded words came from
-- (slice 386, D2, D4, D5). Times are UTC ISO-8601 text.
--
-- Justification for the rebuilds (the store contract allows one only with it): the
-- user's message is a third kind of message with two states of its own and no sender,
-- and a page's words have no conversation, machine or directory. SQLite cannot widen a
-- CHECK or drop a NOT NULL in place, and a second table would split the deliveries and
-- the activity list's order in two. So messages and said_records are rebuilt by
-- SQLite's documented procedure, as 013 and 022 did: create the new table, copy the
-- rows, drop the old table, rename. Each carries every column, index and trigger the
-- table has at schema 24, the owner trigger made last. deliveries references messages
-- by message_id and every id is copied; nothing references said_records. The runner
-- turns foreign keys off around the transaction and runs foreign_key_check before
-- commit.
--
-- messages.to_session and to_machine are not foreign keys: the message outlives the
-- session, and may outlive the machine. question is the agent's line the user answered.

CREATE TABLE messages_new (
    message_id       TEXT PRIMARY KEY,
    kind             TEXT NOT NULL CHECK (kind IN ('request', 'note', 'user')),
    from_member      TEXT REFERENCES members (project_id),
    to_member        TEXT REFERENCES members (project_id),
    to_program       TEXT REFERENCES programs (program_id),
    parent_id        TEXT,
    depth            INTEGER NOT NULL CHECK (depth >= 1),
    subject          TEXT,
    body             TEXT NOT NULL,
    state            TEXT
        CHECK (state IS NULL
               OR state IN ('open', 'accepted', 'done', 'declined', 'cancelled',
                            'expired', 'answered', 'undelivered')),
    result           TEXT,
    result_commit    TEXT,
    result_version   TEXT,
    reason           TEXT,
    accepted_at      TEXT,
    created_at       TEXT NOT NULL,
    state_changed_at TEXT NOT NULL,
    expires_at       TEXT,
    owner_id         INTEGER REFERENCES owners (owner_id),
    wake_wanted_at   TEXT,
    said_id          INTEGER,
    said_entry_uuid  TEXT,
    to_session       TEXT,
    to_machine       TEXT,
    question         TEXT,
    CHECK (
        (kind = 'request'
            AND from_member IS NOT NULL AND subject IS NOT NULL
            AND to_member IS NOT NULL AND to_program IS NULL
            AND state IS NOT NULL AND state NOT IN ('answered', 'undelivered')
            AND expires_at IS NOT NULL
            AND to_session IS NULL AND to_machine IS NULL AND question IS NULL)
        OR
        (kind = 'note'
            AND from_member IS NOT NULL AND subject IS NOT NULL
            AND (to_member IS NULL) <> (to_program IS NULL)
            AND state IS NULL AND expires_at IS NULL
            AND to_session IS NULL AND to_machine IS NULL AND question IS NULL)
        OR
        (kind = 'user'
            AND from_member IS NULL AND subject IS NULL
            AND to_program IS NULL AND parent_id IS NULL AND depth = 1
            AND to_member IS NOT NULL
            AND to_session IS NOT NULL AND to_machine IS NOT NULL
            AND state IS NOT NULL AND state NOT IN ('accepted', 'done', 'declined')
            AND expires_at IS NOT NULL
            AND said_id IS NOT NULL AND said_entry_uuid IS NOT NULL)
    )
);

INSERT INTO messages_new (
    message_id, kind, from_member, to_member, to_program, parent_id, depth, subject,
    body, state, result, result_commit, result_version, reason, accepted_at,
    created_at, state_changed_at, expires_at, owner_id, wake_wanted_at, said_id,
    said_entry_uuid
)
SELECT
    message_id, kind, from_member, to_member, to_program, parent_id, depth, subject,
    body, state, result, result_commit, result_version, reason, accepted_at,
    created_at, state_changed_at, expires_at, owner_id, wake_wanted_at, said_id,
    said_entry_uuid
FROM messages;

DROP TABLE messages;

ALTER TABLE messages_new RENAME TO messages;

CREATE INDEX messages_to_member_state ON messages (to_member, state);

CREATE INDEX messages_from_member_state ON messages (from_member, state);

CREATE INDEX messages_parent ON messages (parent_id);

CREATE INDEX messages_state_expires ON messages (state, expires_at);

CREATE INDEX messages_sent ON messages (created_at, message_id);

-- The states are written as store/sql_messages.py writes ENDED_MESSAGE, the same
-- values in the same order: SQLite uses a partial index only for a query that has the
-- same condition.
CREATE INDEX messages_ended ON messages (state_changed_at, message_id)
WHERE state IN ('answered', 'cancelled', 'declined', 'done', 'expired', 'undelivered');

-- A session's messages, newest first, and the ones to close when it ends.
CREATE INDEX messages_to_session ON messages (to_session, created_at)
WHERE kind = 'user';

-- The page's key for one press of Send. Only the user's messages: a request or note
-- that names a record of the user's words holds that record's entry_uuid too.
CREATE UNIQUE INDEX messages_user_key ON messages (said_entry_uuid)
WHERE kind = 'user';

CREATE TRIGGER messages_owner_required BEFORE INSERT ON messages
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'messages: owner_id is required; the store has no acting machine');
END;

-- The session a delivery is for; null for one to every session of the member.
ALTER TABLE deliveries ADD COLUMN session_id TEXT;

CREATE TABLE said_records_new (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT,
    entry_uuid   TEXT NOT NULL,
    machine      TEXT,
    project_id   TEXT,
    directory    TEXT,
    text         TEXT NOT NULL,
    text_cut     INTEGER NOT NULL CHECK (text_cut IN (0, 1)),
    question     TEXT,
    question_cut INTEGER NOT NULL CHECK (question_cut IN (0, 1)),
    written_at   TEXT NOT NULL,
    expires_at   TEXT NOT NULL,
    owner_id     INTEGER REFERENCES owners (owner_id),
    source       TEXT NOT NULL CHECK (source IN ('session', 'page')),
    UNIQUE (session_id, entry_uuid),
    CHECK (
        (source = 'session'
            AND session_id IS NOT NULL AND machine IS NOT NULL
            AND directory IS NOT NULL)
        OR
        (source = 'page'
            AND session_id IS NULL AND machine IS NULL
            AND project_id IS NULL AND directory IS NULL)
    )
);

INSERT INTO said_records_new (
    id, session_id, entry_uuid, machine, project_id, directory, text, text_cut,
    question, question_cut, written_at, expires_at, owner_id, source
)
SELECT
    id, session_id, entry_uuid, machine, project_id, directory, text, text_cut,
    question, question_cut, written_at, expires_at, owner_id, 'session'
FROM said_records;

-- A record's number is never given twice. SQLite keeps the highest number given in
-- sqlite_sequence and deletes that row with the table, so the value is kept in a
-- temporary table and put back after the rename, as 022 does for answers.
CREATE TEMPORARY TABLE said_records_highest_id AS
SELECT seq FROM sqlite_sequence WHERE name = 'said_records';

DROP TABLE said_records;

ALTER TABLE said_records_new RENAME TO said_records;

UPDATE sqlite_sequence
SET seq = max(coalesce(seq, 0),
              coalesce((SELECT max(seq) FROM said_records_highest_id), 0))
WHERE name = 'said_records';

INSERT INTO sqlite_sequence (name, seq)
SELECT 'said_records', max(seq) FROM said_records_highest_id
WHERE NOT EXISTS (SELECT 1 FROM sqlite_sequence WHERE name = 'said_records')
HAVING count(*) > 0;

DROP TABLE said_records_highest_id;

CREATE INDEX said_records_expires ON said_records (expires_at);

CREATE INDEX said_records_place ON said_records (machine, project_id, id);

CREATE INDEX said_records_written ON said_records (written_at);

CREATE TRIGGER said_records_owner_required BEFORE INSERT ON said_records
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'said_records: owner_id is required; the store has no acting machine');
END;
