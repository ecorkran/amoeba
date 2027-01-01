"""``set_up`` ``remove``: members soft-removed, pairs deleted, open questions block."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from store.case_support import OPENED_AT
from store.mandate_support import another, given, held, read_back
from store.question_support import NOW, claimed_question, waiting_question
from store.seed import insert_member
from store.user_message_support import end_message, write_message
from store_open import open_local_store

from amoeba.operations.set_up_models import (
    SetUpOutcome,
    SetUpProblemCode,
    SetUpResult,
)
from amoeba.store.answers import add_pm_answer
from amoeba.store.case_values import CaseClosedReason
from amoeba.store.cases import get_case
from amoeba.store.mandate_values import MandateEnd
from amoeba.store.models import QuestionKey
from amoeba.store.programs import get_member_any, get_pair, get_program
from amoeba.store.questions import insert_question
from amoeba.store.store import Store
from amoeba.store.vocabulary import MEMBER_REMOVED_REASON, UserMessageState
from operations.dismiss_support import dismiss_from_cli
from operations.set_up_support import run_set_up

PROJECTS = [
    ("provider-id", "provider"),
    ("consumer-id", "consumer"),
    ("other-id", "other"),
]
RULES = {"rules_paths": ["CLAUDE.md"]}
CLAIMED = QuestionKey("run-claimed", "2026-11-10T11:00:00+00:00")
WAITING = QuestionKey("run-waiting", "2026-11-10T11:05:00+00:00")
ANSWERED = QuestionKey("run-answered", "2026-11-10T11:10:00+00:00")
CONCEPT = {"member": "consumer", "path": "docs/concept.md"}
REMOVE_CONSUMER = {"program": "demo", "remove": {"members": ["consumer-id"]}}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        first = run_set_up(opened, _program(), projects=PROJECTS)
        assert first.outcome is SetUpOutcome.APPLIED
        yield opened


def _program(**extra: Any) -> dict[str, Any]:
    """Provider and a consumer that depends on it."""
    return {
        "program": "demo",
        "members": [
            {"project": "provider", **RULES},
            {
                "project": "consumer",
                **RULES,
                "depends_on": [{"provider": "provider", "consumed": "from_source"}],
            },
        ],
        **extra,
    }


def _set_up(store: Store, document: dict[str, Any]) -> SetUpResult:
    return run_set_up(store, document, projects=PROJECTS)


def _codes(result: SetUpResult) -> list[SetUpProblemCode]:
    return [problem.code for problem in result.problems]


def _removed_at(store: Store, project_id: str) -> object:
    with store.read() as transaction:
        member = get_member_any(transaction, project_id)
    assert member is not None
    return member.removed_at


def _open_question(store: Store, key: QuestionKey, *, waiting: bool) -> None:
    question = (
        waiting_question(key, member_id="consumer-id")
        if waiting
        else claimed_question(key, member_id="consumer-id")
    )
    with store.write() as transaction:
        insert_question(transaction, question, now=NOW)


def _dismiss(store: Store, key: QuestionKey) -> None:
    result = dismiss_from_cli(
        store,
        {"run_id": key.run_id, "reason": "not needed"},
        NOW,
    )
    assert result.outcome.value in ("dismissed", "unchanged"), result


def test_removes_a_pair_then_a_member_and_a_repeat_is_unchanged(store: Store) -> None:
    pair = {"provider": "provider", "consumer": "consumer"}

    pair_result = _set_up(store, {"program": "demo", "remove": {"pairs": [pair]}})
    member_result = _set_up(store, REMOVE_CONSUMER)
    repeat = _set_up(store, REMOVE_CONSUMER)

    assert pair_result.outcome is SetUpOutcome.APPLIED
    assert pair_result.changes == ("removed pair provider-id -> consumer-id",)
    assert member_result.changes == ("removed member consumer",)
    assert member_result.program is not None
    assert [m.project_id for m in member_result.program.members] == ["provider-id"]
    assert repeat.outcome is SetUpOutcome.UNCHANGED
    assert repeat.changes == ()
    with store.read() as transaction:
        assert get_pair(transaction, "demo", "provider-id", "consumer-id") is None
    assert _removed_at(store, "consumer-id") is not None


def test_removing_a_member_takes_its_pairs_with_it(store: Store) -> None:
    result = _set_up(store, {"program": "demo", "remove": {"members": ["provider"]}})

    assert result.changes == ("removed member provider",)
    with store.read() as transaction:
        assert get_pair(transaction, "demo", "provider-id", "consumer-id") is None


def test_removing_an_absent_pair_between_members_changes_nothing(store: Store) -> None:
    result = _set_up(
        store,
        {
            "program": "demo",
            "remove": {"pairs": [{"provider": "consumer", "consumer": "provider"}]},
        },
    )

    assert result.outcome is SetUpOutcome.UNCHANGED


def test_a_removed_member_named_in_a_request_is_not_a_member(store: Store) -> None:
    """A removed member comes back through ``add`` in a checkout of its repo (261 D7
    step 3), not through a reference in a request."""
    _set_up(store, REMOVE_CONSUMER)

    by_name = _set_up(store, {"program": "demo", "members": [{"project": "consumer"}]})
    by_id = _set_up(store, {"program": "demo", "members": [{"project": "consumer-id"}]})

    assert _codes(by_name) == [SetUpProblemCode.NOT_A_MEMBER]
    assert _codes(by_id) == [SetUpProblemCode.NOT_A_MEMBER]
    assert _removed_at(store, "consumer-id") is not None


def test_open_questions_block_the_removal_until_dismissed(store: Store) -> None:
    _open_question(store, CLAIMED, waiting=False)
    _open_question(store, WAITING, waiting=True)

    blocked = _set_up(store, REMOVE_CONSUMER)

    assert _codes(blocked) == [SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS]
    detail = blocked.problems[0].detail
    assert CLAIMED.run_id in detail
    assert WAITING.run_id in detail
    assert "dismiss" in detail
    assert _removed_at(store, "consumer-id") is None

    _dismiss(store, CLAIMED)
    _dismiss(store, WAITING)

    assert _set_up(store, REMOVE_CONSUMER).changes == ("removed member consumer",)


def test_an_answer_not_yet_handed_over_blocks_the_removal_too(store: Store) -> None:
    _open_question(store, ANSWERED, waiting=True)
    with store.write() as transaction:
        add_pm_answer(transaction, ANSWERED, "an answer", now=NOW, via=None)

    blocked = _set_up(store, REMOVE_CONSUMER)

    assert _codes(blocked) == [SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS]
    assert ANSWERED.run_id in blocked.problems[0].detail

    _dismiss(store, ANSWERED)

    assert _set_up(store, REMOVE_CONSUMER).outcome is SetUpOutcome.APPLIED


def test_a_reference_that_is_no_member_is_not_a_member(store: Store) -> None:
    by_name = _set_up(store, {"program": "demo", "remove": {"members": ["other"]}})
    unknown = _set_up(store, {"program": "demo", "remove": {"members": ["stranger"]}})
    bad_pair = _set_up(
        store,
        {
            "program": "demo",
            "remove": {"pairs": [{"provider": "other", "consumer": "consumer"}]},
        },
    )

    assert _codes(by_name) == [SetUpProblemCode.NOT_A_MEMBER]
    assert _codes(unknown) == [SetUpProblemCode.NOT_A_MEMBER]
    assert _codes(bad_pair) == [SetUpProblemCode.NOT_A_MEMBER]
    assert "remove.pairs.0.provider" in bad_pair.problems[0].detail


def test_a_member_of_another_program_is_not_a_member_of_this_one(store: Store) -> None:
    _set_up(store, {"program": "elsewhere", "members": [{"project": "other", **RULES}]})

    result = _set_up(store, {"program": "demo", "remove": {"members": ["other"]}})

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]


def test_a_member_whose_cf_project_is_gone_is_removed_by_its_id(store: Store) -> None:
    with store.write() as transaction:
        insert_member(
            transaction,
            project_id="deleted-in-cf",
            program_id="demo",
            rules_paths=(),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
        )

    result = _set_up(
        store, {"program": "demo", "remove": {"members": ["deleted-in-cf"]}}
    )

    assert result.changes == ("removed member deleted-in-cf",)


def test_the_concept_member_cannot_go_while_the_concept_stays(store: Store) -> None:
    _set_up(store, _program(concept=CONCEPT))

    result = _set_up(store, REMOVE_CONSUMER)

    assert _codes(result) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    assert "concept: null" in result.problems[0].detail
    assert _removed_at(store, "consumer-id") is None


def test_clearing_the_concept_in_the_same_request_removes_both(store: Store) -> None:
    _set_up(store, _program(concept=CONCEPT))

    result = _set_up(store, {**REMOVE_CONSUMER, "concept": None})

    assert result.outcome is SetUpOutcome.APPLIED
    assert "removed member consumer" in result.changes
    assert result.program is not None
    assert result.program.concept is None
    with store.read() as transaction:
        program = get_program(transaction, "demo")
    assert program is not None
    assert program.concept_member is None


def test_moving_the_concept_in_the_same_request_allows_the_removal(
    store: Store,
) -> None:
    _set_up(store, _program(concept=CONCEPT))

    result = _set_up(
        store,
        {
            **REMOVE_CONSUMER,
            "concept": {"member": "provider", "path": "docs/concept.md"},
        },
    )

    assert result.outcome is SetUpOutcome.APPLIED
    assert result.program is not None
    assert result.program.concept is not None
    assert result.program.concept.member == "provider-id"


def test_one_blocked_removal_rejects_the_whole_request(store: Store) -> None:
    _open_question(store, CLAIMED, waiting=False)

    result = _set_up(
        store,
        {"program": "demo", "remove": {"members": ["provider", "consumer"]}},
    )

    assert _codes(result) == [SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS]
    assert result.changes == ()
    assert _removed_at(store, "provider-id") is None
    assert _removed_at(store, "consumer-id") is None
    with store.read() as transaction:
        assert get_pair(transaction, "demo", "provider-id", "consumer-id") is not None


def test_a_removed_members_waiting_messages_of_the_users_are_cancelled(
    store: Store,
) -> None:
    with store.write() as transaction:
        for text in ("open", "undelivered", "answered"):
            message_id = write_message(transaction, text, member_id="consumer-id")
            if text != "open":
                end_message(transaction, message_id, UserMessageState(text))
        write_message(transaction, "to another", member_id="provider-id")

    result = _set_up(store, REMOVE_CONSUMER)

    assert result.changes == ("removed member consumer",)
    with store.read() as transaction:
        rows = transaction.execute(
            "SELECT body, state, reason FROM messages ORDER BY said_id"
        ).fetchall()
        deliveries = transaction.execute("SELECT * FROM deliveries").fetchall()
    assert rows == [
        ("open", "cancelled", MEMBER_REMOVED_REASON),
        ("undelivered", "cancelled", MEMBER_REMOVED_REASON),
        ("answered", "answered", None),
        ("to another", "open", None),
    ]
    assert deliveries == []


def test_a_removed_members_mandates_end_and_the_case_of_a_hold_closes(
    store: Store,
) -> None:
    with store.write() as transaction:
        theirs = given(transaction, another(member_id="consumer-id"))
        case = held(transaction, theirs)
        other = given(
            transaction,
            another(member_id="provider-id", conversation_id="b", said_ids=(20,)),
        )

    result = _set_up(store, REMOVE_CONSUMER)

    assert result.changes == ("removed member consumer",)
    with store.read() as transaction:
        ended = read_back(transaction, theirs.mandate_id)
        assert read_back(transaction, other.mandate_id) == other
        closed = get_case(transaction, case, OPENED_AT)
    assert ended.end_reason is MandateEnd.MEMBER_REMOVED
    assert closed is not None
    assert closed.status.closed_reason is CaseClosedReason.MOVED_ON
