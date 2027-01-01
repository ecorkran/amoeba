"""What the tests of the check and of ``decide`` share: a session's words, the check's
input made of them, and the check's reply."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from typing import Any

from transcript_entries import newest_first, pm_prompt

from amoeba.operations.check_input import CheckInput, MainRules, RuleFile, check_input
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_plan import Step
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.store.mandate_values import StepPhase, WorkOrder
from amoeba.store.vocabulary import SaidSource

START = datetime(2026, 12, 14, 13, 0, tzinfo=UTC)
COMMIT = "a" * 40
RULE_TEXT = "# Rules\nPush the main branch after a reviewed merge.\n"
RULES = MainRules((RuleFile("CLAUDE.md", RULE_TEXT, RULE_TEXT),), "main", COMMIT)
NO_RULES = MainRules.none("this repo has no main branch")


def minute(number: int) -> datetime:
    return START + timedelta(minutes=number)


def record(number: int, text: str, question: str | None = None) -> SaidRecordView:
    """The record of the message ``u<number>``."""
    return SaidRecordView(
        id=number,
        source=SaidSource.SESSION,
        session_id="s1",
        entry_uuid=f"u{number}",
        machine="alpha",
        project_id="p",
        directory="/repo",
        text=text,
        text_cut=False,
        question=question,
        question_cut=False,
        written_at=minute(number),
        expires_at=minute(number) + timedelta(days=30),
    )


def on_step(
    slice_number: int | None,
    phase: StepPhase = StepPhase.DESIGN,
    *,
    words: str = "Carry on with 100, each slice end to end.",
) -> ShownMandate:
    """Mandate 3, for initiative 100, on this step or on none."""
    return ShownMandate(
        number=3,
        parts=MandateParts(initiative=100, order=WorkOrder.SLICES),
        words=words,
        step=None if slice_number is None else Step(slice_number, phase),
    )


def typed(*texts: str) -> list[str]:
    """The lines of a transcript with these messages, ``u1`` on, a minute apart."""
    return newest_first(
        *(
            pm_prompt(text, f"u{number}", minute(number))
            for number, text in enumerate(texts, start=1)
        )
    )


def shown(
    *texts: str,
    question: str | None = None,
    rules: MainRules = RULES,
    mandate: ShownMandate | None = None,
) -> CheckInput:
    """The input for a session with these messages, each with its record: ``said 1`` on.
    ``question`` is what the agent had said before each."""
    records = [
        record(number, text, question) for number, text in enumerate(texts, start=1)
    ]
    return check_input(
        typed(*texts), records, rules=rules, root="/repo", mandate=mandate
    )


def listed(action: str, source: str | None, words: str | None, **more: Any) -> Any:
    """An order as the model gives it."""
    return {
        "action": action,
        "on": "the branch",
        "authorized_by": source,
        "words": words,
        "amount_usd": None,
        "limit_usd": None,
        **more,
    }


def check_reply(*orders: Any, **changed: Any) -> str:
    """The check's reply to a clear decision."""
    return json.dumps(
        {
            "clear": True,
            "why": None,
            "orders": list(orders),
            "stopped_by": None,
            **changed,
        }
    )
