"""``list rules``: a row for each checkout, from its own machine's report (slice 385,
D1, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT
from store.question_support import NOW
from store.seed import insert_membership

from amoeba.operations.add import add
from amoeba.operations.list_registry import members_view
from amoeba.operations.list_rules import RulesRow, RulesState, rules_view
from amoeba.operations.set_up_models import SetUpOutcome
from amoeba.store.programs import remove_member
from operations.rules_rows_support import (
    COMMIT,
    add_checkout,
    add_member,
    files_read,
    not_read,
    report,
    report_text,
)
from operations.set_up_support import gathered
from operations.work_support import CONFIG, Rig, open_rig

LATER = timedelta(minutes=5)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    yield opened
    opened.store.close()


def _rows(rig: Rig, program: str | None = "zoo") -> list[RulesRow]:
    return list(rules_view(rig.store, program=program).rules)


def _states(rig: Rig, program: str | None = "zoo") -> list[tuple[str, str | None, str]]:
    return [(r.member_name, r.machine, r.state.value) for r in _rows(rig, program)]


def _paths(row: RulesRow) -> list[str]:
    return [file.path for file in row.files]


def _set_rules(rig: Rig, name: str, *entries: str) -> None:
    """``amoeba add --project <name> --rules ...``, from no project's directory."""
    document = {"project": name, "rules_paths": list(entries)}
    here = gathered(OUTSIDE_ANY_PROJECT)
    result = add(rig.store, CONFIG, document, here=here)
    assert result.outcome is SetUpOutcome.APPLIED, result


# --- one test for each state ---------------------------------------------------------


def test_a_member_with_no_checkout_has_one_row_of_its_own(rig: Rig) -> None:
    add_member(rig, "ape")

    (row,) = _rows(rig)

    assert row == RulesRow(
        state=RulesState.NO_CHECKOUT, member_id="member-ape", member_name="ape"
    )


def test_a_member_that_reads_no_rules_says_so_before_its_first_report(rig: Rig) -> None:
    add_member(rig, "ape", rules=())
    checkout = add_checkout(rig, "ape")
    (before,) = _rows(rig)
    report(rig, files_read(checkout))

    (after,) = _rows(rig)

    assert (before.state, before.reported_at) == (RulesState.NO_RULES, None)
    assert (after.state, after.files) == (RulesState.NO_RULES, ())
    assert (after.target, after.reported_at) == ("main", rig.now)

    _set_rules(rig, "ape", "CLAUDE.md")
    (given,) = _rows(rig)
    assert (given.state, given.reported_at) == (RulesState.NOT_REPORTED, None)
    assert (given.target, given.commit) == (None, None)


def test_a_member_that_stopped_reading_rules_shows_none_of_its_old_files(
    rig: Rig,
) -> None:
    add_member(rig, "ape")
    report(rig, files_read(add_checkout(rig, "ape"), "CLAUDE.md"))
    _set_rules(rig, "ape")

    (row,) = _rows(rig)

    assert (row.state, row.files) == (RulesState.NO_RULES, ())


def test_a_checkout_in_no_report_is_not_reported(rig: Rig) -> None:
    add_member(rig, "ape")
    first = add_checkout(rig, "ape")
    (row,) = _rows(rig)
    assert (row.state, row.machine, row.path) == (
        RulesState.NOT_REPORTED,
        "local",
        "/work/ape",
    )

    report(rig, files_read(first, "CLAUDE.md"))
    add_member(rig, "bear")
    add_checkout(rig, "bear")

    assert _states(rig) == [
        ("ape", "local", "listed"),
        ("bear", "local", "not_reported"),
    ]


def test_a_checkout_that_could_not_be_read_has_the_reason(rig: Rig) -> None:
    add_member(rig, "ape")
    why = "rules entry 'RULES.md' matches no file"
    report(rig, not_read(add_checkout(rig, "ape"), why))

    (row,) = _rows(rig)

    assert (row.state, row.problem) == (RulesState.UNREADABLE, why)
    assert (row.target, row.commit, row.files) == ("main", None, ())
    assert row.reported_at == rig.now


def test_a_read_checkout_lists_its_files_in_the_order_they_are_read(rig: Rig) -> None:
    add_member(rig, "ape", default=True)
    report(rig, files_read(add_checkout(rig, "ape"), "CLAUDE.md", "a/style.md"))

    (row,) = _rows(rig)

    assert row.state is RulesState.LISTED
    assert _paths(row) == ["CLAUDE.md", "a/style.md"]
    assert (row.target, row.commit, row.problem) == ("main", COMMIT, None)
    assert row.reported_at == rig.now


# --- the rows follow what is registered ----------------------------------------------


def test_a_removed_checkout_and_a_removed_member_have_no_row(rig: Rig) -> None:
    add_member(rig, "ape")
    add_member(rig, "bear")
    ape, bear = add_checkout(rig, "ape"), add_checkout(rig, "bear")
    report(rig, files_read(ape, "CLAUDE.md"), files_read(bear, "CLAUDE.md"))

    with rig.store.write() as transaction:
        transaction.execute("DELETE FROM checkouts WHERE checkout_id = ?", (ape,))
        remove_member(transaction, "member-bear", NOW)

    assert _states(rig) == [("ape", None, "no_checkout")]


def test_a_report_says_nothing_about_another_machines_checkout(rig: Rig) -> None:
    add_member(rig, "ape")
    here = add_checkout(rig, "ape")
    there = add_checkout(rig, "ape", rig.beta)

    report(rig, files_read(here, "CLAUDE.md"), files_read(there, "FORGED.md"))

    mine, theirs = _rows(rig)
    assert _paths(mine) == ["CLAUDE.md"]
    assert (theirs.machine, theirs.state) == ("beta", RulesState.NOT_REPORTED)

    rig.advance(LATER)
    report(rig, files_read(there, "OWN.md"), machine=rig.beta)
    mine, theirs = _rows(rig)
    assert _paths(theirs) == ["OWN.md"]
    assert (theirs.reported_at, mine.reported_at) == (rig.now, rig.now - LATER)


def test_a_report_that_cannot_be_read_is_the_reason_of_its_own_checkouts(
    rig: Rig,
) -> None:
    for name in ("ape", "bear"):
        add_member(rig, name)
        add_checkout(rig, name, rig.beta)
    here = add_checkout(rig, "ape")
    report(rig, files_read(here, "CLAUDE.md"))
    report_text(rig, '{"checkouts": 3}', rig.beta)

    rows = _rows(rig)

    broken = [row for row in rows if row.machine == "beta"]
    assert [row.member_name for row in broken] == ["ape", "bear"]
    for row in broken:
        assert row.state is RulesState.UNREADABLE
        assert row.problem is not None
        assert "stored rules report cannot be read" in row.problem
        assert row.reported_at == rig.now
    (whole,) = [row for row in rows if row.machine == "local"]
    assert _paths(whole) == ["CLAUDE.md"]


def test_a_member_in_two_programs_is_listed_once(rig: Rig) -> None:
    add_member(rig, "ape", program="zoo")
    add_member(rig, "bear", program="aviary")
    with rig.store.write() as transaction:
        insert_membership(
            transaction, member_id="member-ape", program_id="aviary", added_at=NOW
        )

    assert [name for name, _, _ in _states(rig, "zoo")] == ["ape"]
    assert [name for name, _, _ in _states(rig, "aviary")] == ["ape", "bear"]
    everyone = [row.member_id for row in _rows(rig, None)]
    assert everyone.count("member-ape") == 1
    members = members_view(rig.store, CONFIG, program=None).members
    assert everyone == [row.project_id for row in members], "the order of list members"


def test_changed_rules_show_in_the_members_at_once_and_here_with_the_next_report(
    rig: Rig,
) -> None:
    add_member(rig, "ape")
    checkout = add_checkout(rig, "ape")
    report(rig, files_read(checkout, "CLAUDE.md"))

    _set_rules(rig, "ape", "RULES.md")

    (member,) = members_view(rig.store, CONFIG, program="zoo").members
    assert member.rules_paths == ("RULES.md",)
    assert _paths(_rows(rig)[0]) == ["CLAUDE.md"]
    report(rig, files_read(checkout, "RULES.md"))
    assert _paths(_rows(rig)[0]) == ["RULES.md"]
