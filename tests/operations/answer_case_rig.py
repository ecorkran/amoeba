"""Calls of ``answer`` and ``dismiss`` for a case, through each door (slice 324)."""

from __future__ import annotations

from datetime import datetime

from amoeba.operations.answer import (
    AnswerOutcome,
    AnswerRecorded,
    AnswerResult,
    record_answer,
)
from amoeba.operations.answer_case import AnsweredCase
from amoeba.operations.dismiss import DismissResult, dismiss
from amoeba.operations.page_calls import run_page_call
from amoeba.operations.served_types import ServedEdges
from amoeba.store.case_values import CaseNeeds
from amoeba.store.cases import Case, get_case
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door, SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.needs_you_rig import CONVERSATION, SESSION, asks, session_says
from operations.work_support import CONFIG, AnyRig, Rig

QUESTION = "Should the page keep the old layout?"
RECOMMENDED = "Use the new layout."
TEXT = "Keep the old one."


def asks_to_decide(rig: Rig, recommendation: str | None = RECOMMENDED) -> int:
    """A case that leaves ``QUESTION`` to the user, with its number."""
    return asks(
        rig,
        needs=CaseNeeds.DECISION.value,
        question=QUESTION,
        recommendation=recommendation,
    )


def edges_of(rig: AnyRig) -> ServedEdges:
    return ServedEdges(lambda: rig.now, lambda: CONFIG, DOOR_VERSION)


def session_reports(
    rig: Rig,
    state: SessionState = SessionState.WAITING,
    *,
    door_version: int = DOOR_VERSION,
    push_confirmed_at: datetime | None = None,
) -> None:
    """The session of the conversation is live and has just reported ``state``."""
    session_says(
        rig,
        SESSION,
        state,
        "Say the word.",
        conversation=CONVERSATION,
        door_version=door_version,
        push_confirmed_at=push_confirmed_at,
    )


def answer(rig: AnyRig, door: Door = Door.PAGE, **document: object) -> AnswerResult:
    """``answer`` as the door makes it; a page's call as its sign-in makes it."""
    document = {"text": TEXT, **document}
    if document["text"] is None:
        del document["text"]
    if door is Door.PAGE:
        recorded = run_page_call("answer", rig.store, document, edges_of(rig))
        assert isinstance(recorded, AnswerRecorded)
        assert recorded.claim is None
        return recorded.result
    return record_answer(
        rig.store,
        CONFIG,
        document,
        now=rig.now,
        via=door,
        door_version=DOOR_VERSION,
    ).result


def answered(rig: AnyRig, door: Door = Door.PAGE, **document: object) -> AnsweredCase:
    """``answer``, which must close its case."""
    result = answer(rig, door, **document)
    assert result.outcome is AnswerOutcome.RECORDED, result
    assert result.case is not None
    assert (result.key, result.answer_seq, result.resume) == (None, None, None)
    return result.case


def dismissed(rig: AnyRig, door: Door = Door.PAGE, **document: object) -> DismissResult:
    if door is Door.PAGE:
        result = run_page_call("dismiss", rig.store, document, edges_of(rig))
        assert isinstance(result, DismissResult)
        return result
    return dismiss(
        rig.store,
        CONFIG,
        document,
        clock=lambda: rig.now,
        via=door,
        door_version=DOOR_VERSION,
    )


def case_of(rig: AnyRig, number: int) -> Case:
    with rig.store.read() as transaction:
        case = get_case(transaction, number, rig.now)
    assert case is not None
    return case


def count(store: Store, table: str) -> int:
    with store.read() as transaction:
        row = transaction.execute(f"SELECT COUNT(*) FROM {table}").fetchone()  # noqa: S608
    return int(row[0])
