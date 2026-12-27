"""SQL for the user's messages to a session (slice 386).

Every statement names the kind, so it reads ``user`` rows only and can use the two
partial indexes made for them.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_sessions import LIVE_SESSION
from amoeba.store.vocabulary import MessageKind

_USER_ROW: Final = f"message.kind = '{MessageKind.USER.value}'"
#: Whether the session the message names is live for the member it names (D4).
#: Parameter: the oldest heartbeat that still counts.
_SESSION_LIVE: Final = (
    f"COALESCE(session.member_id = message.to_member AND {LIVE_SESSION}, 0)"
)
#: Select order: ``store.user_messages._message`` reads these positionally. The first
#: parameter of every select is the oldest heartbeat that still counts.
_SELECT: Final = (
    "SELECT message.message_id, message.said_id, message.said_entry_uuid, "
    "message.to_member, message.to_session, message.to_machine, message.body, "
    "message.question, message.state, message.result, message.reason, "
    "message.created_at, message.state_changed_at, message.expires_at, "
    f"{_SESSION_LIVE}, session.heartbeat_at "
    "FROM messages AS message "
    "LEFT JOIN sessions AS session ON session.session_id = message.to_session "
    f"WHERE {_USER_ROW}"
)

#: Parameters: oldest heartbeat, id.
SELECT_USER_MESSAGE: Final = f"{_SELECT} AND message.message_id = ?"
#: Parameters: oldest heartbeat, key.
SELECT_USER_MESSAGE_BY_KEY: Final = f"{_SELECT} AND message.said_entry_uuid = ?"
#: Newest first. Parameters: oldest heartbeat, session, limit (-1 is no limit).
SELECT_USER_MESSAGES_OF_SESSION: Final = (
    f"{_SELECT} AND message.to_session = ? "
    "ORDER BY message.created_at DESC, message.said_id DESC LIMIT ?"
)

INSERT_USER_MESSAGE: Final = (
    "INSERT INTO messages (kind, message_id, to_member, to_session, to_machine, "
    "depth, body, question, state, created_at, state_changed_at, expires_at, "
    f"said_id, said_entry_uuid, owner_id) VALUES ('{MessageKind.USER.value}', "
    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)
#: Only from the state it was read in. A null result or reason keeps the stored one.
#: Parameters: new state, result, reason, now, id, the state it was read in.
CHANGE_USER_MESSAGE: Final = (
    "UPDATE messages SET state = ?, result = COALESCE(?, result), "
    "reason = COALESCE(?, reason), state_changed_at = ? "
    f"WHERE kind = '{MessageKind.USER.value}' AND message_id = ? AND state = ?"
)
