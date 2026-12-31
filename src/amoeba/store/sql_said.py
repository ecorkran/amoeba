"""SQL for the record of the user's words (slice 271, D5).

Every read takes the read's time and leaves out a row whose ``expires_at`` is not
after it, so a row the sweep has not yet deleted is already not there.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.case_values import CaseClosedReason, CaseEntryPoint
from amoeba.store.sql_cases import FROM_AN_AGENT
from amoeba.store.vocabulary import Door, MessageKind, SaidSource

#: Select order: ``store.said._record`` reads these positionally.
_COLUMNS: Final = (
    "id, session_id, entry_uuid, machine, project_id, directory, text, text_cut, "
    "question, question_cut, written_at, expires_at, source"
)
_LIVE: Final = "expires_at > ?"
_NEWEST_FIRST: Final = "ORDER BY id DESC LIMIT ?"

#: Parameters: session, entry uuid.
SELECT_NUMBER_OF_ENTRY: Final = (
    "SELECT id FROM said_records WHERE session_id = ? AND entry_uuid = ?"
)
INSERT_SAID: Final = (
    "INSERT INTO said_records (source, session_id, entry_uuid, machine, project_id, "
    "directory, text, text_cut, question, question_cut, written_at, expires_at, "
    f"owner_id) VALUES ('{SaidSource.SESSION.value}', "
    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)
#: Words typed on the page (386, D5): in no session, on no machine, in no project.
#: Never cut, since the page's call refuses a longer text.
#: Parameters: key, text, question, written at, expires at, owner.
INSERT_PAGE_WORDS: Final = (
    "INSERT INTO said_records (source, entry_uuid, text, text_cut, question, "
    f"question_cut, written_at, expires_at, owner_id) VALUES ('{SaidSource.PAGE.value}'"
    ", ?, ?, 0, ?, 0, ?, ?, ?)"
)
#: Parameter: the time.
DELETE_EXPIRED_SAID: Final = "DELETE FROM said_records WHERE expires_at <= ?"
#: Parameters: number, time.
SELECT_SAID: Final = f"SELECT {_COLUMNS} FROM said_records WHERE id = ? AND {_LIVE}"
#: Parameters: session, time, limit.
SELECT_SAID_OF_SESSION: Final = (
    f"SELECT {_COLUMNS} FROM said_records WHERE session_id = ? AND {_LIVE} "
    f"{_NEWEST_FIRST}"
)
#: The first words of a session written since a time, but for the entries listed (320,
#: D5). Parameters: session, since, time, the entries as a JSON list.
SELECT_FIRST_SAID_SINCE: Final = (
    f"SELECT {_COLUMNS} FROM said_records WHERE session_id = ? AND written_at >= ? "
    f"AND {_LIVE} AND entry_uuid NOT IN (SELECT value FROM json_each(?)) "
    "ORDER BY id LIMIT 1"
)
#: The newest entry of a session up to a record. Parameters: session, number, time.
SELECT_ENTRY_UP_TO: Final = (
    f"SELECT entry_uuid FROM said_records WHERE session_id = ? AND id <= ? AND {_LIVE} "
    "ORDER BY id DESC LIMIT 1"
)
#: The records of every conversation a kept report of one session names (382, D1).
#: Parameters: Amoeba's session, time, limit.
SELECT_SAID_OF_REPORTED_CONVERSATIONS: Final = (
    f"SELECT {_COLUMNS} FROM said_records WHERE session_id IN ("
    "SELECT conversation_id FROM session_reports "
    "WHERE session_reports.session_id = ? AND conversation_id IS NOT NULL"
    f") AND {_LIVE} {_NEWEST_FIRST}"
)
#: Parameters: machine name, project, time, limit. A null project matches none.
SELECT_SAID_AT_PLACE: Final = (
    f"SELECT {_COLUMNS} FROM said_records "
    f"WHERE machine = ? AND project_id = ? AND {_LIVE} {_NEWEST_FIRST}"
)
#: A case closed by an answer that the user typed on the page (324, D6).
_ANSWERED_ON_PAGE: Final = (
    f"closed_reason = '{CaseClosedReason.ANSWERED.value}' "
    f"AND closed_via = '{Door.PAGE.value}'"
)
#: A message that is no answer to a case, or one to a held mandate that did not close
#: its case (325, D7).
_CLOSED_NO_CASE: Final = (
    "(case_id IS NULL OR EXISTS (SELECT 1 FROM cases "
    "WHERE cases.case_id = messages.case_id "
    f"AND entry_point = '{CaseEntryPoint.MANDATE.value}' "
    "AND closed_said IS NOT messages.said_id))"
)
#: What the user wrote on the page to one conversation: their answers to its cases, and
#: their messages to its session, each with the case it closed or null. The message
#: that carries an answer is not there beside it. Parameters: conversation, session or
#: null for none, time, limit.
SELECT_PAGE_WORDS: Final = (
    f"SELECT {_COLUMNS}, page.case_id FROM ("
    "SELECT closed_said AS said_id, case_id FROM cases "
    f"WHERE conversation_id = ? AND {_ANSWERED_ON_PAGE} "
    "UNION ALL SELECT said_id, NULL FROM messages "
    f"WHERE kind = '{MessageKind.USER.value}' AND to_session = ? AND {_CLOSED_NO_CASE}"
    ") AS page JOIN said_records ON said_records.id = page.said_id "
    f"WHERE source = '{SaidSource.PAGE.value}' AND {_LIVE} {_NEWEST_FIRST}"
)
#: Whether a record is an answer on the page to a case of the conversation.
#: Parameters: conversation, number.
SELECT_ANSWERS_A_CASE: Final = (
    "SELECT EXISTS (SELECT 1 FROM cases WHERE conversation_id = ? "
    f"AND {_ANSWERED_ON_PAGE} AND closed_said = ?)"
)
#: The conversation of the case that a record answers, and the session that a record
#: was sent to. Parameter: number.
SELECT_CONVERSATION_ANSWERED: Final = (
    f"SELECT conversation_id FROM cases WHERE {_ANSWERED_ON_PAGE} AND closed_said = ?"
)
SELECT_SESSION_WRITTEN_TO: Final = (
    "SELECT to_session FROM messages "
    f"WHERE kind = '{MessageKind.USER.value}' AND said_id = ?"
)
#: The record of the answer on the page to the case with the next lower number in the
#: conversation, those about a mandate left out; no row when that case was closed in
#: another way. Parameters: conversation, case.
SELECT_ANSWER_BEFORE: Final = (
    f"SELECT closed_said FROM cases WHERE {_ANSWERED_ON_PAGE} AND case_id = ("
    "SELECT MAX(case_id) FROM cases WHERE conversation_id = ? AND case_id < ? "
    f"AND {FROM_AN_AGENT})"
)
#: ``sqlite_sequence`` keeps the highest number ever given, so it does not fall when
#: rows are deleted. No row means none was ever given.
SELECT_HIGHEST_SAID: Final = (
    "SELECT seq FROM sqlite_sequence WHERE name = 'said_records'"
)
