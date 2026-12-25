-- Which conversation of the client a hook's report came from (slice 382, D1).
--
-- session_reports.conversation_id is Claude Code's session id, the one said_records
-- holds as session_id: it ties the user's recorded words to a session. Null in a report
-- of the agent's and in every row from before this migration. The migration only adds.

ALTER TABLE session_reports ADD COLUMN conversation_id TEXT;
