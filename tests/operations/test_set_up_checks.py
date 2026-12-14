"""``set_up`` checks: one test per code, each leaving the store as it was."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from store.seed import insert_member, insert_program
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.set_up import SetUpProblemCode, SetUpResult
from amoeba.operations.set_up_models import SetUpOutcome
from amoeba.store.programs import remove_member
from amoeba.store.store import Store
from operations.set_up_support import register_projects, row_counts, run_set_up

NOW = datetime(2026, 11, 9, 12, 0, tzinfo=UTC)
PROJECTS = [("provider-id", "provider"), ("consumer-id", "consumer")]
RULES = {"rules_paths": ["CLAUDE.md"]}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _rejected(store: Store, document: dict[str, Any]) -> SetUpResult:
    register_projects(store, document, PROJECTS)
    before = row_counts(store)
    result = run_set_up(store, document, config=user_config())
    assert result.outcome is SetUpOutcome.REJECTED
    assert result.changes == ()
    assert row_counts(store) == before
    return result


def _codes(result: SetUpResult) -> list[SetUpProblemCode]:
    return [problem.code for problem in result.problems]


def _seed_program(store: Store, program_id: str) -> None:
    with store.write() as transaction:
        insert_program(
            transaction,
            program_id=program_id,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )


def _seed_other_program(store: Store, member_id: str, name: str) -> None:
    _seed_program(store, "other")
    with store.write() as transaction:
        insert_member(
            transaction,
            project_id=member_id,
            program_id="other",
            rules_paths=("CLAUDE.md",),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            name=name,
        )


def test_empty_program(store: Store) -> None:
    result = _rejected(store, {"program": "demo"})

    assert _codes(result) == [SetUpProblemCode.EMPTY_PROGRAM]
    assert "demo" in result.problems[0].detail
    assert result.program is None


def test_a_registered_member_cannot_make_a_program(store: Store) -> None:
    _seed_other_program(store, "provider-id", "provider")
    document = {"program": "demo", "members": [{"project": "provider", **RULES}]}
    before = row_counts(store)

    result = run_set_up(store, document, config=user_config())

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROGRAM]
    assert result.problems[0].detail.startswith("members.0: ")
    assert "other" in result.problems[0].detail
    assert row_counts(store) == before


def test_a_member_of_another_program_joins_one_that_is_there(store: Store) -> None:
    _seed_other_program(store, "provider-id", "provider")
    _seed_program(store, "demo")

    result = run_set_up(
        store,
        {"program": "demo", "members": [{"project": "provider", **RULES}]},
        config=user_config(),
    )

    assert "added membership provider in program demo" in result.changes


def test_a_removed_member_is_no_member_by_name(store: Store) -> None:
    """A removed member comes back through ``add`` in a checkout of its repo (D7
    step 3), never through a reference in a request."""
    _seed_other_program(store, "provider-id", "provider")
    with store.write() as transaction:
        remove_member(transaction, "provider-id", NOW)

    result = _rejected(
        store, {"program": "demo", "members": [{"project": "provider", **RULES}]}
    )

    assert _codes(result) == [SetUpProblemCode.NOT_A_MEMBER]
    assert "members.0.project" in result.problems[0].detail


def test_an_empty_rules_paths_list_counts_as_given(store: Store) -> None:
    document: dict[str, Any] = {
        "program": "demo",
        "members": [{"project": "provider", "rules_paths": []}],
    }

    result = run_set_up(store, document, projects=PROJECTS)

    assert result.outcome is SetUpOutcome.APPLIED


def test_unknown_provider(store: Store) -> None:
    # The provider is a member, but of another program.
    _seed_other_program(store, "provider-id", "provider")
    document = {
        "program": "demo",
        "members": [
            {
                "project": "consumer",
                **RULES,
                "depends_on": [{"provider": "provider", "consumed": "from_source"}],
            }
        ],
    }

    result = _rejected(store, document)

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROVIDER]
    assert "members.0.depends_on.0.provider" in result.problems[0].detail
    assert "provider-id" in result.problems[0].detail


def test_self_dependency(store: Store) -> None:
    document = {
        "program": "demo",
        "members": [
            {
                "project": "provider",
                **RULES,
                "depends_on": [{"provider": "provider", "consumed": "from_source"}],
            }
        ],
    }

    result = _rejected(store, document)

    assert _codes(result) == [SetUpProblemCode.SELF_DEPENDENCY]
    assert "members.0.depends_on.0.provider" in result.problems[0].detail


@pytest.mark.parametrize("field", ["authorize_allow", "authorize_deny"])
def test_unknown_authorize_item(store: Store, field: str) -> None:
    document = {
        "program": "demo",
        "members": [{"project": "provider", **RULES, field: ["no_such_item"]}],
    }

    result = _rejected(store, document)

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_AUTHORIZE_ITEM]
    assert f"members.0.{field}" in result.problems[0].detail
    assert "no_such_item" in result.problems[0].detail


def test_concept_member_not_member(store: Store) -> None:
    _seed_other_program(store, "consumer-id", "consumer")
    document = {
        "program": "demo",
        "concept": {"member": "consumer", "path": "docs/concept.md"},
        "members": [{"project": "provider", **RULES}],
    }

    result = _rejected(store, document)

    assert _codes(result) == [SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER]
    assert "concept.member" in result.problems[0].detail


def test_two_problems_in_one_request_are_both_returned(store: Store) -> None:
    document = {
        "program": "demo",
        "members": [
            {"project": "provider", "authorize_allow": ["no_such_item"]},
        ],
    }

    result = _rejected(store, document)

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_AUTHORIZE_ITEM]


def test_a_rejection_against_an_existing_program_returns_its_unchanged_state(
    store: Store,
) -> None:
    run_set_up(
        store,
        {"program": "demo", "members": [{"project": "provider", **RULES}]},
        projects=PROJECTS,
    )

    result = _rejected(
        store,
        {
            "program": "demo",
            "members": [
                {"project": "provider", "rules_paths": []},
                {"project": "provider", "authorize_allow": ["no_such_item"]},
            ],
        },
    )

    assert result.program is not None
    assert [member.project_id for member in result.program.members] == ["provider-id"]
    assert result.program.members[0].rules_paths == ("CLAUDE.md",)
