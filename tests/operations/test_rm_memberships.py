"""``rm`` with members in several programs (slice 267, D4, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import DEFAULT_WORKTREE
from user_configs import user_config

from amoeba.operations.caller import find_member
from amoeba.operations.set_up_models import (
    SetUpOutcome,
    SetUpProblemCode,
    SetUpResult,
)
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_pair, get_program
from amoeba.store.store import Store
from operations.rm_placed import rm
from operations.set_up_support import DIRECTORY, RECORDED_NAME, FakeCf, run_set_up
from operations.shared_members import (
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
    """Consumer is in both programs, and the working directory's member in ``demo``."""
    with two_programs(tmp_path) as opened:
        added = run_set_up(
            opened, {"program": "demo", "members": [{**RULES}]}, projects=PROJECTS
        )
        assert added.outcome is SetUpOutcome.APPLIED
        join(opened, "consumer-id", "second")
        yield opened


def _rm(store: Store, document: dict[str, Any] | None = None) -> SetUpResult:
    return rm(
        store,
        user_config(),
        document or {},
        directory=DIRECTORY,
        run=FakeCf(directory_fixture=DEFAULT_WORKTREE, projects=PROJECTS),
    )


def _codes(result: SetUpResult) -> list[SetUpProblemCode]:
    return [problem.code for problem in result.problems]


def _programs(store: Store, member_id: str) -> tuple[str, ...]:
    with store.read() as transaction:
        return programs_of(transaction, member_id)


def _has_pair(store: Store, program: str, provider: str, consumer: str) -> bool:
    with store.read() as transaction:
        return get_pair(transaction, program, provider, consumer) is not None


def _caller_id(store: Store) -> str:
    with store.read() as transaction:
        member = find_member(transaction, RECORDED_NAME)
    assert member is not None
    return member.project_id


def test_rm_takes_a_member_of_two_programs_out_of_both(store: Store) -> None:
    result = _rm(store, {"members": ["consumer"]})

    assert result.changes == ("removed member consumer",)
    assert result.program is None
    assert _programs(store, "consumer-id") == ("demo", "second")


def test_rm_with_a_program_leaves_it(store: Store) -> None:
    result = _rm(store, {"members": ["consumer"], "program": "second"})

    assert result.changes == ("removed membership consumer in program second",)
    assert result.program is not None
    assert result.program.program_id == "second"
    assert _programs(store, "consumer-id") == ("demo",)


def test_rm_with_a_program_and_nothing_named_means_the_callers_member(
    store: Store,
) -> None:
    member_id = _caller_id(store)
    join(store, member_id, "second")

    result = _rm(store, {"program": "demo"})

    assert result.changes == (f"removed membership {RECORDED_NAME} in program demo",)
    assert _programs(store, member_id) == ("second",)


def test_rm_with_a_program_that_does_not_exist_is_unknown_program(
    store: Store,
) -> None:
    before = snapshot(store)

    result = _rm(store, {"members": ["consumer"], "program": "typo"})

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROGRAM]
    assert snapshot(store) == before


def test_rm_with_a_program_it_is_not_in_lists_its_programs(store: Store) -> None:
    result = _rm(store, {"members": ["other"], "program": "demo"})

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]
    assert "it is in 'second'" in result.problems[0].detail


def test_a_removed_member_leaving_a_program_is_unchanged(store: Store) -> None:
    _rm(store, {"members": ["consumer"]})

    result = _rm(store, {"members": ["consumer-id"], "program": "second"})

    assert result.outcome is SetUpOutcome.UNCHANGED


def test_the_concept_of_the_program_left_needs_concept(store: Store) -> None:
    concept(store, "second", "consumer-id")
    document = {"members": ["consumer"], "program": "second"}

    refused = _rm(store, document)
    left = _rm(store, {**document, "concept": True})

    assert _codes(refused) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    assert left.changes == (
        "updated program second",
        "removed membership consumer in program second",
    )


def test_two_concepts_are_one_refusal_naming_both(store: Store) -> None:
    concept(store, "demo", "consumer-id")
    concept(store, "second", "consumer-id")

    result = _rm(store, {"members": ["consumer"]})

    assert _codes(result) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    assert result.problems[0].concept_programs == ("demo", "second")


def test_a_pair_in_one_program_is_removed_there(store: Store) -> None:
    result = _rm(store, {"pairs": ["provider:consumer"]})

    assert result.changes == ("removed pair provider-id -> consumer-id",)
    assert not _has_pair(store, "demo", "provider-id", "consumer-id")


def test_a_pair_in_two_programs_needs_one(store: Store) -> None:
    join(store, "provider-id", "second")
    pair(store, "second", "provider-id", "consumer-id")

    result = _rm(store, {"pairs": ["provider:consumer"]})

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert result.problems[0].detail == (
        "--pair works on one program and the pair provider:consumer is in demo, "
        "second; add --program ID"
    )
    assert _has_pair(store, "demo", "provider-id", "consumer-id")


def test_pairs_in_different_programs_need_one(store: Store) -> None:
    pair(store, "second", "consumer-id", "other-id")

    result = _rm(store, {"pairs": ["provider:consumer", "consumer:other"]})

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert "the pairs are in demo, second" in result.problems[0].detail


def test_a_pair_with_a_program_leaves_the_other_programs_pair(store: Store) -> None:
    join(store, "provider-id", "second")
    pair(store, "second", "provider-id", "consumer-id")

    _rm(store, {"pairs": ["provider:consumer"], "program": "demo"})

    assert not _has_pair(store, "demo", "provider-id", "consumer-id")
    assert _has_pair(store, "second", "provider-id", "consumer-id")


@pytest.mark.parametrize(
    ("given", "program"),
    [("consumer:provider", "demo"), ("provider:other", None)],
)
def test_a_pair_in_no_program_is_unchanged(
    store: Store, given: str, program: str | None
) -> None:
    before = snapshot(store)

    result = _rm(store, {"pairs": [given]})

    assert result.outcome is SetUpOutcome.UNCHANGED
    assert (None if result.program is None else result.program.program_id) == program
    assert snapshot(store) == before


def test_a_pair_in_no_program_is_dropped_beside_another(store: Store) -> None:
    result = _rm(store, {"pairs": ["provider:other", "provider:consumer"]})

    assert result.changes == ("removed pair provider-id -> consumer-id",)


def test_a_pair_with_an_end_that_was_never_a_member(store: Store) -> None:
    result = _rm(store, {"pairs": ["provider:stranger"]})

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]


def test_concept_from_a_checkout_in_two_programs_needs_one(store: Store) -> None:
    join(store, _caller_id(store), "second")

    result = _rm(store, {"concept": True})

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert result.problems[0].detail == (
        f"--concept works on one program and {RECORDED_NAME} is in demo, second; "
        "add --program ID"
    )


def test_concept_takes_the_program_of_the_pair(store: Store) -> None:
    concept(store, "demo", "consumer-id")

    result = _rm(store, {"concept": True, "pairs": ["provider:consumer"]})

    assert result.changes == (
        "updated program demo",
        "removed pair provider-id -> consumer-id",
    )


def test_a_member_with_concept_and_no_program_is_removed_whole(store: Store) -> None:
    concept(store, "demo", _caller_id(store))

    result = _rm(store, {"members": [RECORDED_NAME], "concept": True})

    assert result.changes == (
        "updated program demo",
        f"removed member {RECORDED_NAME}",
    )
    with store.read() as transaction:
        program = get_program(transaction, "demo")
    assert program is not None
    assert program.concept_member is None


def test_members_of_two_programs_with_concept_need_one(store: Store) -> None:
    result = _rm(store, {"members": ["provider", "other"], "concept": True})

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert "the members named are in demo, second" in result.problems[0].detail
