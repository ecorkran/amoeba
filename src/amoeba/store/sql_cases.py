"""SQL for the cases of the stand-in (slice 320, D4, D5, D6; 323, D4).

SQLite uses a partial index only for a query that states the index's condition in the
same words, so each condition of ``030_case_answers.sql`` is written here once.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.case_values import (
    CaseClosedReason,
    CaseEntryPoint,
    CaseNeeds,
    CaseReason,
    CaseState,
)

#: The conditions of the partial indexes.
IS_JUDGING: Final = f"state = '{CaseState.JUDGING.value}'"
IS_FOR_PM: Final = f"state = '{CaseState.FOR_PM.value}'"
IS_CLOSED: Final = f"state = '{CaseState.CLOSED.value}'"
#: The open case that says why a mandate is held (slice 325).
IS_HOLD: Final = f"reason = '{CaseReason.MANDATE_HELD.value}' AND {IS_FOR_PM}"
#: Not the hold of a mandate, which the sweep of the mandates closes, with its mandate,
#: and which the user's next words do not close.
_NO_HOLD: Final = f"reason <> '{CaseReason.MANDATE_HELD.value}'"
#: Opened by a question that a session's agent asked, and not about a mandate.
FROM_AN_AGENT: Final = f"entry_point <> '{CaseEntryPoint.MANDATE.value}'"
IS_DECIDED: Final = "decision_no IS NOT NULL"
#: Settled, with a guarded action ordered.
ORDERED: Final = f"state = '{CaseState.SETTLED.value}' AND orders <> '[]'"

#: Select order: ``store.cases.case_from_row`` reads these positionally.
CASE_COLUMNS: Final = (
    "case_id, entry_point, member_id, machine, directory, conversation_id, asked, "
    "message, message_cut, requests, seen_entries, state, reason, detail, "
    "state_changed_at, opened_at, judge_by, judged_at, closes_at, expires_at, "
    "decision, based_on, decision_no, model, cost_usd, seconds, closed_reason, "
    "closed_said, closed_words, check_model, needs, question, recommendation, "
    "closed_via, took_recommendation, mandate_id"
)

#: Parameters, in order: the columns named.
INSERT_CASE: Final = """
INSERT INTO cases (
    entry_point, member_id, machine, directory, conversation_id, asked, message,
    message_cut, requests, seen_entries, state, reason, model, check_model,
    state_changed_at, opened_at, judge_by, closes_at, expires_at, needs, question,
    recommendation, mandate_id, owner_id, based_on
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]')
"""
#: Parameter: number.
SELECT_CASE: Final = f"SELECT {CASE_COLUMNS} FROM cases WHERE case_id = ?"
#: The number of the open case that holds a mandate. Parameter: the mandate.
SELECT_HOLD_CASE: Final = (
    f"SELECT case_id FROM cases WHERE mandate_id = ? AND {IS_HOLD}"
)
#: The open cases that a session opened since a time, but for those that ask nothing.
#: Parameters: conversation, time.
SELECT_WAITING_SINCE: Final = (
    f"SELECT {CASE_COLUMNS} FROM cases WHERE conversation_id = ? AND opened_at >= ? "
    f"AND state IN ('{CaseState.JUDGING.value}', '{CaseState.FOR_PM.value}') "
    f"AND mandate_id IS NULL AND needs IS NOT '{CaseNeeds.NOTHING.value}' "
    "ORDER BY case_id"
)
#: Apart from ``CASE_COLUMNS``, so no list reads it. Parameter: number.
SELECT_LOOK_UPS: Final = "SELECT look_ups FROM cases WHERE case_id = ?"
#: Apart from ``CASE_COLUMNS`` too. Parameter: number.
SELECT_ORDERS: Final = "SELECT orders FROM cases WHERE case_id = ?"
#: What the settled cases of a session ordered, the earliest first. Parameter: the
#: conversation.
SELECT_ORDERS_OF_SESSION: Final = (
    f"SELECT case_id, orders FROM cases WHERE conversation_id = ? AND {ORDERED} "
    "ORDER BY case_id"
)

#: The one case a call may change: its number, conversation and machine all match.
_THIS_CASE: Final = "case_id = ? AND conversation_id = ? AND machine = ?"
#: An open judgement whose time has not passed. Parameter: the time.
_STILL_JUDGING: Final = f"{_THIS_CASE} AND {IS_JUDGING} AND judge_by > ?"

#: The highest number given, or the marker when the highest cases were deleted.
_HIGHEST_DECISION_NO: Final = (
    "MAX("
    f"(SELECT COALESCE(MAX(decision_no), 0) FROM cases WHERE {IS_DECIDED}), "
    "(SELECT last_seen_decision FROM pm_marker WHERE id = 1))"
)
SELECT_HIGHEST_DECISION_NO: Final = f"SELECT {_HIGHEST_DECISION_NO}"
SELECT_CASES_MARKER: Final = "SELECT last_seen_decision FROM pm_marker WHERE id = 1"
#: Parameter: number.
RAISE_CASES_MARKER: Final = """
UPDATE pm_marker SET last_seen_decision = MAX(last_seen_decision, ?) WHERE id = 1
"""

#: How many decided cases are above the marker, the highest of them and when the
#: earliest opened, which can be long before it was decided. Parameter: the marker.
SELECT_UNREAD_CASES: Final = (
    "SELECT COUNT(*), MAX(decision_no), MIN(opened_at) FROM cases "
    f"WHERE {IS_DECIDED} AND decision_no > ?"
)

#: The decided cases above a number, or decided at or after a time. Parameter: that.
SELECT_DECIDED_AFTER: Final = (
    f"SELECT {CASE_COLUMNS} FROM cases WHERE {IS_DECIDED} AND decision_no > ?"
)
SELECT_DECIDED_SINCE: Final = (
    f"SELECT {CASE_COLUMNS} FROM cases WHERE {IS_DECIDED} AND judged_at >= ?"
)
#: Keeps the cases of members with a row in the program. Parameter: program id.
DECIDED_PROGRAM_CLAUSE: Final = (
    " AND EXISTS (SELECT 1 FROM memberships WHERE "
    "memberships.member_id = cases.member_id AND memberships.program_id = ?)"
)
DECIDED_ORDER: Final = " ORDER BY decision_no"

#: The number is one no decision had and none the user has read. Parameters: time,
#: time, decision, basis, look-ups, orders, cost, seconds, the time before which it may
#: not expire or null; case, conversation, machine, time.
SETTLE_CASE: Final = f"""
UPDATE cases SET state = '{CaseState.SETTLED.value}', state_changed_at = ?,
    judged_at = ?, decision = ?, based_on = ?, look_ups = ?, orders = ?,
    cost_usd = ?, seconds = ?,
    expires_at = MAX(expires_at, COALESCE(?, expires_at)),
    decision_no = 1 + {_HIGHEST_DECISION_NO}
WHERE {_STILL_JUDGING}
"""
#: Parameters: reason, time, time, closes at, decision, detail, basis, look-ups,
#: orders, cost, seconds, needs, question, recommendation; case, conversation,
#: machine, time.
LEAVE_CASE: Final = f"""
UPDATE cases SET state = '{CaseState.FOR_PM.value}', reason = ?, state_changed_at = ?,
    judged_at = ?, closes_at = ?, decision = ?, detail = ?, based_on = ?,
    look_ups = ?, orders = ?, cost_usd = ?, seconds = ?, needs = ?, question = ?,
    recommendation = ?
WHERE {_STILL_JUDGING}
"""
#: Parameters: detail, time, closes at; case, conversation, machine.
DECLINE_CASE: Final = f"""
UPDATE cases SET state = '{CaseState.FOR_PM.value}',
    reason = '{CaseReason.DECLINED.value}', detail = ?, state_changed_at = ?,
    closes_at = ?
WHERE {_THIS_CASE} AND state = '{CaseState.SETTLED.value}'
"""

_CLOSED_BY_WORDS: Final = (
    f"UPDATE cases SET state = '{CaseState.CLOSED.value}', "
    f"closed_reason = '{CaseClosedReason.HE_WROTE.value}', closed_said = ?, "
    "closed_words = ?, closed_via = ?, state_changed_at = ?"
)
#: Words answer a case that was open when they were recorded, unless its transcript
#: held them already, or it is the hold of a mandate (325, D7). Parameters: said
#: number, words, door or null, time; conversation, the record's time, entry.
CLOSE_CASES: Final = f"""
{_CLOSED_BY_WORDS}
WHERE conversation_id = ? AND {IS_FOR_PM} AND {_NO_HOLD} AND opened_at <= ?
    AND NOT EXISTS (SELECT 1 FROM json_each(cases.seen_entries) WHERE value = ?)
"""
#: Parameters: said number, words, door or null, time; case.
CLOSE_CASE: Final = f"{_CLOSED_BY_WORDS} WHERE case_id = ? AND {IS_FOR_PM}"
#: Parameters: reason, said number or null, words or null, door, whether the
#: recommendation was taken, time; case.
END_CASE: Final = f"""
UPDATE cases SET state = '{CaseState.CLOSED.value}', closed_reason = ?,
    closed_said = ?, closed_words = ?, closed_via = ?, took_recommendation = ?,
    state_changed_at = ?
WHERE case_id = ? AND {IS_FOR_PM}
"""

#: The sweep. Each case takes the time it fell due. Parameter of each: the time.
LAPSE_JUDGEMENTS: Final = f"""
UPDATE cases SET state = '{CaseState.FOR_PM.value}',
    reason = '{CaseReason.NO_REPLY.value}', state_changed_at = judge_by
WHERE {IS_JUDGING} AND judge_by <= ?
"""
#: The cases ``AGE_CASES`` is about to close that asked the user something, and what
#: each asked, in the order they fell due: by number alone, SQLite reads every case.
#: Parameter: the time.
SELECT_AGING_QUESTIONS: Final = (
    "SELECT case_id, conversation_id, COALESCE(question, asked) FROM cases "
    f"WHERE {IS_FOR_PM} AND closes_at <= ? AND {_NO_HOLD} "
    f"AND needs IS NOT '{CaseNeeds.NOTHING.value}' ORDER BY closes_at, case_id"
)
AGE_CASES: Final = f"""
UPDATE cases SET state = '{CaseState.CLOSED.value}',
    closed_reason = '{CaseClosedReason.AGED.value}', state_changed_at = closes_at
WHERE {IS_FOR_PM} AND closes_at <= ? AND {_NO_HOLD}
"""
_EXPIRED: Final = (
    f"state IN ('{CaseState.SETTLED.value}', '{CaseState.CLOSED.value}') "
    "AND expires_at <= ?"
)
DELETE_EXPIRED_CASES: Final = f"DELETE FROM cases WHERE {_EXPIRED}"
#: Parameters: the time, three times.
SELECT_CASES_DUE: Final = (
    f"SELECT EXISTS (SELECT 1 FROM cases WHERE {IS_JUDGING} AND judge_by <= ?) "
    f"OR EXISTS (SELECT 1 FROM cases WHERE {IS_FOR_PM} AND closes_at <= ? "
    f"AND {_NO_HOLD}) "
    f"OR EXISTS (SELECT 1 FROM cases WHERE {_EXPIRED})"
)
