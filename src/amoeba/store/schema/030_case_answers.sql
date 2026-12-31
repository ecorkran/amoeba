-- How a case is answered, and what Amoeba tells one session (slice 324, D3, D4, D7).
-- Times are UTC ISO-8601 text.
--
-- Justification for the rebuilds (the store contract allows one only with it): a case
-- can also end by an answer or a dismissal, whose words did not always come from a
-- record of the user's, and a notice is a fourth kind of message, with no sender and no
-- state. SQLite cannot widen a CHECK in place, and a second column for some of the
-- endings or a second table for some of the messages would split one fact in two. So
-- cases and messages are rebuilt by SQLite's documented procedure, as 025 and 029 did:
-- create the new table, copy the rows, drop the old table, rename. Each carries every
-- column, index and trigger the table has at schema 29, the owner trigger made last.
-- deliveries references messages by message_id and every id is copied; nothing
-- references cases. The runner turns foreign keys off around the transaction and runs
-- foreign_key_check before commit.
--
-- cases.needs, question and recommendation: what the judge says of a question it leaves
-- to the user; null for a case from before this and with any other verdict.
-- closed_via: the door an answer or a dismissal came through, and page for a case that
-- a message from the page closed. closed_words: the user's own words when there is a
-- closed_said, else the text that came through that door. took_recommendation: 1 only
-- for "Do this" on the page.
--
-- messages.case_id: the case a notice is about, or the one that a message of the user's
-- answers. Not a foreign key: cases and messages are pruned at their own ages.

CREATE TABLE cases_new (
    case_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_point      TEXT NOT NULL CHECK (entry_point IN ('turn_end')),
    member_id        TEXT,
    machine          TEXT NOT NULL,
    directory        TEXT NOT NULL,
    conversation_id  TEXT NOT NULL,
    asked            TEXT NOT NULL,
    message          TEXT NOT NULL,
    message_cut      INTEGER NOT NULL CHECK (message_cut IN (0, 1)),
    requests         TEXT NOT NULL,
    seen_entries     TEXT NOT NULL,
    state            TEXT NOT NULL
        CHECK (state IN ('judging', 'settled', 'for_pm', 'closed')),
    reason           TEXT
        CHECK (reason IS NULL
               OR reason IN ('left_to_pm', 'declined', 'model_failed', 'no_reply',
                             'turn_limit', 'other_hook', 'member_unknown',
                             'decisions_stopped', 'no_grant', 'unclear',
                             'check_failed')),
    detail           TEXT,
    state_changed_at TEXT NOT NULL,
    opened_at        TEXT NOT NULL,
    judge_by         TEXT,
    judged_at        TEXT,
    closes_at        TEXT NOT NULL,
    expires_at       TEXT NOT NULL,
    decision         TEXT,
    based_on         TEXT NOT NULL,
    decision_no      INTEGER,
    model            TEXT,
    cost_usd         REAL,
    seconds          REAL,
    closed_reason    TEXT
        CHECK (closed_reason IS NULL
               OR closed_reason IN ('he_wrote', 'aged', 'answered', 'dismissed')),
    closed_said      INTEGER,
    closed_words     TEXT,
    owner_id         INTEGER REFERENCES owners (owner_id),
    look_ups         TEXT NOT NULL DEFAULT '[]',
    orders           TEXT NOT NULL DEFAULT '[]',
    check_model      TEXT,
    needs            TEXT
        CHECK (needs IS NULL
               OR needs IN ('decision', 'release', 'by_hand', 'nothing')),
    question         TEXT,
    recommendation   TEXT,
    closed_via       TEXT
        CHECK (closed_via IS NULL OR closed_via IN ('cli', 'mcp', 'page')),
    took_recommendation INTEGER NOT NULL DEFAULT 0
        CHECK (took_recommendation IN (0, 1)),
    CHECK ((state IN ('for_pm', 'closed')) = (reason IS NOT NULL)),
    CHECK (state <> 'judging' OR judge_by IS NOT NULL),
    CHECK ((state = 'closed') = (closed_reason IS NOT NULL)),
    CHECK (needs IS NOT NULL OR (question IS NULL AND recommendation IS NULL)),
    -- A door goes with an answer and a dismissal, and page with a message from there.
    CHECK (((closed_reason IS 'answered' OR closed_reason IS 'dismissed')
            = (closed_via IS NOT NULL))
           OR (closed_reason IS 'he_wrote' AND closed_via IS 'page')),
    -- A record closes a case only by the user's own words.
    CHECK (closed_said IS NULL
           OR closed_reason IS 'he_wrote' OR closed_reason IS 'answered'),
    CHECK (closed_reason IS NOT 'answered'
           OR (closed_words IS NOT NULL
               AND (closed_said IS NOT NULL) = (closed_via IS 'page'))),
    CHECK (closed_words IS NULL
           OR (closed_reason IS NOT NULL AND closed_reason IS NOT 'aged')),
    CHECK (took_recommendation = 0
           OR (closed_reason IS 'answered' AND closed_via IS 'page'))
);

INSERT INTO cases_new (
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups, orders, check_model
)
SELECT
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups, orders, check_model
FROM cases;

-- A case's number is never given twice. SQLite keeps the highest number given in
-- sqlite_sequence and deletes that row with the table, so the value is kept in a
-- temporary table and put back after the rename, as 029 does.
CREATE TEMPORARY TABLE cases_highest_id AS
SELECT seq FROM sqlite_sequence WHERE name = 'cases';

DROP TABLE cases;

ALTER TABLE cases_new RENAME TO cases;

UPDATE sqlite_sequence
SET seq = max(coalesce(seq, 0),
              coalesce((SELECT max(seq) FROM cases_highest_id), 0))
WHERE name = 'cases';

INSERT INTO sqlite_sequence (name, seq)
SELECT 'cases', max(seq) FROM cases_highest_id
WHERE NOT EXISTS (SELECT 1 FROM sqlite_sequence WHERE name = 'cases')
HAVING count(*) > 0;

DROP TABLE cases_highest_id;

-- The partial indexes state their condition as store/sql_cases.py and
-- sql_activity_cases.py write it: SQLite uses one only for a query with the same words.
CREATE INDEX cases_opened ON cases (opened_at, case_id);

CREATE INDEX cases_closed ON cases (state_changed_at, case_id) WHERE state = 'closed';

CREATE UNIQUE INDEX cases_decided ON cases (decision_no)
WHERE decision_no IS NOT NULL;

CREATE INDEX cases_decided_at ON cases (judged_at) WHERE decision_no IS NOT NULL;

CREATE INDEX cases_for_pm ON cases (conversation_id) WHERE state = 'for_pm';

CREATE INDEX cases_judging ON cases (judge_by) WHERE state = 'judging';

CREATE INDEX cases_closing ON cases (closes_at) WHERE state = 'for_pm';

CREATE INDEX cases_expires ON cases (expires_at);

-- The settled cases of a session that ordered something: which of the user's words have
-- carried which action. Its condition is ORDERED in store/sql_cases.py.
CREATE INDEX cases_ordering ON cases (conversation_id)
WHERE state = 'settled' AND orders <> '[]';

-- Every case of a conversation in order: those that closed since its session last
-- worked, the answers to them, and the case before one.
CREATE INDEX cases_of_conversation ON cases (conversation_id, case_id);

CREATE TRIGGER cases_owner_required BEFORE INSERT ON cases
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'cases: owner_id is required; the store has no acting machine');
END;

CREATE TABLE messages_new (
    message_id       TEXT PRIMARY KEY,
    kind             TEXT NOT NULL
        CHECK (kind IN ('request', 'note', 'user', 'notice')),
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
    case_id          INTEGER,
    notice_event     TEXT
        CHECK (notice_event IS NULL OR notice_event IN ('aged', 'answered')),
    CHECK (
        (kind = 'request'
            AND from_member IS NOT NULL AND subject IS NOT NULL
            AND to_member IS NOT NULL AND to_program IS NULL
            AND state IS NOT NULL AND state NOT IN ('answered', 'undelivered')
            AND expires_at IS NOT NULL
            AND to_session IS NULL AND to_machine IS NULL AND question IS NULL
            AND case_id IS NULL AND notice_event IS NULL)
        OR
        (kind = 'note'
            AND from_member IS NOT NULL AND subject IS NOT NULL
            AND (to_member IS NULL) <> (to_program IS NULL)
            AND state IS NULL AND expires_at IS NULL
            AND to_session IS NULL AND to_machine IS NULL AND question IS NULL
            AND case_id IS NULL AND notice_event IS NULL)
        OR
        (kind = 'user'
            AND from_member IS NULL AND subject IS NULL
            AND to_program IS NULL AND parent_id IS NULL AND depth = 1
            AND to_member IS NOT NULL
            AND to_session IS NOT NULL AND to_machine IS NOT NULL
            AND state IS NOT NULL AND state NOT IN ('accepted', 'done', 'declined')
            AND expires_at IS NOT NULL
            AND said_id IS NOT NULL AND said_entry_uuid IS NOT NULL
            AND notice_event IS NULL)
        OR
        (kind = 'notice'
            AND from_member IS NULL AND subject IS NULL
            AND to_program IS NULL AND parent_id IS NULL AND depth = 1
            AND to_member IS NOT NULL
            AND to_session IS NOT NULL AND to_machine IS NOT NULL
            AND state IS NULL AND expires_at IS NULL
            AND said_id IS NULL AND said_entry_uuid IS NULL
            AND question IS NOT NULL
            AND case_id IS NOT NULL AND notice_event IS NOT NULL)
    )
);

INSERT INTO messages_new (
    message_id, kind, from_member, to_member, to_program, parent_id, depth, subject,
    body, state, result, result_commit, result_version, reason, accepted_at,
    created_at, state_changed_at, expires_at, owner_id, wake_wanted_at, said_id,
    said_entry_uuid, to_session, to_machine, question
)
SELECT
    message_id, kind, from_member, to_member, to_program, parent_id, depth, subject,
    body, state, result, result_commit, result_version, reason, accepted_at,
    created_at, state_changed_at, expires_at, owner_id, wake_wanted_at, said_id,
    said_entry_uuid, to_session, to_machine, question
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

-- A session's notices, newest first. Its condition is that of store/sql_notices.py.
CREATE INDEX messages_notices ON messages (to_session, created_at)
WHERE kind = 'notice';

CREATE TRIGGER messages_owner_required BEFORE INSERT ON messages
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'messages: owner_id is required; the store has no acting machine');
END;
