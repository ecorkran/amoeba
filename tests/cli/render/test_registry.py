"""The text of the registered views, exact (slice 229, D3; slice 269, D2, D3)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from amoeba.cli.render.registry import (
    DEFAULT_RULES_NOTE,
    MEMBERS_IN_JSON_NOTE,
    NO_DEPENDENCIES,
    NO_MEMBERS,
    NO_PROGRAMS,
    NO_STANDING,
    WITHDRAW_REASONS_NOTE,
    render_dependencies,
    render_members,
    render_programs,
    render_standing_view,
)
from amoeba.cli.render.text import COLUMNS, ELLIPSIS
from amoeba.operations.list_registry import (
    CheckoutRow,
    ConceptRow,
    DependenciesView,
    DependencyRef,
    DependencyRow,
    MemberRow,
    MembersView,
    ProgramRow,
    ProgramsView,
    StandingRow,
    StandingView,
)
from amoeba.operations.names import OperationName
from amoeba.operations.served import result_document, result_from_document
from amoeba.store.vocabulary import ConsumedMode, RulesFrom, StandingReach

HOME = Path("/Users/someone")
LONG_PATH = f"{HOME}/" + "deeply/nested/" * 12 + "repo"
GIVEN = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
WITHDRAWN = datetime(2026, 11, 20, 13, 0, tzinfo=UTC)


def _checkout(machine: str, path: str, wake_command: str | None = None) -> CheckoutRow:
    return CheckoutRow(
        machine=machine,
        path=path,
        cf_project_id=f"cf-{machine}",
        wake_command=wake_command,
    )


def _member(project_id: str, **fields: object) -> MemberRow:
    name = project_id.removeprefix("id-")
    values: dict[str, object] = {
        "project_id": project_id,
        "name": name,
        "path": f"/work/{name}",
        "in_context_forge": True,
        "origin": None,
        "checkouts": (_checkout("local", f"/work/{name}"),),
        "programs": ("trading",),
        "rules_from": RulesFrom.CONFIG_DEFAULT,
        "rules_paths": ("CLAUDE.md", "AGENTS.md"),
        "authorize_allow": (),
        "authorize_deny": (),
        "wake_command": None,
        "depends_on": (),
    }
    return MemberRow.model_validate({**values, **fields})


def _members_text(*rows: MemberRow, program: str | None = None) -> str:
    return render_members(MembersView(members=rows), program=program, home=HOME)


def _programs(program: str | None = None) -> str:
    view = ProgramsView(
        programs=(
            ProgramRow(
                program="trading",
                concept=ConceptRow(member="id-core", path="docs/concept.md"),
                members=("id-core", "id-lint", "id-gone"),
                names={"id-core": "core", "id-lint": "lint", "id-gone": "gone"},
            ),
            ProgramRow(program="hollow", concept=None, members=(), names={}),
        )
    )
    return render_programs(view, program=program)


def _dependencies(program: str | None = None) -> str:
    view = DependenciesView(
        dependencies=(
            DependencyRow(
                provider_id="id-core",
                provider_name="core",
                consumer_id="id-lint",
                consumer_name="lint",
                consumed=ConsumedMode.FROM_SOURCE,
                program="trading",
            ),
            DependencyRow(
                provider_id="id-gone",
                provider_name="gone",
                consumer_id="id-lint",
                consumer_name="lint",
                consumed=ConsumedMode.FROM_RELEASE,
                program="trading",
            ),
        )
    )
    return render_dependencies(view, program=program)


def test_programs_with_a_concept_and_without_members() -> None:
    assert _programs() == (
        "Programs: every program\n"
        "  Program  Members           Concept\n"
        "  ───────  ────────────────  ──────────────────────\n"
        "  trading  core, lint, gone  core (docs/concept.md)\n"
        "  hollow   —                 —\n"
    )


def test_a_default_member_and_a_named_member() -> None:
    lint = _member(
        "id-lint",
        rules_from=RulesFrom.NAMED,
        rules_paths=("CLAUDE.md", "docs/*.md"),
        authorize_allow=("push",),
        authorize_deny=("deploy", "release"),
        depends_on=(
            DependencyRef(
                provider="id-core",
                consumed=ConsumedMode.FROM_RELEASE,
                program="trading",
            ),
        ),
    )

    assert _members_text(_member("id-core"), lint) == (
        "Members: every program\n"
        "  Member  Programs  Rules                 Machines  Path\n"
        "  ──────  ────────  ────────────────────  ────────  ──────────\n"
        "  core    trading   default               local     /work/core\n"
        "  lint    trading   CLAUDE.md, docs/*.md  local     /work/lint\n"
        "  Default rules: CLAUDE.md, AGENTS.md\n"
        f"  {MEMBERS_IN_JSON_NOTE}\n"
    )


def test_the_members_note_names_the_json_command() -> None:
    assert MEMBERS_IN_JSON_NOTE.endswith(": amoeba list members -j")


def test_every_member_on_named_rules_has_no_default_rules_line() -> None:
    row = _member("id-core", rules_from=RulesFrom.NAMED, rules_paths=())

    text = _members_text(row)

    assert text.splitlines()[3].split() == [
        "core",
        "trading",
        "none",
        "local",
        "/work/core",
    ]
    assert DEFAULT_RULES_NOTE not in text


def test_every_machine_is_named_and_the_other_fields_are_left_to_json() -> None:
    row = _member(
        "id-core",
        origin="github.com/org/core",
        wake_command="wake-agent --max-seconds 60",
        checkouts=(
            _checkout("alpha", "/a/core", "wake-it"),
            _checkout("beta", "/b/core"),
        ),
    )

    text = _members_text(row)

    assert " alpha, beta " in text
    for left_out in ("id-core", "github.com", "wake-", "/a/core", "/b/core"):
        assert left_out not in text


def test_a_member_with_no_checkout_here_has_a_dash_for_its_path() -> None:
    bare = _member("id-core", path=None, in_context_forge=False, checkouts=())

    row = _members_text(bare).splitlines()[3]

    assert row.split() == ["core", "trading", "default", "—", "—"]


def test_a_member_named_by_its_id_has_the_rename_command_under_the_table() -> None:
    text = _members_text(_member("5f0c1e", name="5f0c1e"), _member("id-lint"))

    renames = [line for line in text.splitlines() if "--name NAME" in line]
    assert len(renames) == 1
    assert renames[0].endswith(": amoeba add --project 5f0c1e --name NAME")


def test_a_long_path_under_home_is_shortened_and_never_cut() -> None:
    text = _members_text(_member("id-core", path=LONG_PATH))

    shortened = "~" + LONG_PATH.removeprefix(str(HOME))
    assert text.splitlines()[3].endswith(f"  {shortened}")
    assert len(shortened) > COLUMNS
    assert ELLIPSIS not in text


def test_no_programs_no_members_no_dependencies_no_standing_print_one_line() -> None:
    assert render_programs(ProgramsView(programs=()), program="x") == (
        NO_PROGRAMS + "\n"
    )
    assert _members_text(program="x") == NO_MEMBERS + "\n"
    assert render_dependencies(DependenciesView(dependencies=()), program="x") == (
        NO_DEPENDENCIES + "\n"
    )
    assert render_standing_view(StandingView(standing=()), show_all=True) == (
        NO_STANDING + "\n"
    )


@pytest.mark.parametrize(
    ("program", "scope"), [(None, "every program"), ("trading", "program trading")]
)
def test_each_title_names_what_program_asked_for(
    program: str | None, scope: str
) -> None:
    members = _members_text(_member("id-core"), program=program)

    assert _programs(program).splitlines()[0] == f"Programs: {scope}"
    assert members.splitlines()[0] == f"Members: {scope}"
    assert _dependencies(program).splitlines()[0] == f"Dependencies: {scope}"


def test_dependencies_use_names() -> None:
    assert _dependencies() == (
        "Dependencies: every program\n"
        "  Provider  Consumer  Consumed\n"
        "  ────────  ────────  ────────────\n"
        "  core      lint      from_source\n"
        "  gone      lint      from_release\n"
    )


def test_a_joined_client_prints_the_default_rules_of_the_reply() -> None:
    row = _member("id-core", rules_paths=("HUB.md",))
    reply = result_document(MembersView(members=(row,)))

    view = result_from_document(OperationName.LIST, reply, {"subject": "members"})

    assert isinstance(view, MembersView)
    text = render_members(view, program=None, home=HOME)
    assert f"  {DEFAULT_RULES_NOTE}: HUB.md\n" in text


def _standing_row(standing_id: int, text: str, **fields: object) -> StandingRow:
    values: dict[str, object] = {
        "standing_id": standing_id,
        "reach": StandingReach.ALL,
        "program": None,
        "member": None,
        "member_name": None,
        "given_at": GIVEN,
        "text": text,
        "withdrawn_at": None,
        "withdraw_reason": None,
    }
    return StandingRow.model_validate({**values, **fields})


def test_a_long_ruling_is_wrapped_under_its_column_and_never_cut() -> None:
    ruling = " ".join(["word"] * 60) + "\n\nSecond paragraph."
    view = StandingView(standing=(_standing_row(1, ruling),))

    text = render_standing_view(view, show_all=False)

    lines = text.splitlines()
    assert lines[0] == "Standing answers: every program"
    column = lines[1].index("Text")
    body = [line[column:] for line in lines[3:]]
    assert all(len(line) <= COLUMNS for line in lines)
    assert all(not line[:column].strip() for line in lines[4:])
    assert " ".join(" ".join(body).split()) == " ".join(ruling.split())
    assert "" in body
    assert ELLIPSIS not in text


def test_all_adds_the_withdrawn_column_and_says_where_the_reasons_are() -> None:
    view = StandingView(
        standing=(
            _standing_row(2, "keep"),
            _standing_row(1, "drop", withdrawn_at=WITHDRAWN, withdraw_reason="broad"),
        )
    )

    assert render_standing_view(view, show_all=True) == (
        "Standing answers: every program\n"
        "  #  Reach       Given             Withdrawn         Text\n"
        "  ─  ──────────  ────────────────  ────────────────  ────\n"
        "  2  everything  2026-11-20 12:00  —                 keep\n"
        "  1  everything  2026-11-20 12:00  2026-11-20 13:00  drop\n"
        f"  {WITHDRAW_REASONS_NOTE}\n"
    )


def test_without_all_there_is_no_withdrawn_column_or_reasons_line() -> None:
    view = StandingView(standing=(_standing_row(2, "keep"),))

    text = render_standing_view(view, show_all=False)

    assert "Withdrawn" not in text
    assert WITHDRAW_REASONS_NOTE not in text
