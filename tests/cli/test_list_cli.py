"""``amoeba list``: text and ``-j``, every subject, the exit codes (slice 229, D3)."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT
from fake_sq import FakeListing, recorded_listing, recorded_warning
from store_open import open_local_store
from user_configs import example_config_text

from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK, EXIT_USAGE
from amoeba.cli.main import main
from amoeba.cli.render.registry import NO_PROGRAMS
from amoeba.cli.render.sessions import NO_LIVE_SESSIONS, NO_REPORT
from amoeba.config.home import store_path
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.session_models import SHORT_SESSION_ID_CHARS
from amoeba.store.models import Session
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import upsert_session
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.times import DOOR_VERSION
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


def test_list_json_is_the_members_document(tmp_path: Path) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list", as_json=True)
    members = result_of(run_amoeba(tmp_path, "list", "members", as_json=True))

    assert listed.returncode == EXIT_OK, listed.stderr
    document = result_of(listed)
    assert set(document) == {"outcome", "here", "programs", "members"}
    assert document["programs"] == [PROJECT_NAME]
    assert document["members"] == members["members"]


def test_list_all_json_adds_only_settled(tmp_path: Path) -> None:
    _registered(tmp_path)

    plain = result_of(run_amoeba(tmp_path, "list", as_json=True))
    everything = result_of(run_amoeba(tmp_path, "list", "--all", as_json=True))

    assert everything.pop("settled") == []
    assert everything == plain


def test_status_prints_the_requests_and_the_notice(tmp_path: Path) -> None:
    _registered(tmp_path)
    assert send_request(tmp_path, "ask-1").returncode == EXIT_OK

    status = run_amoeba(tmp_path, "status", listing=LISTING, as_json=True)

    assert status.returncode == EXIT_OK
    document = result_of(status)
    assert document["notice"] == QUOTED_DATA_NOTICE
    (member,) = document["programs"][0]["members"]
    assert [request["id"] for request in member["requests"]] == ["ask-1"]
    assert member["rejected_calls"] == []


def test_list_text_in_a_member_checkout_names_it_and_its_program(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list")

    assert listed.returncode == EXIT_OK, listed.stderr
    lines = listed.stdout.splitlines()
    assert lines[:3] == [
        f"Here: {PROJECT_NAME}, a member of program {PROJECT_NAME}",
        "",
        f"Members: program {PROJECT_NAME}",
    ]
    assert lines[5].split()[:2] == [PROJECT_NAME, PROJECT_NAME]
    assert "Settled" not in listed.stdout


def test_list_outside_any_project_names_the_one_program_there_is(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)

    listed = run_amoeba(tmp_path, "list", cf_fixture=OUTSIDE_ANY_PROJECT)

    assert listed.returncode == EXIT_OK, listed.stderr
    lines = listed.stdout.splitlines()
    assert lines[0] == "Here: not a Context Forge project"
    assert lines[2] == f"Members: program {PROJECT_NAME}"


def test_list_with_no_programs_says_there_are_no_members(tmp_path: Path) -> None:
    write_config()

    listed = run_amoeba(tmp_path, "list", cf_fixture=OUTSIDE_ANY_PROJECT)

    assert listed.returncode == EXIT_OK, listed.stderr
    assert listed.stdout == "Here: not a Context Forge project\n\nNo members.\n"


def _in_this_checkout(tmp_path: Path) -> FakeListing:
    """The recording's runs name the recording machine's checkout; a run whose
    directory is missing is never placed, so point them at one that exists here."""
    stdout = LISTING.stdout.replace(RECORDED_CHECKOUT, str(tmp_path))
    return replace(LISTING, stdout=stdout)


def test_status_all_json_is_the_status_json(tmp_path: Path) -> None:
    _registered(tmp_path)

    plain = run_amoeba(tmp_path, "status", listing=LISTING, as_json=True)
    everything = run_amoeba(tmp_path, "status", "--all", listing=LISTING, as_json=True)

    assert everything.returncode == plain.returncode == EXIT_OK
    assert result_of(everything) == result_of(plain)


def test_status_all_text_adds_the_other_runs_and_each_unplaced_run(
    tmp_path: Path,
) -> None:
    _registered(tmp_path)
    listing = _in_this_checkout(tmp_path)

    plain = run_amoeba(tmp_path, "status", listing=listing).stdout
    everything = run_amoeba(tmp_path, "status", "--all", listing=listing).stdout

    assert "Other runs" not in plain
    assert "amoeba status --all\n" in plain
    assert "amoeba status --all\n" not in everything
    extra = everything.split("\n\nOther runs", 1)[1]
    # Paused runs come first in the runs document (261 D11), then the other runs.
    rows = [line.split() for line in extra.splitlines()[3:]]
    assert [row[0] for row in rows] == [PROJECT_NAME] * len(rows)
    assert rows[0][1].startswith("demo-")
    assert any(row[1].startswith("run-") for row in rows)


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
    assert lines[1].split() == ["Member", "Programs", "Rules", "Machines", "Path"]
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
        "programs",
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
    for subject in ("members", "dependencies", "member", "dependency", "sessions"):
        with pytest.raises(SystemExit) as raised:
            main(["list", subject, "--all"])
        assert raised.value.code == EXIT_USAGE


def test_an_unknown_subject_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as raised:
        main(["list", "everything"])

    assert raised.value.code == EXIT_USAGE


def test_list_help_says_the_default_view_is_the_members_in_scope(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """269 D5: bare ``list`` no longer shows what needs you."""
    with pytest.raises(SystemExit) as exited:
        main(["list", "--help"])
    shown = " ".join(capsys.readouterr().out.split())

    assert exited.value.code == EXIT_OK
    assert "(default: the members in scope)" in shown
    assert "settled questions, programs with no members and withdrawn" in shown
    assert "what needs you" not in shown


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


def test_list_sessions_with_none_says_so_and_json_is_the_view(tmp_path: Path) -> None:
    _registered(tmp_path)

    text = run_amoeba(tmp_path, "list", "sessions")
    json_view = run_amoeba(tmp_path, "list", "session", as_json=True)

    assert (text.returncode, text.stdout) == (EXIT_OK, NO_LIVE_SESSIONS + "\n")
    assert result_of(json_view) == {
        "hub_door_version": DOOR_VERSION,
        "sessions": [],
    }


def _seed_two_sessions() -> None:
    """Two live sessions of the one member; only the older one has reported."""
    now = datetime.now(UTC)
    member = registered_member_id()
    with open_local_store(store_path()) as store, store.write() as transaction:
        for number, name in enumerate(("reported", "quiet")):
            session = Session(
                session_id=name,
                member_id=member,
                client="claude-code",
                directory=f"/work/{name}",
                started_at=now + timedelta(milliseconds=number),
                heartbeat_at=now,
                push_confirmed_at=None,
                client_version="9.9.9",
                door_version=DOOR_VERSION,
            )
            upsert_session(transaction, session)
            if name == "reported":
                add_report(
                    transaction,
                    session,
                    state=SessionState.WAITING,
                    line="Merge now, or hold it?",
                    source=ReportSource.HOOK,
                    hook_order=1,
                    conversation_id=None,
                    now=now,
                )


def test_list_sessions_and_status_show_the_same_report(tmp_path: Path) -> None:
    _registered(tmp_path)
    _seed_two_sessions()

    text = run_amoeba(tmp_path, "list", "sessions").stdout
    rows = result_of(run_amoeba(tmp_path, "list", "sessions", as_json=True))["sessions"]
    status = result_of(run_amoeba(tmp_path, "status", as_json=True))

    (member,) = status["programs"][0]["members"]
    reports = [row["report"] for row in rows]
    assert reports == [session["report"] for session in member["sessions"]]
    assert reports[0]["state"] == "waiting"
    assert reports[0]["line"] == "Merge now, or hold it?"
    assert reports[0]["silent"] is False
    assert reports[1] is None
    _title, header, _rule, reported, quiet, *_ = text.splitlines()
    assert "State" in header and "Doing" in header
    assert header.split()[0] == "Session"
    assert reported.split()[0] == "reported"[:SHORT_SESSION_ID_CHARS]
    assert "waiting on you <1m" in reported and "Merge now, or hold it?" in reported
    assert NO_REPORT in quiet


def test_status_without_the_silent_limit_names_the_key(
    capsys: pytest.CaptureFixture[str],
) -> None:
    kept = [
        line
        for line in example_config_text().splitlines()
        if not line.startswith("session_silent_seconds")
    ]
    write_config("\n".join(kept) + "\n")

    code = main(["status"])

    assert code == EXIT_ERROR
    assert "session_silent_seconds" in capsys.readouterr().err


def test_list_sessions_takes_no_program(tmp_path: Path) -> None:
    _registered(tmp_path)

    refused = run_amoeba(tmp_path, "list", "sessions", "--program", PROJECT_NAME)

    assert "rejected: malformed" in refused.stdout + refused.stderr
