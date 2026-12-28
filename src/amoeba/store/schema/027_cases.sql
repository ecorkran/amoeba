-- Cases: the questions the stand-in was asked to judge (slice 320, D4, D5, D6). Adds
-- only, and changes no row. Times are UTC ISO-8601 text.
--
-- cases: one row for each end of a turn that handed something to the user. It opens as
-- judging, or as for_pm when nothing is judged. It ends as settled, when Amoeba decided
-- it, or as closed: for_pm closes when the user writes in that conversation (he_wrote)
-- or when closes_at passes (aged). judging past judge_by is for_pm. A settled or closed
-- row is deleted once expires_at passes. judge_by, closes_at and expires_at are fixed on
-- the row, so a read needs no config. member_id, machine and conversation_id are not
-- references: a case outlives its session and its machine. requests and seen_entries
-- are JSON lists, and so is based_on: what the decision rests on, with its words.
-- decision_no is given once, when the case is settled, and orders the decisions.
-- pm_marker.last_seen_decision: the highest decision_no the user has read.

CREATE TABLE cases (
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
                             'decisions_stopped')),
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
    CHECK ((state IN ('for_pm', 'closed')) = (reason IS NOT NULL)),
    CHECK (state <> 'judging' OR judge_by IS NOT NULL),
    CHECK ((state = 'closed') = (closed_reason IS NOT NULL)),
    CHECK ((closed_said IS NULL AND closed_words IS NULL)
           OR closed_reason IS 'he_wrote')
);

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

ALTER TABLE pm_marker ADD COLUMN last_seen_decision INTEGER NOT NULL DEFAULT 0;

CREATE TRIGGER cases_owner_required BEFORE INSERT ON cases
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'cases: owner_id is required; the store has no acting machine');
END;
