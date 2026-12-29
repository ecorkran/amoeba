"""The steps of a case, called as the hub runs them, for tests (slice 320)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Final

from store.message_support import NOW
from user_configs import user_config

from amoeba.config.user_config import UserConfig
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.steps.dispatch import StepEdges, run_step
from amoeba.operations.steps.models_cases import (
    CaseDeclineOutcome,
    CaseDeclineReply,
    CaseOpenReply,
    CaseSettleOutcome,
    CaseSettleReply,
    CaseTerms,
)
from amoeba.operations.steps.models_said import SaidRecordReply
from amoeba.store.cases import Case, get_case
from amoeba.store.store import Store
from amoeba.wire.times import TICK_BOUND_SECONDS
from operations.message_support import RECIPIENT

CONFIG: Final = user_config()
CONVERSATION: Final = "conversation-1"
SEEN_ENTRY: Final = "entry-seen"
ASKED: Final = "Want me to run the review?"
DECISION: Final = "Yes. Run the review and commit."
OPEN_DAYS: Final = timedelta(days=CONFIG.case_open_days)
KEEP_DAYS: Final = timedelta(days=CONFIG.case_keep_days)
#: How long after its opening a judgement ends.
JUDGED_FOR: Final = timedelta(
    seconds=CONFIG.judge_turn_seconds + 2 * TICK_BOUND_SECONDS
)


def open_document(**changed: Any) -> dict[str, Any]:
    """An opening from the recipient's checkout, with something to judge."""
    return {
        "conversation": CONVERSATION,
        "here": {"project_id": RECIPIENT},
        "directory": "/work",
        "asked": ASKED,
        "message": f"All tasks are done. {ASKED}",
        "message_cut": False,
        "requests": [
            {"entry_uuid": None, "text": "Implement the slice.", "cut": False},
            {"entry_uuid": SEEN_ENTRY, "text": "Go on.", "cut": True},
        ],
        "seen_entries": [SEEN_ENTRY],
        "unjudged": None,
        **changed,
    }


def settle_document(case: int, **changed: Any) -> dict[str, Any]:
    return {
        "case": case,
        "conversation": CONVERSATION,
        "verdict": "settled",
        "text": DECISION,
        "standing": None,
        "said": None,
        "cost_usd": 0.02,
        "seconds": 7.5,
        "look_ups": [],
        "rests_on": [],
        **changed,
    }


class CaseRig:
    """A store, a clock and a config, and the steps called with them."""

    def __init__(self, store: Store) -> None:
        self.store = store
        self.now: datetime = NOW
        self.config: UserConfig = CONFIG

    def later(self, by: timedelta) -> None:
        self.now += by

    def configure(self, **changed: object) -> None:
        self.config = self.config.model_copy(update=changed)

    def run(self, name: str, document: dict[str, Any]) -> object:
        edges = StepEdges(lambda: self.now, lambda: self.config)
        return run_step(name, self.store, document, edges)

    def open(self, **changed: Any) -> CaseOpenReply:
        reply = self.run("case_open", open_document(**changed))
        assert isinstance(reply, CaseOpenReply)
        return reply

    def open_judged(self, **changed: Any) -> tuple[int, CaseTerms]:
        reply = self.open(**changed)
        assert reply.terms is not None
        return reply.case, reply.terms

    def settle(self, case: int, **changed: Any) -> CaseSettleOutcome:
        reply = self.run("case_settle", settle_document(case, **changed))
        assert isinstance(reply, CaseSettleReply)
        return reply.outcome

    def decline(self, case: int, **changed: Any) -> CaseDeclineOutcome:
        document = {
            "case": case,
            "conversation": CONVERSATION,
            "message": "I would rather you decide.",
            **changed,
        }
        reply = self.run("case_decline", document)
        assert isinstance(reply, CaseDeclineReply)
        return reply.outcome

    def say(
        self,
        entry_uuid: str,
        text: str = "No, leave it.",
        *,
        conversation: str = CONVERSATION,
        question: str | None = None,
    ) -> int:
        """He writes; the number of the record."""
        reply = self.run(
            "said_record",
            {
                "session_id": conversation,
                "here": {"project_id": RECIPIENT},
                "directory": "/work",
                "entry": {
                    "entry_uuid": entry_uuid,
                    "text": text,
                    "text_cut": False,
                    "question": question,
                    "question_cut": False,
                },
            },
        )
        assert isinstance(reply, SaidRecordReply)
        return reply.number

    def case(self, number: int) -> Case:
        """The case as a read at the rig's time gives it."""
        with self.store.read() as transaction:
            found = get_case(transaction, number, self.now)
        assert found is not None
        return found

    def count(self) -> int:
        with self.store.read() as transaction:
            row = transaction.execute("SELECT COUNT(*) FROM cases").fetchone()
        return int(row[0])


def said_numbers(records: tuple[SaidRecordView, ...]) -> list[int]:
    return [record.id for record in records]
