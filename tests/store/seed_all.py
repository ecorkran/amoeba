"""One row in every table of the store, through the store's own SQL (slice 264).

``seed_every_table`` writes a row in each record table and in `sessions`,
`session_reports`, `machine_runs`, `machine_rules`, `call_results` and `adoption`, for
the tests of the table list, the emptying and the load. `view_codes` and `view_sign_ins`
are the two tables it leaves empty: the tests of the emptying and the load add their
rows with `insert_code` and `insert_sign_in`. The store is opened acting as a machine
(``open_local_store``).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from amoeba.store import sql_wakes
from amoeba.store.adoption import INSERT_ADOPTION
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.call_results import keep
from amoeba.store.case_values import CaseEntryPoint, CaseReason, CaseState
from amoeba.store.deliveries import write_delivery
from amoeba.store.machine_rules import put_machine_rules
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.mandate_values import MandateState, StepState
from amoeba.store.message_rejections import record_rejection
from amoeba.store.messages import insert_request
from amoeba.store.models import Session
from amoeba.store.releases import insert_release
from amoeba.store.row_values import encode_timestamp
from amoeba.store.said import NewSaid, record_said
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.standing import give_standing
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import (
    ConsumedMode,
    DeliveryEvent,
    QuestionState,
    ReportSource,
    ResumeOutcome,
    SessionState,
    StandingReach,
)
from store.case_support import case_row, insert_case_row
from store.mandate_support import insert_row, mandate_row, step_row
from store.seed import (
    insert_answer,
    insert_checkout,
    insert_member,
    insert_membership,
    insert_pair,
    insert_program,
    insert_question,
)

NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
PROGRAM = "seeded"
SECOND_PROGRAM = "seeded-too"
PROVIDER = "provider"
CONSUMER = "consumer"
RUN_ID = "run-1"
PAUSED_AT = "2026-11-20T11:00:00Z"
SHA256 = "a" * 64


def _registry(transaction: Transaction) -> None:
    insert_program(
        transaction,
        program_id=PROGRAM,
        concept_member=None,
        concept_path=None,
        registered_at=NOW,
        updated_at=NOW,
    )
    for member in (PROVIDER, CONSUMER):
        insert_member(
            transaction,
            project_id=member,
            program_id=PROGRAM,
            rules_paths=(),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            name=member,
        )
        insert_checkout(
            transaction,
            member_id=member,
            cf_project_id=member,
            path=f"/work/{member}",
            now=NOW,
        )
    insert_pair(
        transaction,
        program_id=PROGRAM,
        provider_id=PROVIDER,
        consumer_id=CONSUMER,
        consumed=ConsumedMode.FROM_SOURCE,
        registered_at=NOW,
        updated_at=NOW,
    )
    # The provider is in a second program, so a member with two memberships is one
    # of the rows every consumer of this seed carries (267).
    insert_program(
        transaction,
        program_id=SECOND_PROGRAM,
        concept_member=None,
        concept_path=None,
        registered_at=NOW,
        updated_at=NOW,
    )
    insert_membership(
        transaction, member_id=PROVIDER, program_id=SECOND_PROGRAM, added_at=NOW
    )
    insert_release(transaction, PROVIDER, "abc123", "1.0.0", "a change", ("a",), NOW)


def _mandate(transaction: Transaction) -> None:
    """A mandate that is held, with a step it claimed and the case that says why."""
    row = mandate_row(MandateState.HELD, member_id=CONSUMER)
    mandate = insert_row(transaction, "mandates", row)
    insert_row(transaction, "mandate_steps", step_row(mandate, StepState.DONE))
    held = case_row(
        CaseState.FOR_PM,
        entry_point=CaseEntryPoint.MANDATE.value,
        mandate_id=mandate,
        reason=CaseReason.MANDATE_HELD.value,
    )
    insert_case_row(transaction, held)


def _work(transaction: Transaction) -> None:
    insert_question(
        transaction,
        run_id=RUN_ID,
        paused_at=PAUSED_AT,
        member_id=CONSUMER,
        question="What is the limit?",
        checkout="/work/consumer",
        state=QuestionState.ANSWERED,
        answering_run_id=None,
        waiting_reason=None,
        claimed_at=NOW,
        updated_at=NOW,
    )
    insert_answer(
        transaction,
        run_id=RUN_ID,
        paused_at=PAUSED_AT,
        answered_by=AnsweredBy.PM,
        answer="Three hundred lines.",
        recorded_at=NOW,
        resume_outcome=ResumeOutcome.RESUMED,
    )
    give_standing(transaction, "Keep it small.", StandingReach.ALL, None, None, NOW)
    message = insert_request(
        transaction,
        message_id="request-1",
        from_member=CONSUMER,
        to_member=PROVIDER,
        parent_id=None,
        parent_depth=None,
        subject="A column",
        body="Please add it.",
        ttl=timedelta(days=30),
        now=NOW,
    )
    write_delivery(transaction, PROVIDER, message.message_id, DeliveryEvent.SENT, NOW)
    record_rejection(
        transaction, CONSUMER, "send", "nobody", None, None, "malformed", "no one", NOW
    )
    acting = transaction.acting("wakes")
    transaction.execute(
        sql_wakes.INSERT_WAKE,
        (
            "wake-1",
            PROVIDER,
            "/work/provider",
            "true",
            encode_timestamp(NOW),
            encode_timestamp(NOW + timedelta(minutes=5)),
            "wake-1-log",
            None,
            None,
            None,
            None,
            None,
            acting.owner_id,
            acting.machine_id,
        ),
    )


def _said(transaction: Transaction) -> None:
    record_said(
        transaction,
        NewSaid(
            session_id="session-1",
            entry_uuid="entry-1",
            project_id=CONSUMER,
            directory="/work/consumer",
            text="merge it now",
            text_cut=False,
            question=None,
            question_cut=False,
        ),
        now=NOW,
        expires_at=NOW + timedelta(days=30),
    )


def _case(transaction: Transaction) -> None:
    insert_case_row(transaction, case_row(CaseState.JUDGING, member_id=CONSUMER))


def _hub_side(transaction: Transaction) -> None:
    session = Session(
        session_id="session-1",
        member_id=CONSUMER,
        client="claude-code",
        directory="/work/consumer",
        started_at=NOW,
        heartbeat_at=NOW,
        push_confirmed_at=None,
        client_version="9.9.9",
        door_version=5,
    )
    upsert_session(transaction, session)
    add_report(
        transaction,
        session,
        state=SessionState.WORKING,
        line="Reading the plan",
        source=ReportSource.AGENT,
        hook_order=None,
        conversation_id="conversation-1",
        now=NOW,
    )
    put_machine_runs(transaction, "{}", NOW)
    put_machine_rules(transaction, "{}", NOW)
    machine_id = transaction.acting("call_results").machine_id
    keep(transaction, machine_id, "call-1", "list", "hash", "{}", NOW)
    transaction.execute(INSERT_ADOPTION, (SHA256, encode_timestamp(NOW), "{}"))


def seed_every_table(store: Store) -> None:
    """One committed transaction that fills every table but `view_codes` and
    `view_sign_ins`, which the tests that need them fill (see the module docstring)."""
    with store.write() as transaction:
        _registry(transaction)
        _work(transaction)
        _mandate(transaction)
        _said(transaction)
        _case(transaction)
        _hub_side(transaction)
