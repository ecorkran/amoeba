-- The indexes the activity list reads by (slice 384, D2). This migration changes no row.
--
-- Each source of the list searches one index on its event's time and names it with
-- INDEXED BY, so a later migration that rebuilds one of these tables must make its
-- indexes again: without one, the read fails at once.
--
-- An index on a table with an integer key holds that key too, which gives the order
-- within one time. Messages, questions and wakes have text keys, so theirs name it.
--
-- The states of messages_ended are written as store/sql_messages.py writes TERMINAL,
-- the same values in the same order: SQLite uses a partial index only for a query that
-- has the same condition.

CREATE INDEX messages_sent ON messages (created_at, message_id);

CREATE INDEX messages_ended ON messages (state_changed_at, message_id)
WHERE state IN ('cancelled', 'declined', 'done', 'expired');

CREATE INDEX questions_asked ON questions (claimed_at, run_id, paused_at);

CREATE INDEX questions_closed ON questions (closed_at, run_id, paused_at)
WHERE state = 'closed';

CREATE INDEX answers_recorded ON answers (recorded_at);

-- Whether Amoeba answered a question: asked for each question the list looks at.
CREATE INDEX answers_of_question ON answers (run_id, paused_at);

CREATE INDEX releases_reported ON releases (reported_at);

CREATE INDEX releases_versioned ON releases (versioned_at);

CREATE INDEX standing_answers_given ON standing_answers (given_at);

-- wakes_started stays: the prune of old wakes searches it.
CREATE INDEX wakes_started_order ON wakes (started_at, wake_id);

CREATE INDEX said_records_written ON said_records (written_at);

-- The session of recorded words: the newest kept report of their conversation.
CREATE INDEX session_reports_conversation ON session_reports (conversation_id, report_id);
