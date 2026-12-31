"""SQL for the user's messages to a session (slice 386).

Every statement names the kind, so it reads ``user`` rows only and can use the two
partial indexes made for them.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_messages import ENDED_MESSAGE, quoted
from amoeba.store.sql_sessions import LIVE_SESSION
from amoeba.store.vocabulary import MessageKind, UserMessageState

_USER_ROW: Final = f"message.kind = '{MessageKind.USER.value}'"
#: Whether the session the message names is live for the member it names (D4).
#: Parameter: the oldest heartbeat that still counts.
_SESSION_LIVE: Final = (
    f"COALESCE(session.member_id = message.to_member AND {LIVE_SESSION}, 0)"
)
#: Select order: ``store.user_messages.message_from_row`` reads these positionally. The
#: first parameter of every select is the oldest heartbeat that still counts.
_SELECT: Final = (
    "SELECT message.message_id, message.said_id, message.said_entry_uuid, "
    "message.to_member, message.to_session, message.to_machine, message.body, "
    "message.question, message.state, message.result, message.reason, "
    "message.created_at, message.state_changed_at, message.expires_at, "
    f"{_SESSION_LIVE}, session.heartbeat_at, message.case_id "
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
#: Those that are undelivered, or open and so may read as that, in the order they were
#: sent. Parameter: oldest heartbeat.
SELECT_PERHAPS_UNDELIVERED: Final = (
    f"{_SELECT} AND message.state IN "
    f"({quoted({UserMessageState.OPEN, UserMessageState.UNDELIVERED})}) "
    "ORDER BY message.said_id"
)

INSERT_USER_MESSAGE: Final = (
    "INSERT INTO messages (kind, message_id, to_member, to_session, to_machine, "
    "depth, body, question, state, created_at, state_changed_at, expires_at, "
    f"said_id, said_entry_uuid, case_id, owner_id) VALUES ('{MessageKind.USER.value}', "
    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)
#: Only from the state it was read in. A null result or reason keeps the stored one.
#: Parameters: new state, result, reason, now, id, the state it was read in.
CHANGE_USER_MESSAGE: Final = (
    "UPDATE messages SET state = ?, result = COALESCE(?, result), "
    "reason = COALESCE(?, reason), state_changed_at = ? "
    f"WHERE kind = '{MessageKind.USER.value}' AND message_id = ? AND state = ?"
)

# --- how they end without the user or the agent (store.user_message_ends) ---

_USER_MESSAGE: Final = f"messages.kind = '{MessageKind.USER.value}'"
_OPEN: Final = f"{_USER_MESSAGE} AND messages.state = '{UserMessageState.OPEN.value}'"
_CLOSE: Final = (
    f"UPDATE messages SET state = '{UserMessageState.UNDELIVERED.value}', "
    f"state_changed_at = ? WHERE {_OPEN}"
)
#: The row of the session a message names, for the member it names.
_SESSION_ROW: Final = (
    "SELECT 1 FROM sessions WHERE sessions.session_id = messages.to_session "
    "AND sessions.member_id = messages.to_member"
)
#: Parameter: the oldest heartbeat that still counts.
_NOT_LIVE: Final = f"NOT EXISTS ({_SESSION_ROW} AND {LIVE_SESSION})"

#: Parameter: now.
CLOSE_WITHOUT_ROW: Final = f"{_CLOSE} AND NOT EXISTS ({_SESSION_ROW})"
#: Parameters: now, session.
CLOSE_OF_SESSION: Final = f"{_CLOSE} AND messages.to_session = ?"
#: Parameters: now, the oldest heartbeat that still counts.
CLOSE_NOT_LIVE: Final = f"{_CLOSE} AND {_NOT_LIVE}"

#: Parameters: reason, now, member.
CANCEL_TO_MEMBER: Final = (
    f"UPDATE messages SET state = '{UserMessageState.CANCELLED.value}', reason = ?, "
    f"state_changed_at = ? WHERE {_USER_MESSAGE} AND messages.state IN "
    f"({quoted({UserMessageState.OPEN, UserMessageState.UNDELIVERED})}) "
    "AND messages.to_member = ?"
)

#: Parameters: oldest heartbeat, now.
SELECT_DUE_USER_MESSAGES: Final = (
    f"{_SELECT} AND message.state = '{UserMessageState.OPEN.value}' "
    "AND message.expires_at <= ? ORDER BY message.expires_at, message.said_id"
)
#: Old enough to prune. An undelivered message never is: it waits for the user. The
#: first condition is the index's own, so that SQLite may use it.
_PRUNABLE: Final = (
    f"{_USER_MESSAGE} AND {ENDED_MESSAGE} "
    f"AND messages.state IN ({quoted(UserMessageState.final())}) "
    "AND messages.state_changed_at < ?"
)
DELETE_PRUNABLE_DELIVERIES: Final = (
    "DELETE FROM deliveries WHERE message_id IN "
    f"(SELECT message_id FROM messages WHERE {_PRUNABLE})"
)
DELETE_PRUNABLE_MESSAGES: Final = f"DELETE FROM messages WHERE {_PRUNABLE}"
#: Parameters: oldest heartbeat, now, cutoff. Answers "is anything due".
SELECT_SWEEP_DUE: Final = (
    f"SELECT EXISTS (SELECT 1 FROM messages WHERE {_OPEN} AND {_NOT_LIVE}) "
    f"OR EXISTS (SELECT 1 FROM messages WHERE {_OPEN} AND messages.expires_at <= ?) "
    f"OR EXISTS (SELECT 1 FROM messages WHERE {_PRUNABLE})"
)
