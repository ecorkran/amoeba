"""SQL for the cases that wait on the user, as ``needs_you`` lists them (slice 324, D1,
D2). No statement selects a message, a request or a look-up's answer: a case holds many
thousand characters of them, and the answers may be others' text.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_cases import IS_FOR_PM, IS_JUDGING
from amoeba.store.sql_notices import IS_NOTICE
from amoeba.store.vocabulary import MessageKind, SessionState, UserMessageState

#: Select order: ``store.case_list._waiting`` reads these positionally.
_LISTED_COLUMNS: Final = (
    "case_id, member_id, machine, conversation_id, asked, state, reason, "
    "state_changed_at, judge_by, closes_at, detail, decision, needs, question, "
    "recommendation, mandate_id, opened_at"
)
#: The user's cases, and those whose judgement ran out of time. Each half searches its
#: own partial index. Parameters: the time, twice.
SELECT_WAITING_CASES: Final = (
    f"SELECT {_LISTED_COLUMNS} FROM cases WHERE {IS_FOR_PM} AND closes_at > ? "
    f"UNION ALL SELECT {_LISTED_COLUMNS} FROM cases "
    f"WHERE {IS_JUDGING} AND judge_by <= ?"
)

#: The rows of the cases with the numbers in a JSON list. Parameter: that list.
_NAMED_CASES: Final = (
    "json_each(?) AS named CROSS JOIN cases ON cases.case_id = named.value"
)
#: What each case's judge looked up, in the order asked. Parameter: the numbers.
SELECT_LOOKED_AT: Final = (
    "SELECT cases.case_id, json_extract(look_up.value, '$.name'), "
    "json_extract(look_up.value, '$.known'), json_extract(look_up.value, '$.fact') "
    f"FROM {_NAMED_CASES} CROSS JOIN json_each(cases.look_ups) AS look_up "
    "ORDER BY named.key, look_up.key"
)
#: The cases with an order of one action that nothing allows. Parameters: the numbers,
#: the action.
SELECT_ORDERS_NOT_ALLOWED: Final = (
    f"SELECT cases.case_id FROM {_NAMED_CASES} WHERE EXISTS ("
    "SELECT 1 FROM json_each(cases.orders) AS placed "
    "WHERE json_extract(placed.value, '$.action') = ? "
    "AND json_extract(placed.value, '$.grant') IS NULL)"
)

#: When the session last reported that it did anything but wait. Parameter: session.
SELECT_LAST_WORKED: Final = (
    "SELECT reported_at FROM session_reports WHERE session_id = ? "
    f"AND state <> '{SessionState.WAITING.value}' ORDER BY report_id DESC LIMIT 1"
)
#: A message of the user's that the session has, or can still read: not one that they
#: cancelled or that ran out unread. It answers the case, or its words closed it.
#: Parameters: session, the time.
_HAS_THE_WORDS: Final = (
    "EXISTS (SELECT 1 FROM messages WHERE "
    f"messages.kind = '{MessageKind.USER.value}' AND messages.to_session = ? "
    "AND (messages.case_id = cases.case_id OR messages.said_id = cases.closed_said) "
    f"AND (messages.state = '{UserMessageState.ANSWERED.value}' "
    f"OR (messages.state = '{UserMessageState.OPEN.value}' "
    "AND messages.expires_at > ?)))"
)
#: Parameter: session.
_HAS_A_NOTICE: Final = (
    f"EXISTS (SELECT 1 FROM messages WHERE messages.{IS_NOTICE} "
    "AND messages.to_session = ? AND messages.case_id = cases.case_id)"
)
#: The cases of a conversation that have ended or are past a limit, and whether the
#: session was told. ``store.case_list._ended`` reads these positionally. Parameters:
#: session, the time, session; conversation, the time.
SELECT_PERHAPS_CLOSED: Final = (
    "SELECT state, reason, closed_reason, state_changed_at, judge_by, closes_at, "
    f"needs, closed_via, {_HAS_THE_WORDS} OR {_HAS_A_NOTICE} "
    "FROM cases WHERE conversation_id = ? "
    "AND (closed_reason IS NOT NULL OR closes_at <= ?)"
)
