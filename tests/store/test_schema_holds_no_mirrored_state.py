"""The schema holds no mirrored state (slice 224, D9).

Every ``(table, column)`` of a freshly migrated store is pinned below under the one
reason it exists. A new column fails this test until it is added here and to
``docs/store-contract.md``, which lists the same columns under the same reasons; that
is the moment to ask whether it mirrors something Context Forge or Squadron already
says. ``questions.checkout`` and ``questions.slice_label`` are record: where and
under which slice a pause happened, never read as current state.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

from amoeba.store.store import Store

STORE_CONTRACT: Final = Path(__file__).parents[2] / "docs" / "store-contract.md"
INTERNAL_TABLE_PREFIX: Final = "sqlite_"

#: Reason to the ``table.column`` entries that exist for it.
COLUMN_REASONS: Final[dict[str, frozenset[str]]] = {
    # What happened: written once when it did, never updated to follow anything else.
    "record": frozenset(
        {
            "releases.seq",
            "releases.member_id",
            "releases.commit_sha",
            "releases.version",
            "releases.changed",
            "releases.touched",
            "releases.reported_at",
            "releases.versioned_at",
            "questions.run_id",
            "questions.paused_at",
            "questions.member_id",
            "questions.question",
            "questions.checkout",
            "questions.state",
            "questions.answering_run_id",
            "questions.waiting_reason",
            "questions.claimed_at",
            "questions.updated_at",
            "questions.slice_label",
            "questions.source_commit",
            "questions.passages",
            "questions.waiting_detail",
            "questions.evidence",
            "answers.seq",
            "answers.run_id",
            "answers.paused_at",
            "answers.answered_by",
            "answers.via",
            "answers.answer",
            "answers.recorded_at",
            "said_records.id",
            "said_records.session_id",
            "said_records.entry_uuid",
            "said_records.machine",
            "said_records.project_id",
            "said_records.directory",
            "said_records.text",
            "said_records.source",
            "said_records.text_cut",
            "said_records.question",
            "said_records.question_cut",
            "said_records.written_at",
            "said_records.expires_at",
            "cases.case_id",
            "cases.entry_point",
            "cases.member_id",
            "cases.mandate_id",
            "cases.machine",
            "cases.directory",
            "cases.conversation_id",
            "cases.asked",
            "cases.message",
            "cases.message_cut",
            "cases.requests",
            "cases.seen_entries",
            "cases.state",
            "cases.reason",
            "cases.detail",
            "cases.state_changed_at",
            "cases.opened_at",
            "cases.judge_by",
            "cases.judged_at",
            "cases.look_ups",
            "cases.orders",
            "cases.check_model",
            "cases.closes_at",
            "cases.expires_at",
            "cases.decision",
            "cases.based_on",
            "cases.decision_no",
            "cases.model",
            "cases.cost_usd",
            "cases.seconds",
            "cases.closed_reason",
            "cases.closed_said",
            "cases.closed_words",
            "cases.needs",
            "cases.question",
            "cases.recommendation",
            "cases.closed_via",
            "cases.took_recommendation",
            "session_reports.report_id",
            "session_reports.session_id",
            "session_reports.member_id",
            "session_reports.machine",
            "session_reports.state",
            "session_reports.line",
            "session_reports.source",
            "session_reports.reported_at",
            "session_reports.hook_order",
            "session_reports.conversation_id",
            "answers.resume_outcome",
            "answers.cited",
            "answers.resume_detail",
            "answers.resume_log",
            "answers.resume_at",
            "answers.retracted_at",
            "answers.retract_reason",
            "answers.resume_started_at",
            "answers.resume_claim_id",
            "answers.resume_start_count",
            "questions.closed_reason",
            "questions.closed_detail",
            "questions.closed_at",
            "questions.request_id",
            "questions.start_attempted_at",
            "questions.machine_id",
            "questions.start_count",
        }
    ),
    # Who is in a program: the PM's registration, the one thing only Amoeba knows.
    "membership": frozenset(
        {
            "programs.program_id",
            "programs.registered_at",
            "programs.updated_at",
            "members.project_id",
            "memberships.added_at",
            "memberships.member_id",
            "memberships.program_id",
            "members.registered_at",
            "members.updated_at",
            "members.removed_at",
            "members.name",
            "members.origin",
            "checkouts.checkout_id",
            "checkouts.member_id",
            "checkouts.machine_id",
            "checkouts.cf_project_id",
            "checkouts.path",
            "checkouts.added_at",
            "checkouts.updated_at",
            "dependency_pairs.program_id",
            "dependency_pairs.provider_id",
            "dependency_pairs.consumer_id",
            "dependency_pairs.registered_at",
            "dependency_pairs.updated_at",
        }
    ),
    # What the PM chose for a program or member, and the store's own bookkeeping.
    "settings": frozenset(
        {
            "programs.concept_member",
            "programs.concept_path",
            "members.rules_from",
            "members.wake_command",
            "checkouts.wake_command",
            "members.rules_paths",
            "members.authorize_allow",
            "members.authorize_deny",
            "dependency_pairs.consumed",
            "schema_meta.id",
            "schema_meta.version",
        }
    ),
    # What agents said to each other and where each request stands: Amoeba is the only
    # place this exists. A request's state is Amoeba's own, never read from Context
    # Forge or Squadron.
    "messages": frozenset(
        {
            "messages.message_id",
            "messages.kind",
            "messages.from_member",
            "messages.to_member",
            "messages.question",
            "messages.to_machine",
            "messages.to_program",
            "messages.to_session",
            "messages.parent_id",
            "messages.depth",
            "messages.subject",
            "messages.body",
            "messages.state",
            "messages.result",
            "messages.result_commit",
            "messages.result_version",
            "messages.reason",
            "messages.accepted_at",
            "messages.created_at",
            "messages.state_changed_at",
            "messages.expires_at",
            "messages.wake_wanted_at",
            "messages.said_id",
            "messages.said_entry_uuid",
            "messages.case_id",
            "messages.notice_event",
            "deliveries.seq",
            "deliveries.session_id",
            "deliveries.member_id",
            "deliveries.message_id",
            "deliveries.event",
            "deliveries.created_at",
            "message_rejections.id",
            "message_rejections.member_id",
            "message_rejections.operation",
            "message_rejections.to_ref",
            "message_rejections.message_id",
            "message_rejections.parent_id",
            "message_rejections.code",
            "message_rejections.detail",
            "message_rejections.created_at",
        }
    ),
    # What Amoeba started with nobody present, and how each start ended (244).
    "waking": frozenset(
        {
            "wakes.wake_id",
            "wakes.member_id",
            "wakes.directory",
            "wakes.command",
            "wakes.started_at",
            "wakes.deadline_at",
            "wakes.log_stem",
            "wakes.command_pid",
            "wakes.ended_at",
            "wakes.outcome",
            "wakes.exit_code",
            "wakes.detail",
            "wakes.machine_id",
        }
    ),
    # How far the PM has read the decisions.
    "marker": frozenset(
        {"pm_marker.id", "pm_marker.last_seen_seq", "pm_marker.last_seen_decision"}
    ),
    # Rulings the PM gave ahead of time and whether each still holds (230 D1).
    "rulings": frozenset(
        {
            "standing_answers.id",
            "standing_answers.text",
            "standing_answers.reach",
            "standing_answers.program_id",
            "standing_answers.member_id",
            "standing_answers.given_at",
            "standing_answers.withdrawn_at",
            "standing_answers.withdraw_reason",
        }
    ),
    # What the PM told a session to carry on with, and how far Amoeba got (325).
    # ``steps_left`` is what the last look found, never read as the plan's own state.
    "mandates": frozenset(
        {
            "mandates.mandate_id",
            "mandates.member_id",
            "mandates.initiative",
            "mandates.directory",
            "mandates.machine",
            "mandates.conversation_id",
            "mandates.work_order",
            "mandates.through_phase",
            "mandates.last_slice",
            "mandates.stops",
            "mandates.conditions",
            "mandates.said_ids",
            "mandates.first_said",
            "mandates.words",
            "mandates.given_via",
            "mandates.given_at",
            "mandates.state",
            "mandates.hold_reason",
            "mandates.hold_detail",
            "mandates.hold_run",
            "mandates.hold_also",
            "mandates.end_reason",
            "mandates.ended_via",
            "mandates.state_changed_at",
            "mandates.closes_at",
            "mandates.last_entry",
            "mandates.last_page_said",
            "mandates.lost_at",
            "mandates.steps_left",
            "mandate_steps.step_id",
            "mandate_steps.mandate_id",
            "mandate_steps.slice",
            "mandate_steps.phase",
            "mandate_steps.attempt",
            "mandate_steps.run_id",
            "mandate_steps.state",
            "mandate_steps.given",
            "mandate_steps.claimed_at",
            "mandate_steps.ended_at",
        }
    ),
    # Who owns each record and which machine wrote it, and what serves the hub's door.
    "ownership": frozenset(
        {
            "answers.owner_id",
            "checkouts.owner_id",
            "call_results.call_id",
            "call_results.machine_id",
            "call_results.operation",
            "call_results.recorded_at",
            "call_results.reply",
            "call_results.request_hash",
            "closed_mark.closed_at",
            "closed_mark.hub_address",
            "closed_mark.mark_key",
            "closed_mark.reason",
            "adoption.adoption_key",
            "adoption.counts",
            "adoption.loaded_at",
            "adoption.loaded_sha256",
            "deliveries.owner_id",
            "dependency_pairs.owner_id",
            "machines.client_version",
            "machines.door_version",
            "machines.invite_expires_at",
            "machines.invite_key",
            "machines.invite_wrong_tries",
            "machines.created_at",
            "machines.last_called_at",
            "machines.machine_id",
            "machines.name",
            "machines.owner_id",
            "machines.report_claim_id",
            "machines.report_claimed_at",
            "machines.report_problem",
            "machines.rules_claim_id",
            "machines.token_hash",
            "members.owner_id",
            "memberships.owner_id",
            "said_records.owner_id",
            "cases.owner_id",
            "mandates.owner_id",
            "mandate_steps.owner_id",
            "session_reports.owner_id",
            "view_codes.code_hash",
            "view_codes.created_at",
            "view_codes.expires_at",
            "view_codes.owner_id",
            "view_sign_ins.created_at",
            "view_sign_ins.expires_at",
            "view_sign_ins.owner_id",
            "view_sign_ins.sign_in_hash",
            "message_rejections.owner_id",
            "messages.owner_id",
            "owners.created_at",
            "owners.name",
            "owners.owner_id",
            "programs.owner_id",
            "questions.owner_id",
            "releases.owner_id",
            "sessions.machine_id",
            "sessions.owner_id",
            "standing_answers.owner_id",
            "wakes.owner_id",
        }
    ),
    # Which amoeba-mcp processes are serving now, as their own heartbeats say, and
    # each machine's own last report of its runs (slice 263)
    # and of the rules files it reads (slice 385).
    "presence": frozenset(
        {
            "machine_rules.document",
            "machine_rules.machine_id",
            "machine_rules.owner_id",
            "machine_rules.reported_at",
            "machine_runs.document",
            "machine_runs.machine_id",
            "machine_runs.owner_id",
            "machine_runs.reported_at",
            "sessions.client_version",
            "sessions.door_version",
            "sessions.session_id",
            "sessions.member_id",
            "sessions.client",
            "sessions.client_process",
            "sessions.directory",
            "sessions.started_at",
            "sessions.heartbeat_at",
            "sessions.push_confirmed_at",
        }
    ),
}


def _actual_columns(tmp_path: Path) -> set[str]:
    """Every ``table.column`` of a new store, from ``PRAGMA table_info``."""
    with Store.open(tmp_path / "amoeba.sqlite3") as store, store.read() as transaction:
        tables = [
            row[0]
            for row in transaction.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
            if not row[0].startswith(INTERNAL_TABLE_PREFIX)
        ]
        return {
            f"{table}.{row[1]}"
            for table in tables
            for row in transaction.execute(f"PRAGMA table_info({table})")
        }


def test_every_column_is_pinned_under_one_reason(tmp_path: Path) -> None:
    pinned = [column for columns in COLUMN_REASONS.values() for column in columns]

    assert len(pinned) == len(set(pinned)), "a column is under two reasons"
    actual = _actual_columns(tmp_path)
    assert set(pinned) == actual, (
        f"unpinned: {sorted(actual - set(pinned))}; "
        f"pinned but absent: {sorted(set(pinned) - actual)}"
    )


def test_the_store_contract_lists_the_same_columns_under_the_same_reasons() -> None:
    text = STORE_CONTRACT.read_text(encoding="utf-8")

    documented = {reason: _documented(text, reason) for reason in COLUMN_REASONS}

    assert documented == COLUMN_REASONS


def _documented(text: str, reason: str) -> frozenset[str]:
    """The ``table.column`` entries of the contract's ``- **<reason>**:`` item."""
    match = re.search(
        rf"^- \*\*{reason}\*\*:(.*?)(?:\n\n|\n- \*\*|\Z)", text, re.S | re.M
    )
    assert match is not None, f"the store contract has no {reason!r} item"
    return frozenset(re.findall(r"`([a-z_]+\.[a-z_0-9]+)`", match.group(1)))
