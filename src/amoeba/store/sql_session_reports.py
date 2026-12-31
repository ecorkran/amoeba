"""SQL for what sessions report (slice 381, D9)."""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_activity_columns import session_of

#: Select order: ``store.session_reports._report`` reads these positionally.
_COLUMNS: Final = (
    "report_id, session_id, member_id, machine, state, line, source, reported_at, "
    "hook_order, conversation_id"
)

INSERT_REPORT: Final = (
    "INSERT INTO session_reports (session_id, member_id, machine, state, line, "
    "source, reported_at, hook_order, conversation_id, owner_id) "
    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)
#: Parameter: session.
SELECT_NEWEST_REPORT: Final = (
    f"SELECT {_COLUMNS} FROM session_reports WHERE session_id = ? "
    "ORDER BY report_id DESC LIMIT 1"
)
#: Parameter: report id.
SELECT_REPORT: Final = f"SELECT {_COLUMNS} FROM session_reports WHERE report_id = ?"
#: Parameters: session, limit.
SELECT_REPORTS_OF_SESSION: Final = (
    f"SELECT {_COLUMNS} FROM session_reports WHERE session_id = ? "
    "ORDER BY report_id DESC LIMIT ?"
)
#: The conversation a session is in. Only the hook's reports name one. Parameter:
#: session.
SELECT_CONVERSATION_OF_SESSION: Final = (
    "SELECT conversation_id FROM session_reports WHERE session_id = ? "
    "AND conversation_id IS NOT NULL ORDER BY report_id DESC LIMIT 1"
)
#: The session whose newest kept report names a conversation, or null in the one row.
#: Parameter: conversation.
SELECT_SESSION_NAMING: Final = f"SELECT {session_of('?')}"
#: Parameter: session. Null when no hook has reported for it.
SELECT_HIGHEST_HOOK_ORDER: Final = (
    "SELECT MAX(hook_order) FROM session_reports WHERE session_id = ?"
)

#: A row past the limit, unless it is the newest of a session that still has its row:
#: that one is the session's state. Parameter: the cutoff. The search starts from the
#: index on ``reported_at``; the rest is looked up by key for each row it finds.
_PRUNABLE: Final = (
    "reported_at < ? AND NOT ("
    "EXISTS (SELECT 1 FROM sessions "
    "WHERE sessions.session_id = session_reports.session_id) "
    "AND report_id = (SELECT MAX(newest.report_id) FROM session_reports AS newest "
    "WHERE newest.session_id = session_reports.session_id))"
)
DELETE_OLD_REPORTS: Final = f"DELETE FROM session_reports WHERE {_PRUNABLE}"
SELECT_REPORTS_DUE: Final = (
    f"SELECT EXISTS (SELECT 1 FROM session_reports WHERE {_PRUNABLE})"
)
