"""``amoeba list``: text and ``-j``, every subject, the exit codes (slice 229, D3)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from fake_sq import recorded_listing, recorded_warning

from amoeba.cli.exit_codes import EXIT_OK, EXIT_USAGE
from amoeba.cli.main import main
from amoeba.cli.render.registry import NO_PROGRAMS
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from cli.cli_support import (
    PROJECT_ID,
    PROJECT_NAME,
    registered_member_id,
    result_of,
    run_amoeba,
    write_config,
)
from cli.message_cli_support import send_request

LISTING = recorded_listing(stderr=recorded_warning())
RECORDED_CHECKOUT = "/Users/manta/source/repos/manta/amoeba"


def _registered(tmp_path: Path) -> None:
    write_config()
    assert run_amoeba(tmp_path, "add").returncode == EXIT_OK


def test_list_json_is_the_status_document(tmp_path: Path) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list", listing=LISTING, as_json=True)
    status = run_amoeba(tmp_path, "status", listing=LISTING, as_json=True)

    assert listed.returncode == status.returncode == EXIT_OK
    assert result_of(listed) == result_of(status)
    assert "settled" not in result_of(listed)


def test_list_all_json_adds_only_settled(tmp_path: Path) -> None:
    _registered(tmp_path)

    plain = result_of(run_amoeba(tmp_path, "list", listing=LISTING, as_json=True))
    everything = result_of(
        run_amoeba(tmp_path, "list", "--all", listing=LISTING, as_json=True)
    )

    assert everything.pop("settled") == []
    assert everything == plain


def test_list_and_status_print_the_same_document_with_requests_and_the_notice(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)
    assert send_request(tmp_path, "ask-1").returncode == EXIT_OK

    listed = run_amoeba(tmp_path, "list", listing=LISTING, as_json=True)
    status = run_amoeba(tmp_path, "status", listing=LISTING, as_json=True)

    assert listed.returncode == status.returncode == EXIT_OK
    document = result_of(listed)
    assert document == result_of(status)
    assert document["notice"] == QUOTED_DATA_NOTICE
    (member,) = document["programs"][0]["members"]
    assert [request["id"] for request in member["requests"]] == ["ask-1"]
    assert member["rejected_calls"] == []


def test_list_text_is_the_status_text(tmp_path: Path) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list", listing=LISTING)
    status = run_amoeba(tmp_path, "status", listing=LISTING)

    assert listed.returncode == EXIT_OK, listed.stderr
    assert listed.stdout == status.stdout
    assert not listed.stdout.lstrip().startswith("{")


def _without_unplaced(text: str) -> str:
    """``text`` minus its **Unplaced runs** section (blocks split by a blank line)."""
    blocks = text.split("\n\n")
    return "\n\n".join(b for b in blocks if not b.startswith("Unplaced runs\n"))


def test_list_all_text_adds_the_other_runs_after_the_sections_of_plain_list(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)
    # The recording's runs name the recording machine's checkout; a run whose
    # directory is missing is never placed, so point them at one that exists here.
    listing = replace(
        LISTING, stdout=LISTING.stdout.replace(RECORDED_CHECKOUT, str(tmp_path))
    )

    plain = run_amoeba(tmp_path, "list", listing=listing).stdout
    everything = run_amoeba(tmp_path, "list", "--all", listing=listing).stdout

    # --all lists each unplaced run that plain list counts, so compare without them.
    plain = _without_unplaced(plain)
    everything = _without_unplaced(everything)
    assert everything.startswith(plain)
    extra = everything.removeprefix(plain)
    assert extra.lstrip("\n").startswith("Other runs\n")
    # Paused runs come first in the runs document (261 D11), then the other runs.
    assert f"  {PROJECT_NAME}\n    demo-" in extra
    assert "\n    run-" in extra
    assert "Settled" not in extra  # nothing settled yet


def test_list_programs_text_and_json(tmp_path: Path) -> None:
    _registered(tmp_path)

    text = run_amoeba(tmp_path, "list", "programs").stdout
    document = result_of(run_amoeba(tmp_path, "list", "programs", as_json=True))

    lines = text.splitlines()
    assert lines[0] == "Programs: every program"
    assert lines[1].split() == ["Program", "Members", "Concept"]
    assert lines[3].split() == [PROJECT_NAME, PROJECT_NAME, "—"]
    assert len(lines) == 4
    assert document == {
        "programs": [
            {
                "program": PROJECT_NAME,
                "concept": None,
                "members": [registered_member_id()],
                "names": {registered_member_id(): PROJECT_NAME},
            }
        ]
    }


def test_the_singular_subject_is_the_same_view(tmp_path: Path) -> None:
    _registered(tmp_path)

    assert (
        run_amoeba(tmp_path, "list", "program").stdout
        == run_amoeba(tmp_path, "list", "programs").stdout
    )


def test_list_members_text_and_json(tmp_path: Path) -> None:
    _registered(tmp_path)

    text = run_amoeba(tmp_path, "list", "members").stdout
    document = result_of(run_amoeba(tmp_path, "list", "members", as_json=True))

    lines = text.splitlines()
    assert lines[0] == "Members: every program"
    assert lines[1].split() == ["Member", "Program", "Rules", "Machines", "Path"]
    row = lines[3].split()
    assert row[:4] == [PROJECT_NAME, PROJECT_NAME, "default", "local"]
    assert "  Default rules: CLAUDE.md, AGENTS.md\n" in text
    assert lines[-1].endswith(": amoeba list members -j")
    assert PROJECT_ID not in text
    (member,) = document["members"]
    assert set(member) == {
        "project_id",
        "name",
        "path",
        "in_context_forge",
        "program",
        "rules_from",
        "rules_paths",
        "authorize_allow",
        "authorize_deny",
        "wake_command",
        "depends_on",
        "origin",
        "checkouts",
    }
    assert member["rules_from"] == "config_default"
    assert member["rules_paths"] == ["CLAUDE.md", "AGENTS.md"]
    assert member["name"] == PROJECT_NAME


@pytest.mark.parametrize(
    ("subject", "title"),
    [("programs", "Programs"), ("members", "Members")],
)
def test_a_view_asked_for_one_program_is_titled_with_it(
    tmp_path: Path, subject: str, title: str
) -> None:
    _registered(tmp_path)

    text = run_amoeba(tmp_path, "list", subject, "--program", PROJECT_NAME).stdout

    assert text.splitlines()[0] == f"{title}: program {PROJECT_NAME}"


def test_list_dependencies_text_and_json(tmp_path: Path) -> None:
    _registered(tmp_path)

    text = run_amoeba(tmp_path, "list", "dependencies").stdout
    document = result_of(run_amoeba(tmp_path, "list", "dependencies", as_json=True))

    assert text == "No dependencies.\n"
    assert document == {"dependencies": []}


def test_all_with_programs_is_accepted_and_with_members_is_a_usage_error(
    tmp_path: Path,
) -> None:
    write_config()
    accepted = run_amoeba(tmp_path, "list", "programs", "--all")

    assert accepted.returncode == EXIT_OK, accepted.stderr
    assert accepted.stdout == NO_PROGRAMS + "\n"
    for subject in ("members", "dependencies", "member", "dependency"):
        with pytest.raises(SystemExit) as raised:
            main(["list", subject, "--all"])
        assert raised.value.code == EXIT_USAGE


def test_an_unknown_subject_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as raised:
        main(["list", "everything"])

    assert raised.value.code == EXIT_USAGE


@pytest.mark.parametrize("subject", ["programs", "members", "dependencies", "standing"])
def test_the_registered_views_make_no_cf_call(tmp_path: Path, subject: str) -> None:
    _registered(tmp_path)

    completed = run_amoeba(tmp_path, "list", subject, cf_fixture=None)

    assert completed.returncode == EXIT_OK, completed.stderr
    assert completed.stderr == ""


def test_an_unknown_program_is_rejected_with_exit_one_and_the_known_ones_listed(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)

    completed = run_amoeba(tmp_path, "list", "members", "--program", "typo")

    assert completed.returncode == 1
    assert completed.stdout.startswith("rejected: unknown_program: ")
    assert PROJECT_NAME in completed.stdout
    assert (
        json.loads(
            run_amoeba(
                tmp_path, "list", "members", "--program", "typo", as_json=True
            ).stdout
        )["rejection"]
        == "unknown_program"
    )


def test_list_standing_shows_active_rows_and_all_adds_withdrawn(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)
    first = run_amoeba(tmp_path, "standing", "--text", "Never bump fixtures.")
    second = run_amoeba(tmp_path, "standing", "--text", "Merge on CONCERNS.")
    assert first.returncode == second.returncode == EXIT_OK
    run_amoeba(tmp_path, "withdraw", "1", "--reason", "too broad")

    active = run_amoeba(tmp_path, "list", "standing")
    every = run_amoeba(tmp_path, "list", "standing", "--all", as_json=True)

    assert active.returncode == EXIT_OK
    lines = active.stdout.splitlines()
    assert lines[0] == "Standing answers: every program"
    assert lines[3].split()[:2] == ["2", "everything"]
    assert "Merge on CONCERNS." in active.stdout
    assert "Never bump fixtures." not in active.stdout
    assert "Withdrawn" not in active.stdout
    shown = run_amoeba(tmp_path, "list", "standing", "--all").stdout
    assert shown.splitlines()[1].split() == [
        "#",
        "Reach",
        "Given",
        "Withdrawn",
        "Text",
    ]
    assert shown.endswith("Withdraw reasons: amoeba list standing --all -j\n")
    rows = result_of(every)["standing"]
    assert [row["standing_id"] for row in rows] == [2, 1]
    assert (rows[1]["withdraw_reason"], rows[1]["reach"]) == ("too broad", "all")


def test_list_standing_with_none_says_so(tmp_path: Path) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list", "standing")

    assert (listed.returncode, listed.stdout) == (EXIT_OK, "No standing answers.\n")
