"""SQL for Amoeba's own words to one session (slice 324, D7).

Every statement names the kind, so it reads notices only and can use the partial index
``messages_notices``.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.vocabulary import MessageKind

#: The condition of the index ``messages_notices``.
IS_NOTICE: Final = f"kind = '{MessageKind.NOTICE.value}'"

INSERT_NOTICE: Final = (
    "INSERT INTO messages (kind, message_id, to_member, to_session, to_machine, "
    "depth, body, question, case_id, notice_event, created_at, state_changed_at, "
    f"owner_id) VALUES ('{MessageKind.NOTICE.value}', "
    "?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)
#: Select order: ``store.session_notices._notice`` reads these positionally. A notice
#: has one delivery. Newest first. Parameters: session, seq.
SELECT_NOTICES_OF_SESSION: Final = (
    "SELECT message.message_id, message.case_id, message.notice_event, "
    "message.to_member, message.to_session, message.to_machine, message.question, "
    "message.body, message.created_at "
    "FROM messages AS message "
    "JOIN deliveries AS delivery ON delivery.message_id = message.message_id "
    f"WHERE message.{IS_NOTICE} AND message.to_session = ? AND delivery.seq > ? "
    "ORDER BY message.created_at DESC, delivery.seq DESC"
)

#: A notice has no state, which lets the due check search ``messages_state_expires``,
#: as a note's does. Parameter: the cutoff.
_PRUNABLE: Final = f"{IS_NOTICE} AND state IS NULL AND created_at < ?"
DELETE_PRUNABLE_NOTICE_DELIVERIES: Final = (
    "DELETE FROM deliveries WHERE message_id IN "
    f"(SELECT message_id FROM messages WHERE {_PRUNABLE})"
)
DELETE_PRUNABLE_NOTICES: Final = f"DELETE FROM messages WHERE {_PRUNABLE}"
SELECT_NOTICES_DUE: Final = f"SELECT EXISTS (SELECT 1 FROM messages WHERE {_PRUNABLE})"
