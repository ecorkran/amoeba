-- What a decision orders, and the model that checked it (slice 323, D4, D7).
--
-- Justification for the rebuild (the store contract allows one only with it): a case is
-- the user's for three reasons more, and SQLite cannot widen the CHECK on reason in
-- place. A second column for some of the reasons would split one fact in two. So cases
-- is rebuilt by SQLite's documented procedure, as 022 and 025 did: create the new
-- table, copy the rows, drop the old table, rename. It carries every column, index and
-- trigger the table has at schema 28, the owner trigger made last. Nothing references
-- cases. The runner turns foreign keys off around the transaction and runs
-- foreign_key_check before commit.
--
-- orders: a JSON list, one entry for each guarded action the decision orders: action,
-- on, amount_usd, limit_usd, grant (what allows it, or null) and missing (why nothing
-- does, or null). A case from before this has none. It is read only for one case's own
-- record and for the uses of a session's words, never for a list of cases.
-- check_model: the model that checked the decision; null for a case that is not judged
-- or is from before this.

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
        CHECK (closed_reason IS NULL OR closed_reason IN ('he_wrote', 'aged')),
    closed_said      INTEGER,
    closed_words     TEXT,
    owner_id         INTEGER REFERENCES owners (owner_id),
    look_ups         TEXT NOT NULL DEFAULT '[]',
    orders           TEXT NOT NULL DEFAULT '[]',
    check_model      TEXT,
    CHECK ((state IN ('for_pm', 'closed')) = (reason IS NOT NULL)),
    CHECK (state <> 'judging' OR judge_by IS NOT NULL),
    CHECK ((state = 'closed') = (closed_reason IS NOT NULL)),
    CHECK ((closed_said IS NULL AND closed_words IS NULL)
           OR closed_reason IS 'he_wrote')
);

INSERT INTO cases_new (
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups
)
SELECT
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups
FROM cases;

-- A case's number is never given twice. SQLite keeps the highest number given in
-- sqlite_sequence and deletes that row with the table, so the value is kept in a
-- temporary table and put back after the rename, as 025 does for said_records.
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

CREATE TRIGGER cases_owner_required BEFORE INSERT ON cases
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'cases: owner_id is required; the store has no acting machine');
END;
