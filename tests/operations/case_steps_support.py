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
from amoeba.store.case_orders import CaseOrder, orders_of
from amoeba.store.cases import Case, get_case
from amoeba.store.standing import give_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import StandingReach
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
    """A settling as the hook sends it: a decision has a check, which lists nothing."""
    settled = changed.get("verdict", "settled") == "settled"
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
        "check": check_document() if settled else None,
        "rule": None,
        "detail": None,
        "needs": None,
        "question": None,
        "recommendation": None,
        **changed,
    }


def source_document(kind: str, words: str, **changed: Any) -> dict[str, Any]:
    """Where an order is allowed: ``number``, or ``path`` and ``commit``."""
    return {
        "kind": kind,
        "number": None,
        "path": None,
        "commit": None,
        "words": words,
        **changed,
    }


def said_source(number: int, words: str) -> dict[str, Any]:
    return source_document("said", words, number=number)


def standing_source(number: int, words: str) -> dict[str, Any]:
    return source_document("standing", words, number=number)


def rule_source(words: str, path: str = "CLAUDE.md") -> dict[str, Any]:
    return source_document("rule", words, path=path, commit="f00ba4")


def order_document(
    action: str, source: dict[str, Any] | None = None, **changed: Any
) -> dict[str, Any]:
    return {
        "action": action,
        "on": "version 0.9.0",
        "amount_usd": None,
        "limit_usd": None,
        "source": source,
        **changed,
    }


def check_document(*orders: dict[str, Any], **changed: Any) -> dict[str, Any]:
    """What the check read, as the hook sends it."""
    return {
        "stopped": False,
        "words_left_out": False,
        "orders": list(orders),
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
        cut: bool = False,
    ) -> int:
        """He writes; the number of the record, which has only the start if ``cut``."""
        reply = self.run(
            "said_record",
            {
                "session_id": conversation,
                "here": {"project_id": RECIPIENT},
                "directory": "/work",
                "entry": {
                    "entry_uuid": entry_uuid,
                    "text": text,
                    "text_cut": cut,
                    "question": question,
                    "question_cut": False,
                },
            },
        )
        assert isinstance(reply, SaidRecordReply)
        return reply.number

    def stand(self, text: str) -> int:
        """He gives a standing answer that reaches everything; its number."""
        with self.store.write() as transaction:
            number, _ = give_standing(
                transaction, text, StandingReach.ALL, None, None, self.now
            )
        return number

    def orders(self, number: int) -> tuple[CaseOrder, ...]:
        with self.store.read() as transaction:
            return orders_of(transaction, number)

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
