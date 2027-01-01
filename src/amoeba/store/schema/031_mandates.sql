-- The user's instruction to carry on with an initiative (slice 325). Times are UTC
-- ISO-8601 text.
--
-- mandates: one row for each time the user said to carry on. mandate_steps: one row for
-- each attempt at a phase of a slice that was claimed for one.
--
-- Justification for the rebuild of cases (the store contract allows one only with it): a
-- mandate that is held opens a case of its own, which no agent's turn did, for two new
-- reasons, and it can close because what it asked about is over. SQLite cannot widen a
-- CHECK in place, and a second column for some of the entry points, reasons or endings
-- would split one fact in two. So cases is rebuilt by SQLite's documented procedure, as
-- 030 did: create the new table, copy the rows, drop the old table, rename. It carries
-- every column, index and trigger the table has at schema 30, the owner trigger made
-- last. Nothing references cases. The runner turns foreign keys off around the
-- transaction and runs foreign_key_check before commit.
--
-- cases.mandate_id: the mandate a case is about. Not a foreign key: cases and mandates
-- are deleted at their own ages.

CREATE TABLE cases_new (
    case_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_point      TEXT NOT NULL CHECK (entry_point IN ('turn_end', 'mandate')),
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
                             'check_failed', 'mandate_held', 'mandate_ended')),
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
               OR closed_reason IN ('he_wrote', 'aged', 'answered', 'dismissed',
                                    'moved_on')),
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
    mandate_id       INTEGER,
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
           OR (closed_reason IS NOT NULL
               AND closed_reason NOT IN ('aged', 'moved_on'))),
    CHECK (took_recommendation = 0
           OR (closed_reason IS 'answered' AND closed_via IS 'page')),
    -- A case is about a mandate exactly when Amoeba opened it for one.
    CHECK ((entry_point = 'mandate') = (mandate_id IS NOT NULL)),
    CHECK ((entry_point = 'mandate')
           = (reason IS 'mandate_held' OR reason IS 'mandate_ended'))
);

INSERT INTO cases_new (
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups, orders, check_model, needs, question,
    recommendation, closed_via, took_recommendation
)
SELECT
    case_id, entry_point, member_id, machine, directory, conversation_id, asked,
    message, message_cut, requests, seen_entries, state, reason, detail,
    state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, decision,
    based_on, decision_no, model, cost_usd, seconds, closed_reason, closed_said,
    closed_words, owner_id, look_ups, orders, check_model, needs, question,
    recommendation, closed_via, took_recommendation
FROM cases;

-- A case's number is never given twice. SQLite keeps the highest number given in
-- sqlite_sequence and deletes that row with the table, so the value is kept in a
-- temporary table and put back after the rename, as 029 and 030 do.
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

-- A mandate has one open case that says why it is held, and is found by it. Its
-- condition is IS_HOLD in store/sql_cases.py.
CREATE UNIQUE INDEX cases_holding ON cases (mandate_id)
WHERE reason = 'mandate_held' AND state = 'for_pm';

CREATE TRIGGER cases_owner_required BEFORE INSERT ON cases
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'cases: owner_id is required; the store has no acting machine');
END;

-- mandates.stops: JSON list of objects: slice, phase and passed_at (null until the user
-- lifts the hold at it). conditions: JSON list of the user's words on anything else to
-- stop at. said_ids: JSON list of the records it was given with; first_said is the
-- lowest that gave none before, and words holds their texts, since a record can expire
-- first. directory: the
-- member's checkout on that machine. hold_run: the run a hold is about; it stays when
-- the user lifts the hold, and through a later hold about no run, so that the same
-- pause does not hold the mandate again. hold_also: JSON list of the other runs that
-- the question about hold_run named, kept as long as it is.
-- last_entry and last_page_said: the last of the user's words that was read, in the
-- transcript and on the page. lost_at: since when nothing was seen of the
-- session that carries it: no live session, no turn's end, and no report that the run of
-- its step goes. steps_left: as of the last look; null before the first one of a mandate
-- given on the page, where nothing has read the plan.
CREATE TABLE mandates (
    mandate_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id        TEXT NOT NULL REFERENCES members (project_id),
    initiative       INTEGER NOT NULL,
    directory        TEXT NOT NULL,
    machine          TEXT NOT NULL,
    conversation_id  TEXT NOT NULL,
    work_order       TEXT NOT NULL CHECK (work_order IN ('slices', 'phases')),
    through_phase    TEXT NOT NULL
        CHECK (through_phase IN ('design', 'tasks', 'build')),
    last_slice       INTEGER,
    stops            TEXT NOT NULL,
    conditions       TEXT NOT NULL,
    said_ids         TEXT NOT NULL,
    first_said       INTEGER NOT NULL,
    words            TEXT NOT NULL,
    given_via        TEXT NOT NULL CHECK (given_via IN ('cli', 'mcp', 'page')),
    given_at         TEXT NOT NULL,
    state            TEXT NOT NULL CHECK (state IN ('standing', 'held', 'ended')),
    hold_reason      TEXT
        CHECK (hold_reason IS NULL
               OR hold_reason IN ('stop', 'he_wrote', 'open_decisions',
                                  'review_failed', 'run_paused', 'not_moved',
                                  'not_started', 'not_in_plan', 'unnumbered',
                                  'unreadable', 'session_ended')),
    hold_detail      TEXT,
    hold_run         TEXT,
    hold_also        TEXT NOT NULL DEFAULT '[]',
    end_reason       TEXT
        CHECK (end_reason IS NULL
               OR end_reason IN ('finished', 'withdrawn', 'replaced', 'aged',
                                 'member_removed')),
    ended_via        TEXT
        CHECK (ended_via IS NULL OR ended_via IN ('cli', 'mcp', 'page')),
    state_changed_at TEXT NOT NULL,
    closes_at        TEXT NOT NULL,
    last_entry       TEXT,
    last_page_said   INTEGER,
    lost_at          TEXT,
    steps_left       INTEGER,
    owner_id         INTEGER REFERENCES owners (owner_id),
    CHECK ((state = 'held') = (hold_reason IS NOT NULL)),
    CHECK (hold_detail IS NULL OR state = 'held'),
    CHECK (hold_also = '[]' OR hold_run IS NOT NULL),
    CHECK ((state = 'ended') = (end_reason IS NOT NULL)),
    CHECK ((end_reason IS 'withdrawn') = (ended_via IS NOT NULL))
);

-- The partial indexes state their condition as store/sql_mandates.py writes it. Each of
-- the first two is a rule as well: an initiative of a member has one mandate, and so has
-- a conversation.
CREATE UNIQUE INDEX mandates_of_initiative ON mandates (member_id, initiative)
WHERE state <> 'ended';

CREATE UNIQUE INDEX mandates_of_conversation ON mandates (conversation_id)
WHERE state <> 'ended';

-- One record of the user's gives one mandate.
CREATE UNIQUE INDEX mandates_first_said ON mandates (first_said);

CREATE INDEX mandates_closing ON mandates (closes_at) WHERE state <> 'ended';

CREATE INDEX mandates_ended ON mandates (state_changed_at) WHERE state = 'ended';

CREATE TRIGGER mandates_owner_required BEFORE INSERT ON mandates
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'mandates: owner_id is required; the store has no acting machine');
END;

-- run_id: the same for an attempt that resumes a run. given: how often the step's command
-- was given.
CREATE TABLE mandate_steps (
    step_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    mandate_id  INTEGER NOT NULL REFERENCES mandates (mandate_id),
    slice       INTEGER NOT NULL,
    phase       TEXT NOT NULL CHECK (phase IN ('design', 'tasks', 'build')),
    attempt     INTEGER NOT NULL CHECK (attempt >= 1),
    run_id      TEXT NOT NULL,
    state       TEXT NOT NULL
        CHECK (state IN ('claimed', 'done', 'failed', 'left')),
    given       INTEGER NOT NULL DEFAULT 1 CHECK (given IN (1, 2)),
    claimed_at  TEXT NOT NULL,
    ended_at    TEXT,
    owner_id    INTEGER REFERENCES owners (owner_id),
    UNIQUE (mandate_id, slice, phase, attempt),
    CHECK ((state = 'claimed') = (ended_at IS NULL))
);

-- The steps of a mandate in order, its last one first of all.
CREATE INDEX mandate_steps_of_mandate ON mandate_steps (mandate_id, step_id);

CREATE UNIQUE INDEX mandate_steps_claimed ON mandate_steps (mandate_id)
WHERE state = 'claimed';

CREATE TRIGGER mandate_steps_owner_required BEFORE INSERT ON mandate_steps
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'mandate_steps: owner_id is required; the store has no acting machine');
END;
