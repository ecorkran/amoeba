"""SQL for the record of the user's words (slice 271, D5).

Every read takes the read's time and leaves out a row whose ``expires_at`` is not
after it, so a row the sweep has not yet deleted is already not there.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.vocabulary import SaidSource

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
#: ``sqlite_sequence`` keeps the highest number ever given, so it does not fall when
#: rows are deleted. No row means none was ever given.
SELECT_HIGHEST_SAID: Final = (
    "SELECT seq FROM sqlite_sequence WHERE name = 'said_records'"
)
