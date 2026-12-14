"""``add`` for a member in one program joining another (slice 267, D4, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.add import add as add_operation
from amoeba.operations.caller import find_member
from amoeba.operations.here_document import HereCheckout
from amoeba.operations.rm import rm
from amoeba.operations.set_up_models import (
    SetUpOutcome,
    SetUpProblemCode,
    SetUpResult,
)
from amoeba.store.memberships import programs_of
from amoeba.store.programs import get_pair, get_program
from amoeba.store.store import Store
from operations.shared_members import snapshot


def _here(name: str) -> HereCheckout:
    return HereCheckout(
        project_id=f"cf-{name}",
        name=name,
        path=f"/work/{name}",
        origin=f"host/{name}",
    )


def _add(store: Store, name: str, document: dict[str, Any]) -> SetUpResult:
    """``add`` run in ``name``'s checkout."""
    return add_operation(store, user_config(), document, here=_here(name))


def _add_named(store: Store, document: dict[str, Any]) -> SetUpResult:
    """``add --project``, which gathers nothing."""
    return add_operation(store, user_config(), document, here=None)


def _rm(store: Store, document: dict[str, Any]) -> SetUpResult:
    return rm(store, user_config(), document, here=None)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    """``linter`` is in ``tools``; ``data`` is in ``trading``."""
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        first = _add(opened, "linter", {"program": "tools"})
        second = _add(opened, "data", {"program": "trading"})
        assert first.outcome is second.outcome is SetUpOutcome.APPLIED
        yield opened


def _join(store: Store) -> None:
    result = _add(store, "linter", {"program": "trading"})
    assert result.outcome is SetUpOutcome.APPLIED


def _codes(result: SetUpResult) -> list[SetUpProblemCode]:
    return [problem.code for problem in result.problems]


def _programs(store: Store, name: str) -> tuple[str, ...]:
    with store.read() as transaction:
        member = find_member(transaction, name)
        assert member is not None
        return programs_of(transaction, member.project_id)


def _has_pair(store: Store, program: str, provider: str, consumer: str) -> bool:
    with store.read() as transaction:
        ends = [find_member(transaction, name) for name in (provider, consumer)]
        assert ends[0] is not None and ends[1] is not None
        return (
            get_pair(transaction, program, ends[0].project_id, ends[1].project_id)
            is not None
        )


def _refused(store: Store, result_of: Any) -> SetUpResult:
    before = snapshot(store)
    result: SetUpResult = result_of()
    assert result.outcome is SetUpOutcome.REJECTED
    assert snapshot(store) == before
    return result


def test_add_joins_from_the_members_checkout(store: Store) -> None:
    result = _add(store, "linter", {"program": "trading"})

    assert result.changes == ("added membership linter in program trading",)
    assert result.program is not None
    assert result.program.program_id == "trading"
    assert _programs(store, "linter") == ("tools", "trading")


def test_add_joins_a_member_named_by_project(store: Store) -> None:
    result = _add_named(store, {"project": "linter", "program": "trading"})

    assert result.changes == ("added membership linter in program trading",)


def test_add_with_a_program_it_is_in_is_unchanged(store: Store) -> None:
    _join(store)
    before = snapshot(store)

    result = _add(store, "linter", {"program": "trading"})

    assert result.outcome is SetUpOutcome.UNCHANGED
    assert snapshot(store) == before


def test_add_with_an_unknown_program_writes_nothing(store: Store) -> None:
    result = _refused(store, lambda: _add(store, "linter", {"program": "typo"}))

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROGRAM]
    assert "tools" in result.problems[0].detail
    assert "trading" in result.problems[0].detail


def test_a_new_member_creates_the_program_it_names(store: Store) -> None:
    result = _add(store, "ui", {"program": "web"})

    assert "created program web" not in result.changes
    assert "added program web" in result.changes
    assert _programs(store, "ui") == ("web",)


def test_add_with_no_program_changes_what_belongs_to_the_member(store: Store) -> None:
    _join(store)

    result = _add(store, "linter", {"rules_paths": ["docs/rules.md"]})

    assert result.changes == ("updated member linter",)
    assert result.program is None
    assert _programs(store, "linter") == ("tools", "trading")


def test_depends_on_needs_a_program_in_two(store: Store) -> None:
    _join(store)
    document = {"depends_on": [{"provider": "data"}]}

    result = _refused(store, lambda: _add(store, "linter", document))
    given = _add(store, "linter", {**document, "program": "trading"})

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert result.problems[0].detail == (
        "--depends-on works on one program and linter is in tools, trading; "
        "add --program ID"
    )
    assert given.outcome is SetUpOutcome.APPLIED
    assert _has_pair(store, "trading", "data", "linter")
    assert not _has_pair(store, "tools", "data", "linter")


def test_concept_needs_a_program_in_two(store: Store) -> None:
    _join(store)
    document = {"concept": {"member": "linter", "path": "docs/c.md"}}

    result = _refused(store, lambda: _add(store, "linter", document))

    assert _codes(result) == [SetUpProblemCode.PROGRAM_REQUIRED]
    assert result.problems[0].detail.startswith("--concept works on one program")


def test_a_removed_member_comes_back_in_every_program_it_was_in(store: Store) -> None:
    _join(store)
    assert _rm(store, {"members": ["linter"]}).outcome is SetUpOutcome.APPLIED

    result = _add(store, "linter", {})

    assert "added member linter" in result.changes
    # A returning member's memberships are part of that line.
    assert not any("membership" in change for change in result.changes)
    assert result.program is None
    assert _programs(store, "linter") == ("tools", "trading")


def test_a_removed_member_comes_back_in_the_program_given_only(store: Store) -> None:
    _join(store)
    _rm(store, {"members": ["linter"]})

    result = _add(store, "linter", {"program": "elsewhere"})

    assert result.outcome is SetUpOutcome.APPLIED
    assert not any("membership" in change for change in result.changes)
    assert _programs(store, "linter") == ("elsewhere",)
    with store.read() as transaction:
        assert get_program(transaction, "elsewhere") is not None


def test_a_bulk_file_naming_an_unknown_program_writes_nothing(store: Store) -> None:
    bulk = {
        "program": "typo",
        "members": [{}, {"project": "data", "rules_paths": ["CLAUDE.md"]}],
    }

    result = _refused(store, lambda: _add(store, "ui", {"bulk": bulk}))

    assert _codes(result) == [SetUpProblemCode.UNKNOWN_PROGRAM]
    assert result.problems[0].detail.startswith("members.1: ")


def test_join_then_leave_puts_the_store_back(store: Store) -> None:
    before = snapshot(store)
    _join(store)

    result = _rm(store, {"members": ["linter"], "program": "trading"})

    assert result.outcome is SetUpOutcome.APPLIED
    assert snapshot(store) == before
