-- Answers from the page, and each machine's report of its runs (slice 383, D5, D6).
-- Times are UTC ISO-8601 text.
--
-- Justification for the rebuild (the store contract allows one only with it): a third
-- door means widening answers.via's CHECK list, and SQLite cannot change a CHECK in
-- place. A second column for one value would split one fact in two. So answers is
-- rebuilt by SQLite's documented procedure, as 003, 008 and 013 rebuilt questions:
-- create the new table, copy the rows, drop the old table, rename. It carries every
-- column the table has at schema 21 and 011's owner trigger, which is made last. No
-- migration defines an index on answers, and no table references it. The runner turns
-- foreign keys off around the transaction and runs foreign_key_check before commit.
--
-- An answer's number is never given twice, even after `amoeba hub empty`. SQLite keeps
-- the highest number given in sqlite_sequence and deletes that row with the table, so
-- the value is kept in a temporary table and put back after the rename.
--
-- machines.report_claim_id and report_claimed_at: the claim of the one process that is
-- reading this machine's Squadron runs. report_problem: why its last report gave none.

CREATE TABLE answers_new (
    seq                INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id             TEXT NOT NULL,
    paused_at          TEXT NOT NULL,
    answered_by        TEXT NOT NULL CHECK (answered_by IN ('answerer', 'pm')),
    answer             TEXT NOT NULL,
    recorded_at        TEXT NOT NULL,
    resume_outcome     TEXT
        CHECK (resume_outcome IS NULL
               OR resume_outcome IN ('resumed', 'refused', 'not_delivered')),
    cited              TEXT,
    resume_detail      TEXT,
    resume_log         TEXT,
    resume_at          TEXT,
    retracted_at       TEXT,
    retract_reason     TEXT,
    resume_started_at  TEXT,
    via                TEXT CHECK (via IN ('cli', 'mcp', 'page')),
    owner_id           INTEGER REFERENCES owners (owner_id),
    resume_claim_id    TEXT,
    resume_start_count INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (run_id, paused_at) REFERENCES questions (run_id, paused_at)
);

INSERT INTO answers_new (
    seq, run_id, paused_at, answered_by, answer, recorded_at, resume_outcome, cited,
    resume_detail, resume_log, resume_at, retracted_at, retract_reason,
    resume_started_at, via, owner_id, resume_claim_id, resume_start_count
)
SELECT
    seq, run_id, paused_at, answered_by, answer, recorded_at, resume_outcome, cited,
    resume_detail, resume_log, resume_at, retracted_at, retract_reason,
    resume_started_at, via, owner_id, resume_claim_id, resume_start_count
FROM answers;

CREATE TEMPORARY TABLE answers_highest_seq AS
SELECT seq FROM sqlite_sequence WHERE name = 'answers';

DROP TABLE answers;

ALTER TABLE answers_new RENAME TO answers;

-- sqlite_sequence has no unique key, so its row is updated, and inserted only when
-- the copy made none.
UPDATE sqlite_sequence
SET seq = max(coalesce(seq, 0),
              coalesce((SELECT max(seq) FROM answers_highest_seq), 0))
WHERE name = 'answers';

INSERT INTO sqlite_sequence (name, seq)
SELECT 'answers', max(seq) FROM answers_highest_seq
WHERE NOT EXISTS (SELECT 1 FROM sqlite_sequence WHERE name = 'answers')
HAVING count(*) > 0;

DROP TABLE answers_highest_seq;

CREATE TRIGGER answers_owner_required BEFORE INSERT ON answers
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'answers: owner_id is required; the store has no acting machine');
END;

ALTER TABLE machines ADD COLUMN report_claim_id TEXT;

ALTER TABLE machines ADD COLUMN report_claimed_at TEXT;

ALTER TABLE machines ADD COLUMN report_problem TEXT;
