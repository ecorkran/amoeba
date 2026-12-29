"""The text of bare ``list``, exact (slice 269, D5, D3, D2)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from amoeba.cli.render.listing import CUT_QUESTION_NOTE, render_default_list
from amoeba.cli.render.registry import MEMBERS_IN_JSON_NOTE, NO_MEMBERS
from amoeba.cli.render.text import COLUMNS, ELLIPSIS
from amoeba.operations.list_registry import CheckoutRow, MemberRow
from amoeba.operations.list_view import DefaultListView, SettledEntry
from amoeba.operations.status_models import HereEntry, HereKind, StatusOutcome
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.vocabulary import ClosedReason, RulesFrom

HOME = Path("/home/nobody")
SETTLED_AT = datetime(2026, 11, 12, 12, 0, tzinfo=UTC)
HERE = HereEntry(kind=HereKind.MEMBER, member="core", programs=("trading",))
ROW = MemberRow(
    project_id="id-core",
    name="core",
    path=f"{HOME}/core",
    in_context_forge=True,
    origin=None,
    checkouts=(
        CheckoutRow(
            machine="local",
            path=f"{HOME}/core",
            cf_project_id="cf-core",
            wake_command=None,
        ),
    ),
    programs=("trading",),
    rules_from=RulesFrom.CONFIG_DEFAULT,
    rules_paths=("CLAUDE.md",),
    authorize_allow=(),
    authorize_deny=(),
    wake_command=None,
    depends_on=(),
)


def _view(
    *,
    programs: tuple[str, ...] = ("trading",),
    members: tuple[MemberRow, ...] = (ROW,),
    settled: tuple[SettledEntry, ...] | None = None,
    here: HereEntry = HERE,
) -> DefaultListView:
    return DefaultListView(
        outcome=StatusOutcome.LISTED,
        here=here,
        here_id="id-core" if here.kind is HereKind.MEMBER else None,
        programs=programs,
        members=members,
        settled=settled,
    )


def _text(view: DefaultListView, program: str | None = None) -> str:
    return render_default_list(view, program=program, home=HOME)


def _entry(**fields: object) -> SettledEntry:
    values: dict[str, object] = {
        "programs": ("trading",),
        "member_id": "id-core",
        "member_name": "core",
        "run_id": "run-2",
        "paused_at": "2026-11-12T06:00:00+00:00",
        "question": "Which branch?",
        "ended": AnsweredBy.PM,
        "settled_at": SETTLED_AT,
    }
    return SettledEntry.model_validate({**values, **fields})


def test_the_here_line_the_title_and_the_members_table() -> None:
    assert _text(_view()) == (
        "Here: core, a member of program trading\n"
        "\n"
        "Members: program trading\n"
        "  Member       Programs  Rules    Machines  Path\n"
        "  ───────────  ────────  ───────  ────────  ──────\n"
        "  core (here)  trading   default  local     ~/core\n"
        "  Default rules: CLAUDE.md\n"
        f"  {MEMBERS_IN_JSON_NOTE}\n"
    )


@pytest.mark.parametrize(
    ("programs", "title"),
    [
        (("trading",), "Members: program trading"),
        (("trading", "hollow"), "Members: every program"),
    ],
    ids=["one-program", "an-empty-program-beside-one-with-members"],
)
def test_the_title_names_the_programs_covered(
    programs: tuple[str, ...], title: str
) -> None:
    assert title in _text(_view(programs=programs)).splitlines()


@pytest.mark.parametrize("programs", [(), ("hollow",)], ids=["none", "empty-one"])
def test_no_members_in_scope_prints_one_line_under_here(
    programs: tuple[str, ...],
) -> None:
    here = HereEntry(kind=HereKind.NOT_A_PROJECT)

    text = _text(_view(programs=programs, members=(), here=here))

    assert text == f"Here: not a Context Forge project\n\n{NO_MEMBERS}\n"


def test_only_the_row_of_the_caller_is_marked() -> None:
    """By its id: another member may be shown under the same name."""
    twin = ROW.model_copy(update={"project_id": "id-twin"})

    text = _text(_view(members=(ROW, twin)))

    assert text.count("(here)") == 1


def test_settled_is_a_table_titled_from_program() -> None:
    settled = (_entry(), _entry(ended=ClosedReason.DISMISSED, member_name=None))

    text = _text(_view(settled=settled))

    assert text.split("\n\n")[-1] == (
        "Settled: every program\n"
        "  When        Member                          Ended            Question\n"
        "  ──────────  ──────────────────────────────  ───────────────  "
        "─────────────\n"
        "  2026-11-12  core                            answered by you  "
        "Which branch?\n"
        "  2026-11-12  id-core (not in Context Forge)  dismissed        "
        "Which branch?\n"
    )
    narrowed = _text(_view(settled=settled), program="trading")
    assert "Settled: program trading" in narrowed.splitlines()
    assert CUT_QUESTION_NOTE not in narrowed


def test_a_cut_question_says_where_the_whole_one_is() -> None:
    text = _text(_view(settled=(_entry(question="q " * 150),)))

    row, note = text.splitlines()[-2:]
    assert row.endswith(ELLIPSIS)
    assert len(row) <= COLUMNS
    assert note == f"  {CUT_QUESTION_NOTE}"
    assert note.endswith(": amoeba list --all -j")


@pytest.mark.parametrize("settled", [None, ()], ids=["not-asked", "nothing"])
def test_nothing_settled_prints_no_section(
    settled: tuple[SettledEntry, ...] | None,
) -> None:
    assert "Settled" not in _text(_view(settled=settled))
