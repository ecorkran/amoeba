"""SQL for the mandates and their steps (slice 325).

SQLite uses a partial index only for a query that states the index's condition in the
same words, so each condition of ``031_mandates.sql`` is written here once.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.mandate_values import MandateState, StepState

#: The conditions of the partial indexes.
NOT_ENDED: Final = f"state <> '{MandateState.ENDED.value}'"
IS_ENDED: Final = f"state = '{MandateState.ENDED.value}'"
IS_CLAIMED: Final = f"state = '{StepState.CLAIMED.value}'"

#: Select order: ``store.mandates`` reads these positionally.
MANDATE_COLUMNS: Final = (
    "mandate_id, member_id, initiative, directory, machine, conversation_id, "
    "work_order, through_phase, last_slice, stops, conditions, said_ids, words, "
    "given_via, given_at, state, hold_reason, hold_detail, hold_run, end_reason, "
    "ended_via, state_changed_at, closes_at, last_entry, last_page_said, lost_at, "
    "steps_left, hold_also"
)
_SELECT: Final = f"SELECT {MANDATE_COLUMNS} FROM mandates"

#: Parameters, in order: the columns named.
INSERT_MANDATE: Final = f"""
INSERT INTO mandates (
    member_id, initiative, directory, machine, conversation_id, work_order,
    through_phase, last_slice, stops, conditions, said_ids, first_said, words,
    given_via, given_at, state_changed_at, closes_at, last_entry, last_page_said,
    steps_left, owner_id, state
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
    '{MandateState.STANDING.value}')
"""
#: Parameter: number.
SELECT_MANDATE: Final = f"{_SELECT} WHERE mandate_id = ?"
#: Parameter: conversation.
SELECT_CARRIED_BY: Final = f"{_SELECT} WHERE conversation_id = ? AND {NOT_ENDED}"
#: Parameters: member, initiative.
SELECT_FOR_INITIATIVE: Final = (
    f"{_SELECT} WHERE member_id = ? AND initiative = ? AND {NOT_ENDED}"
)
#: Parameter: the record's number.
SELECT_GIVEN_WITH: Final = f"{_SELECT} WHERE first_said = ?"
#: In the order of an index, so that no ended one is read.
SELECT_NOT_ENDED: Final = f"{_SELECT} WHERE {NOT_ENDED} ORDER BY closes_at"
SELECT_MANDATES: Final = f"{_SELECT} ORDER BY mandate_id"
#: Parameter: member.
SELECT_OF_MEMBER: Final = f"{_SELECT} WHERE member_id = ? AND {NOT_ENDED}"

#: Parameters: time, mandate.
SET_CLOSES_AT: Final = "UPDATE mandates SET closes_at = ? WHERE mandate_id = ?"
#: Parameters: entry or null, number or null; mandate.
SET_READ: Final = (
    "UPDATE mandates SET last_entry = ?, last_page_said = ? WHERE mandate_id = ?"
)
#: Parameters: count, mandate.
SET_STEPS_LEFT: Final = "UPDATE mandates SET steps_left = ? WHERE mandate_id = ?"
#: Parameters: the stops as JSON, mandate.
SET_STOPS: Final = "UPDATE mandates SET stops = ? WHERE mandate_id = ?"
#: Parameter: mandate.
FORGET_HOLD_RUN: Final = (
    "UPDATE mandates SET hold_run = NULL, hold_also = '[]' WHERE mandate_id = ?"
)
#: Parameters: the other runs as JSON, mandate.
SET_HOLD_ALSO: Final = "UPDATE mandates SET hold_also = ? WHERE mandate_id = ?"
#: Parameters: time or null, mandate.
SET_LOST_AT: Final = "UPDATE mandates SET lost_at = ? WHERE mandate_id = ?"

#: Parameters: reason, detail or null, run or null, the other runs as JSON, time,
#: closes at; mandate.
HOLD_MANDATE: Final = f"""
UPDATE mandates SET state = '{MandateState.HELD.value}', hold_reason = ?,
    hold_detail = ?, hold_run = ?, hold_also = ?, state_changed_at = ?, closes_at = ?
WHERE mandate_id = ? AND state = '{MandateState.STANDING.value}'
"""
#: The runs stay, so that the same pause does not hold it again. Parameters: time,
#: closes at; mandate.
LIFT_MANDATE: Final = f"""
UPDATE mandates SET state = '{MandateState.STANDING.value}', hold_reason = NULL,
    hold_detail = NULL, state_changed_at = ?, closes_at = ?
WHERE mandate_id = ? AND state = '{MandateState.HELD.value}'
"""
#: Parameters: how, door or null, time; mandate.
END_MANDATE: Final = f"""
UPDATE mandates SET state = '{MandateState.ENDED.value}', hold_reason = NULL,
    hold_detail = NULL, hold_run = NULL, hold_also = '[]', end_reason = ?,
    ended_via = ?, state_changed_at = ?
WHERE mandate_id = ? AND {NOT_ENDED}
"""

#: Ended at or before a time. Parameter: the time.
_OLD: Final = f"{IS_ENDED} AND state_changed_at <= ?"
SELECT_OLD_MANDATE: Final = f"SELECT EXISTS (SELECT 1 FROM mandates WHERE {_OLD})"
DELETE_STEPS_OF_OLD_MANDATES: Final = (
    "DELETE FROM mandate_steps WHERE mandate_id IN "
    f"(SELECT mandate_id FROM mandates WHERE {_OLD})"
)
DELETE_OLD_MANDATES: Final = f"DELETE FROM mandates WHERE {_OLD}"

#: ``number`` is which step of its mandate it is, from 1, every attempt counted.
_STEP_COLUMNS: Final = (
    "step_id, mandate_id, slice, phase, attempt, run_id, state, given, claimed_at, "
    "ended_at, (SELECT COUNT(*) FROM mandate_steps AS earlier "
    "WHERE earlier.mandate_id = mandate_steps.mandate_id "
    "AND earlier.step_id <= mandate_steps.step_id)"
)
_SELECT_STEP: Final = f"SELECT {_STEP_COLUMNS} FROM mandate_steps"
#: Parameters, in order: the columns named.
INSERT_STEP: Final = f"""
INSERT INTO mandate_steps (
    mandate_id, slice, phase, attempt, run_id, claimed_at, owner_id, state
) VALUES (?, ?, ?, ?, ?, ?, ?, '{StepState.CLAIMED.value}')
"""
#: Parameter: step.
SELECT_STEP: Final = f"{_SELECT_STEP} WHERE step_id = ?"
#: Parameter: mandate.
SELECT_CLAIMED_STEP: Final = f"{_SELECT_STEP} WHERE mandate_id = ? AND {IS_CLAIMED}"
#: Parameter: mandate.
SELECT_LAST_STEP: Final = (
    f"{_SELECT_STEP} WHERE mandate_id = ? ORDER BY step_id DESC LIMIT 1"
)
#: Parameter: mandate.
SELECT_STEPS: Final = f"{_SELECT_STEP} WHERE mandate_id = ? ORDER BY step_id"
#: Parameters: mandate, slice, phase.
SELECT_LAST_ATTEMPT: Final = (
    f"{_SELECT_STEP} WHERE mandate_id = ? AND slice = ? AND phase = ? "
    "ORDER BY attempt DESC LIMIT 1"
)
#: Parameter: step.
GIVE_STEP_AGAIN: Final = (
    f"UPDATE mandate_steps SET given = given + 1 WHERE step_id = ? AND {IS_CLAIMED}"
)
#: Parameters: state, time; mandate.
END_CLAIMED_STEP: Final = (
    "UPDATE mandate_steps SET state = ?, ended_at = ? "
    f"WHERE mandate_id = ? AND {IS_CLAIMED}"
)
