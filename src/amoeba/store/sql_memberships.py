"""SQL for memberships (slice 267, D1, D3).

Every statement is composed from this module's constants only, and every value binds
with ``?``. The statements that read ``members`` through a membership are in
``store/sql.py``, where "a removed member is not a member" is written.
"""

from __future__ import annotations

from typing import Final

#: Parameter: member id.
SELECT_PROGRAMS_OF: Final = (
    "SELECT program_id FROM memberships WHERE member_id = ? ORDER BY program_id"
)
#: Parameters: member id, program id.
SELECT_IS_IN_PROGRAM: Final = (
    "SELECT 1 FROM memberships WHERE member_id = ? AND program_id = ?"
)
#: Parameters: member id, program id, added at, owner.
INSERT_MEMBERSHIP: Final = (
    "INSERT INTO memberships (member_id, program_id, added_at, owner_id) "
    "VALUES (?, ?, ?, ?)"
)
#: Parameters: member id, program id.
DELETE_MEMBERSHIP: Final = (
    "DELETE FROM memberships WHERE member_id = ? AND program_id = ?"
)
#: Every row of the member but one. Parameters: member id, the program id kept.
DELETE_OTHER_MEMBERSHIPS: Final = (
    "DELETE FROM memberships WHERE member_id = ? AND program_id <> ?"
)
