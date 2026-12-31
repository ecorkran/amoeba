"""`amoeba adopt` on a fixture laptop home and an in-process hub (slice 264, D8).

The hub is empty with ``alpha`` and ``beta`` invited; ``alpha`` is the laptop's machine,
the name given with ``--id``.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest
from laptop_home import LaptopHome, make_laptop_home
from store.case_support import case_row, insert_case_row
from store_open import open_local_store

from amoeba.cli.join_command import BACK_ON_OWN_STORE_LINE
from amoeba.cli.main import EXIT_OK, EXIT_REJECTED
from amoeba.client.client_file import load_client_file
from amoeba.hub.adoption import adoption_paths
from amoeba.store.adoption import RECORD_TABLES
from amoeba.store.case_values import CaseClosedReason, CaseState
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    hash_token,
    machine_for_token,
)
from amoeba.store.models import Session
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.session_reports import add_report
from amoeba.store.set_aside import closed_mark_address
from amoeba.store.view_sign_ins import (
    CodeFound,
    find_code,
    find_sign_in,
    insert_code,
    insert_sign_in,
)
from amoeba.store.vocabulary import Door, NoticeEvent, ReportSource, SessionState
from hub.adopt_support import (
    LAPTOP_MACHINE,
    adopt_json,
    hub_counts,
    run_cli,
)
from hub.call_support import BETA_TOKEN, NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import join_words

LAPTOP_TABLES = (
    "sessions",
    "session_reports",
    "machine_runs",
    "machine_rules",
    "call_results",
    "view_codes",
    "view_sign_ins",
)
MEMBERSHIP_ROWS = (
    "SELECT member_id, program_id, added_at FROM memberships "
    "ORDER BY member_id, program_id"
)


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LaptopHome:
    return make_laptop_home(tmp_path, monkeypatch)


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


def _laptop_told_a_session_of_two_cases(home: LaptopHome) -> None:
    """A case that aged and one answered from a terminal, and the notice of each."""
    with open_local_store(home.store_path) as store, store.write() as transaction:
        insert_case_row(transaction, case_row(CaseState.CLOSED))
        answered = case_row(
            CaseState.CLOSED,
            closed_reason=CaseClosedReason.ANSWERED.value,
            closed_words="Teal.",
            closed_via=Door.CLI.value,
        )
        insert_case_row(transaction, answered)
        rows = transaction.execute("SELECT case_id FROM cases ORDER BY case_id")
        numbers = [int(str(row[0])) for row in rows.fetchall()][-2:]
        for number, event in zip(numbers, NoticeEvent, strict=True):
            new = NewNotice(
                case_id=number,
                event=event,
                member_id="provider",
                session_id="1" * 32,
                machine=LOCAL_MACHINE_NAME,
                question="Teal or red?",
                words="Teal." if event is NoticeEvent.ANSWERED else "",
            )
            write_notice(transaction, new, NOW)


def _hub_rows(hub: InProcessHub, query: str) -> list[tuple[object, ...]]:
    return hub.rig.rows(query)


def _beta_reports_its_runs(hub: InProcessHub) -> None:
    """A `machine_runs` row of ``beta`` on the hub: its tick before the adoption."""
    with hub.rig.open_store() as store:
        with store.read() as transaction:
            beta = machine_for_token(transaction, hash_token(BETA_TOKEN))
        assert beta is not None
        store.act_as(beta)
        with store.write() as transaction:
            put_machine_runs(transaction, "{}", NOW)


# --- the adoption ---------------------------------------------------------------


def test_a_fixture_laptop_store_is_adopted(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    laptop = home.counts()
    with closing(sqlite3.connect(home.store_path)) as connection:
        memberships = connection.execute(MEMBERSHIP_ROWS).fetchall()

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert _hub_rows(hub, MEMBERSHIP_ROWS) == [tuple(row) for row in memberships]
    # One member is in two programs, and both rows arrive.
    assert len(memberships) > len({row[0] for row in memberships})
    assert document["outcome"] == "adopted"
    assert document["machine"] == LAPTOP_MACHINE
    assert document["counts"] == laptop
    assert hub_counts(hub) == laptop
    assert tuple(laptop) == RECORD_TABLES
    # The laptop's own sessions, reports and kept results describe its programs, not the
    # hub's: they are not carried.
    for table in LAPTOP_TABLES:
        assert _hub_rows(hub, f"SELECT COUNT(*) FROM {table}") == [(0,)]  # noqa: S608
    members = json.loads(run_cli(capsys, "list", "members", "-j")[1])
    assert {member["name"] for member in members["members"]} >= {"provider"}
    assert "consumer-named" in {member["name"] for member in members["members"]}
    standing = json.loads(run_cli(capsys, "list", "standing", "-j")[1])
    assert len(standing["standing"]) == 2


def test_a_laptops_view_sign_in_is_not_carried_to_the_hub(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    cookie_hash = hash_token("a-cookie-on-the-laptops-loopback-page")
    with open_local_store(home.store_path) as laptop, laptop.write() as transaction:
        insert_code(transaction, hash_token("a-waiting-code"), NOW)
        found = find_code(transaction, hash_token("a-waiting-code"), NOW)
        assert isinstance(found, CodeFound)
        insert_sign_in(transaction, cookie_hash, found.owner_id, NOW, 72)

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert _hub_rows(hub, "SELECT COUNT(*) FROM view_codes") == [(0,)]
    assert _hub_rows(hub, "SELECT COUNT(*) FROM view_sign_ins") == [(0,)]
    with hub.rig.open_store() as store, store.read() as transaction:
        assert find_sign_in(transaction, cookie_hash, NOW) is None


def test_the_laptops_machine_on_the_hub_has_the_name_it_was_invited_by(
    home: LaptopHome,
    hub: InProcessHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    # beta had reported its runs before: that does not make the hub non-empty.
    _beta_reports_its_runs(hub)
    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    for table in ("checkouts", "questions", "wakes"):
        names = _hub_rows(
            hub,
            f"SELECT DISTINCT machines.name FROM {table} "  # noqa: S608
            "JOIN machines USING (machine_id)",
        )
        assert names == [(LAPTOP_MACHINE,)], table
    client = load_client_file(home.layout.client_file, home.layout.pinned_cert)
    assert client.machine == LAPTOP_MACHINE
    # beta, invited before the adoption, joins with its own code afterwards.
    monkeypatch.setenv("AMOEBA_HOME", str(tmp_path / "beta-home"))
    joined, out, _err = run_cli(capsys, "join", *join_words(hub, "beta"), "-j")
    assert joined == EXIT_OK, out
    assert json.loads(out)["machine"] == "beta"


def test_a_hub_with_reports_and_no_records_takes_an_adoption(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    """Reports describe programs that ran, as sessions do (381 D9): they do not make
    the hub non-empty, and the laptop's own are not carried over. The session itself is
    not there: its row needs a member, which is a record."""
    with hub.rig.open_store() as store:
        with store.read() as transaction:
            beta = machine_for_token(transaction, hash_token(BETA_TOKEN))
        assert beta is not None
        store.act_as(beta)
        with store.write() as transaction:
            add_report(
                transaction,
                Session(
                    "beta-session", "m", "claude-code", "/c", NOW, NOW, None, "9.9.9", 8
                ),
                state=SessionState.WORKING,
                line="on the hub before the adoption",
                source=ReportSource.AGENT,
                hook_order=None,
                conversation_id=None,
                now=NOW,
            )

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    lines = _hub_rows(hub, "SELECT line FROM session_reports")
    assert ("Reading the plan",) not in lines


# --- the config -----------------------------------------------------------------


def test_the_hubs_config_is_written_and_the_laptops_is_unchanged(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    laptop_config = home.config.read_bytes()
    hub_config = adoption_paths(hub.rig.layout).config_path
    assert not hub_config.exists()

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert document["config"] == "written"
    assert hub_config.read_bytes() == laptop_config
    assert home.config.read_bytes() == laptop_config


def test_a_hub_with_a_different_config_reports_replaced(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    laptop_config = home.config.read_bytes()
    hub_config = adoption_paths(hub.rig.layout).config_path
    hub_config.parent.mkdir(parents=True, exist_ok=True)
    hub_config.write_bytes(laptop_config + b"\n# another file\n")

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert document["config"] == "replaced"
    assert hub_config.read_bytes() == laptop_config
    assert home.config.read_bytes() == laptop_config


# --- leave undoes an adoption ---------------------------------------------------


def test_leave_after_an_adoption_puts_the_machine_back_on_its_own_store(
    home: LaptopHome,
    hub: InProcessHub,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    laptop = home.counts()
    code, document, _err = adopt_json(capsys, hub)
    assert code == EXIT_OK, document
    home.layout.adoption_copy.write_bytes(b"a copy a killed adoption left")
    assert home.layout.client_file.exists()
    assert home.layout.pinned_cert.exists()

    code, out, _err = run_cli(capsys, "leave")

    assert code == EXIT_OK, out
    assert BACK_ON_OWN_STORE_LINE in out
    assert f"removed {home.layout.adoption_copy}" in out
    for gone in (
        home.layout.client_file,
        home.layout.pinned_cert,
        home.layout.adoption_copy,
    ):
        assert not gone.exists(), gone
    assert closed_mark_address(home.store_path) is None
    # `list` reads the store as it was handed over.
    assert home.counts() == laptop
    standing = json.loads(run_cli(capsys, "list", "standing", "-j")[1])
    assert len(standing["standing"]) == 2

    # The same hub now holds the records, so it is not empty for a new line.
    code, document, _err = adopt_json(capsys, hub)
    assert (code, document["code"]) == (EXIT_REJECTED, "hub_not_empty"), document
    # A second, empty hub takes them.
    with InProcessHub(tmp_path / "second-hub", seeded=False) as second:
        code, document, _err = adopt_json(capsys, second)
        assert code == EXIT_OK, document
        assert hub_counts(second) == laptop


def test_the_laptops_record_of_the_users_words_arrives_under_the_hubs_name(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    columns = (
        "SELECT id, session_id, entry_uuid, text, question, expires_at, machine "
        "FROM said_records"
    )
    # The seeded laptop holds one record.
    with closing(sqlite3.connect(home.store_path)) as connection:
        [held] = connection.execute(columns).fetchall()
    assert held[-1] == LOCAL_MACHINE_NAME

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert _hub_rows(hub, columns) == [(*held[:-1], LAPTOP_MACHINE)]


def test_the_laptops_notices_and_answered_cases_keep_their_numbers(
    home: LaptopHome, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    notices = (
        "SELECT message_id, case_id, notice_event, to_session, question, body, "
        "to_machine FROM messages WHERE kind = 'notice' ORDER BY case_id"
    )
    cases = (
        "SELECT case_id, state, closed_reason, closed_words, closed_via, machine "
        "FROM cases ORDER BY case_id"
    )
    _laptop_told_a_session_of_two_cases(home)
    with closing(sqlite3.connect(home.store_path)) as connection:
        held = [connection.execute(query).fetchall() for query in (notices, cases)]

    code, document, _err = adopt_json(capsys, hub)

    assert code == EXIT_OK, document
    assert [row[2] for row in held[0]] == ["aged", "answered"]
    for query, rows in zip((notices, cases), held, strict=True):
        assert _hub_rows(hub, query) == [(*row[:-1], LAPTOP_MACHINE) for row in rows]
