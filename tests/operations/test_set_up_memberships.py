"""``set_up`` with no program, and ``remove.memberships`` (slice 267, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from store.message_support import send_request
from store.question_support import claimed_question

from amoeba.operations.set_up_models import (
    SetUpOutcome,
    SetUpProblemCode,
    SetUpResult,
)
from amoeba.store.checkouts import checkouts_of_member
from amoeba.store.memberships import programs_of
from amoeba.store.messages import get_message
from amoeba.store.programs import get_member_any, get_pair, get_program
from amoeba.store.questions import insert_question
from amoeba.store.standing import give_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import MEMBER_REMOVED_REASON, StandingReach
from operations.set_up_support import row_counts, run_set_up
from operations.shared_members import (
    NOW,
    PROJECTS,
    RULES,
    concept,
    join,
    pair,
    snapshot,
    two_programs,
)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    """Provider and consumer are in both programs, the pair in both."""
    with two_programs(tmp_path) as opened:
        join(opened, "provider-id", "second")
        join(opened, "consumer-id", "second")
        pair(opened, "second", "provider-id", "consumer-id")
        yield opened


def _set_up(store: Store, document: dict[str, Any]) -> SetUpResult:
    return run_set_up(store, document, projects=PROJECTS)


def _refused(store: Store, document: dict[str, Any]) -> SetUpResult:
    before = snapshot(store)
    result = _set_up(store, document)
    assert result.outcome is SetUpOutcome.REJECTED
    assert snapshot(store) == before
    return result


def _codes(result: SetUpResult) -> list[SetUpProblemCode]:
    return [problem.code for problem in result.problems]


def _programs(store: Store, member_id: str) -> tuple[str, ...]:
    with store.read() as transaction:
        return programs_of(transaction, member_id)


def _removed(store: Store, member_id: str) -> bool:
    with store.read() as transaction:
        member = get_member_any(transaction, member_id)
    assert member is not None
    return member.removed_at is not None


def _leave(member: str, program: str = "second", **extra: Any) -> dict[str, Any]:
    return {"program": program, "remove": {"memberships": [member]}, **extra}


# --- no program ---------------------------------------------------------------


def test_no_program_changes_a_registered_members_rules_and_no_membership(
    store: Store,
) -> None:
    result = _set_up(
        store, {"members": [{"project": "consumer", "rules_paths": ["docs/r.md"]}]}
    )

    assert result.outcome is SetUpOutcome.APPLIED
    assert result.program is None
    assert result.changes == ("updated member consumer",)
    assert _programs(store, "consumer-id") == ("demo", "second")


@pytest.mark.parametrize(
    ("document", "field"),
    [
        ({"concept": None, "members": [{"project": "consumer"}]}, "concept"),
        ({"concept": {"member": "consumer", "path": "docs/c.md"}}, "concept"),
        (
            {
                "members": [
                    {
                        "project": "consumer",
                        "depends_on": [
                            {"provider": "provider", "consumed": "from_source"}
                        ],
                    }
                ]
            },
            "members.0.depends_on",
        ),
        (
            {"remove": {"pairs": [{"provider": "provider", "consumer": "consumer"}]}},
            "remove.pairs",
        ),
        ({"remove": {"memberships": ["consumer"]}}, "remove.memberships.0"),
        ({"members": [{**RULES}]}, "members.0 (a new member)"),
    ],
)
def test_no_program_refuses_what_works_on_one(
    store: Store, document: dict[str, Any], field: str
) -> None:
    result = _refused(store, document)

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert result.problems[0].detail.startswith(f"{field}: ")
    assert result.program is None


def test_no_program_still_checks_authorize_keys(store: Store) -> None:
    result = _refused(
        store, {"members": [{"project": "consumer", "authorize_allow": ["nope"]}]}
    )

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_AUTHORIZE_ITEM]


def test_no_program_removes_a_member_of_any_program_whole(store: Store) -> None:
    result = _set_up(store, {"remove": {"members": ["consumer", "other"]}})

    assert result.changes == ("removed member consumer", "removed member other")
    assert _removed(store, "consumer-id")
    assert _removed(store, "other-id")
    assert _programs(store, "consumer-id") == ("demo", "second")


def test_no_program_removing_no_member_is_not_a_member(store: Store) -> None:
    result = _refused(store, {"remove": {"members": ["stranger"]}})

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]
    assert "any program" in result.problems[0].detail


# --- leaving one program ------------------------------------------------------


def test_leaving_one_of_two_programs_touches_only_that_program(store: Store) -> None:
    with store.write() as transaction:
        insert_question(transaction, claimed_question(member_id="other-id"), now=NOW)
        send_request(
            transaction, "m-1", from_member="provider-id", to_member="consumer-id"
        )
        give_standing(
            transaction, "yes", StandingReach.MEMBER, None, "consumer-id", NOW
        )
    before = snapshot(store, without=("memberships", "dependency_pairs"))
    with store.read() as transaction:
        checkouts = checkouts_of_member(transaction, "consumer-id")

    result = _set_up(store, _leave("consumer"))

    assert result.changes == ("removed membership consumer in program second",)
    assert snapshot(store, without=("memberships", "dependency_pairs")) == before
    assert _programs(store, "consumer-id") == ("demo",)
    with store.read() as transaction:
        assert checkouts_of_member(transaction, "consumer-id") == checkouts
        assert get_pair(transaction, "second", "provider-id", "consumer-id") is None
        assert get_pair(transaction, "demo", "provider-id", "consumer-id") is not None


def test_leaving_the_last_program_removes_the_member(store: Store) -> None:
    assert _set_up(store, _leave("consumer")).outcome is SetUpOutcome.APPLIED
    with store.write() as transaction:
        send_request(
            transaction, "m-1", from_member="consumer-id", to_member="provider-id"
        )

    result = _set_up(store, _leave("consumer", "demo"))

    assert result.changes == ("removed member consumer",)
    assert _removed(store, "consumer-id")
    assert _programs(store, "consumer-id") == ("demo",)
    with store.read() as transaction:
        assert checkouts_of_member(transaction, "consumer-id") == ()
        message = get_message(transaction, "m-1")
    assert message is not None
    assert message.reason == MEMBER_REMOVED_REASON


def test_a_removed_member_leaving_changes_nothing(store: Store) -> None:
    _set_up(store, {"remove": {"members": ["consumer"]}})

    result = _set_up(store, _leave("consumer-id"))

    assert result.outcome is SetUpOutcome.UNCHANGED
    assert _programs(store, "consumer-id") == ("demo", "second")


def test_leaving_a_program_it_is_not_in_lists_its_programs(store: Store) -> None:
    result = _refused(store, _leave("other", "demo"))

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]
    assert result.problems[0].detail.startswith("remove.memberships.0: ")
    assert "it is in 'second'" in result.problems[0].detail


def test_a_removal_from_a_program_that_does_not_exist_is_unknown_program(
    store: Store,
) -> None:
    result = _refused(store, _leave("consumer", "typo"))

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROGRAM]
    assert "demo" in result.problems[0].detail


@pytest.mark.parametrize(
    "document",
    [
        _leave("consumer", members=[{"project": "consumer"}]),
        {
            "program": "second",
            "remove": {"members": ["consumer"], "memberships": ["consumer-id"]},
        },
        {
            "program": "second",
            "remove": {
                "memberships": ["consumer"],
                "pairs": [{"provider": "provider", "consumer": "consumer"}],
            },
        },
        _leave(
            "provider",
            members=[
                {
                    "project": "consumer",
                    "depends_on": [{"provider": "provider", "consumed": "from_source"}],
                }
            ],
        ),
    ],
)
def test_leaving_contradictions_are_malformed(
    store: Store, document: dict[str, Any]
) -> None:
    before = row_counts(store)

    result = _refused(store, document)

    assert set(_codes(result)) == {SetUpProblemCode.MALFORMED}
    assert row_counts(store) == before


def test_an_open_question_blocks_only_the_last_program(store: Store) -> None:
    with store.write() as transaction:
        insert_question(transaction, claimed_question(member_id="consumer-id"), now=NOW)

    assert _set_up(store, _leave("consumer")).outcome is SetUpOutcome.APPLIED
    result = _refused(store, _leave("consumer", "demo"))

    assert _codes(result) == [SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS]
    assert result.problems[0].detail.startswith("remove.memberships.0: ")


# --- the concept member -------------------------------------------------------


def test_leaving_holds_the_concept_of_that_program_only(store: Store) -> None:
    concept(store, "second", "consumer-id")

    result = _refused(store, _leave("consumer"))
    left = _set_up(store, _leave("consumer", concept=None))

    assert _codes(result) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    assert result.problems[0].concept_programs == ("second",)
    assert "concept: null" in result.problems[0].detail
    assert left.outcome is SetUpOutcome.APPLIED
    with store.read() as transaction:
        program = get_program(transaction, "second")
    assert program is not None
    assert program.concept_member is None


def test_leaving_is_allowed_while_holding_another_programs_concept(
    store: Store,
) -> None:
    concept(store, "demo", "consumer-id")

    assert _set_up(store, _leave("consumer")).outcome is SetUpOutcome.APPLIED


@pytest.mark.parametrize(
    "document",
    [
        {"remove": {"members": ["consumer"]}},
        {"program": "demo", "concept": None, "remove": {"members": ["consumer"]}},
    ],
)
def test_removing_whole_names_every_concept_it_holds(
    store: Store, document: dict[str, Any]
) -> None:
    concept(store, "demo", "consumer-id")
    concept(store, "second", "consumer-id")

    result = _refused(store, document)

    assert _codes(result) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    cleared = document.get("program")
    assert result.problems[0].concept_programs == tuple(
        program for program in ("demo", "second") if program != cleared
    )
