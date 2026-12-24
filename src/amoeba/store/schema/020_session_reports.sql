-- What each session says it is doing (slice 381, D1, D2, D4, D9). Times are UTC
-- ISO-8601 text.
--
-- session_reports: one row per report, written once and never changed. A session's
-- state is its newest row, the one with the highest report_id. The member and the
-- machine's name are copied when it is written, so a row can be read once its session
-- is gone; for the same reason session_id has no foreign key.
--
-- sessions.client_process is the process id of the client that started the server,
-- which ties a hook of that client to the session. The migration only adds.

CREATE TABLE session_reports (
    report_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  TEXT NOT NULL,
    member_id   TEXT NOT NULL,
    machine     TEXT NOT NULL,
    state       TEXT NOT NULL CHECK (state IN ('working', 'waiting', 'idle')),
    line        TEXT,
    source      TEXT NOT NULL CHECK (source IN ('agent', 'hook')),
    reported_at TEXT NOT NULL,
    hook_order  INTEGER,
    owner_id    INTEGER REFERENCES owners (owner_id)
);

CREATE TRIGGER session_reports_owner_required BEFORE INSERT ON session_reports
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'session_reports: owner_id is required; the store has no acting machine');
END;

CREATE INDEX session_reports_newest ON session_reports (session_id, report_id);

CREATE INDEX session_reports_reported ON session_reports (reported_at);

ALTER TABLE sessions ADD COLUMN client_process INTEGER;
