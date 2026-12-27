"""``amoeba view`` on a joined machine against the real two-machine hub (slice 380,
8.3): the printed link signs a browser in, the reads match the CLI's own."""

from __future__ import annotations

import http.client
import json
import re
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import pytest
from hub_fixture import FIRST, ClientHome, FixtureHub, two_machine_hub
from store.decision_support import CORE, LINT, seed_programs
from store.question_support import waiting_question

from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK, EXIT_REJECTED
from amoeba.cli.parser import build_parser
from amoeba.cli.view_command import run_view
from amoeba.client.trust import pinned_context
from amoeba.config.home import PINNED_CERT_FILE_NAME
from amoeba.hub.view_sign_in import cookie_name
from amoeba.store.models import Session
from amoeba.store.questions import insert_question
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.wire.fingerprint import fingerprint_pairs

LINK = re.compile(r"^open: +https://(\S+)/view/#code=(\S+)$", re.MULTILINE)
FINGERPRINT = re.compile(r"^certificate: +SHA-256 (\S+)$", re.MULTILINE)
GOOD_UNTIL = re.compile(r"^good until: +\d\d:\d\d, for one browser$", re.MULTILINE)
MACHINES = {"subject": "machines"}
SESSIONS = {"subject": "sessions"}
CORE_SESSION = "c" * 32
LINT_SESSION = "d" * 32


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[FixtureHub]:
    with two_machine_hub(tmp_path) as running:
        yield running


def _seed_sessions(store: Store) -> None:
    seed_programs(store)
    now = datetime.now(UTC)
    with store.write() as transaction:
        for session_id, member in ((CORE_SESSION, CORE), (LINT_SESSION, LINT)):
            upsert_session(
                transaction,
                Session(
                    session_id=session_id,
                    member_id=member,
                    client="claude-code",
                    directory=f"/work/{session_id}",
                    started_at=now,
                    heartbeat_at=now,
                    push_confirmed_at=now,
                    client_version="9.9.9",
                    door_version=7,
                ),
            )
        assert insert_question(transaction, waiting_question(member_id=CORE), now=now)


def _post(
    hub: FixtureHub, address: str, path: str, body: object, cookie: str | None
) -> tuple[int, dict[str, str], dict[str, Any]]:
    """What a page's script does: a ``POST`` with its own ``Origin`` and cookie."""
    context = pinned_context(hub.clients[FIRST].home / PINNED_CERT_FILE_NAME)
    host, port = address.rsplit(":", 1)
    connection = http.client.HTTPSConnection(
        host, int(port), context=context, timeout=10
    )
    headers = {"Origin": f"https://{address}"}
    if cookie is not None:
        headers["Cookie"] = f"{cookie_name(address, 'https')}={cookie}"
    try:
        connection.request("POST", path, json.dumps(body).encode(), headers)
        response = connection.getresponse()
        sent = {key.lower(): value for key, value in response.getheaders()}
        return response.status, sent, json.loads(response.read())
    finally:
        connection.close()


def _cli(client: ClientHome, *words: str) -> dict[str, Any]:
    """``amoeba <words> -j`` as the result document."""
    done = client.run(*words, "-j")
    assert done.code == EXIT_OK, done.err
    return cast("dict[str, Any]", done.json)


def _sign_in(hub: FixtureHub, printed: str) -> tuple[str, str]:
    """Sign in with the printed link's code; the address and the cookie's value."""
    link = LINK.search(printed)
    assert link is not None, printed
    address, code = link.groups()
    status, headers, _ = _post(hub, address, "/view/sign-in", {"code": code}, None)
    assert status == 200
    return address, headers["set-cookie"].split(";")[0].split("=", 1)[1]


def _read(
    hub: FixtureHub, address: str, cookie: str, document: object, name: str = "list"
) -> dict[str, Any]:
    status, _, reply = _post(
        hub, address, f"/view/call/{name}", {"document": document}, cookie
    )
    assert status == 200, reply
    return dict(reply["result"])


def test_the_printed_link_signs_in_and_the_page_reads_what_the_cli_reads(
    hub: FixtureHub,
) -> None:
    hub.stop()
    hub.seed(_seed_sessions)
    hub.restart()
    alpha = hub.clients[FIRST]

    done = alpha.run("view", "--no-open")

    assert done.code == EXIT_OK, done.err
    assert GOOD_UNTIL.search(done.out), done.out
    pinned = (alpha.home / PINNED_CERT_FILE_NAME).read_text()
    shown = FINGERPRINT.search(done.out)
    assert shown is not None and shown.group(1) == fingerprint_pairs(pinned)
    address, cookie = _sign_in(hub, done.out)

    cli_sessions = _cli(alpha, "list", "sessions")
    sessions = _read(hub, address, cookie, SESSIONS)
    assert sessions == cli_sessions
    assert {row["session_id"] for row in sessions["sessions"]} == {
        CORE_SESSION,
        LINT_SESSION,
    }

    cli_session = _cli(alpha, "session", CORE_SESSION)
    assert cli_session["outcome"] == "shown"
    asked = {"session": CORE_SESSION}
    assert _read(hub, address, cookie, asked, "session") == cli_session

    # Its machines hold their last call too, which the page's read does not move.
    cli_needs = _cli(alpha, "needs-you")
    assert [entry["kind"] for entry in cli_needs["entries"]] == ["question"]
    assert _read(hub, address, cookie, {}, "needs_you") == cli_needs

    # The waiting question is the one line.
    cli_activity = _cli(alpha, "activity")
    assert [line["kind"] for line in cli_activity["lines"]] == ["question"]
    assert _read(hub, address, cookie, {}, "activity") == cli_activity

    # The CLI's own call stamps alpha's last call, so it goes first: the page's read
    # writes nothing and shows that same stamp.
    cli = _cli(alpha, "list", "machines")
    machines = _read(hub, address, cookie, MACHINES)
    assert [row["calling"] for row in cli["machines"]].count(True) == 1
    assert not any(row["calling"] for row in machines["machines"])
    for row in cli["machines"]:
        row["calling"] = False
    assert machines == cli
    code = LINK.search(done.out)
    assert code is not None
    with closing(sqlite3.connect(hub.layout.store_path)) as raw:
        rows = str(raw.execute("SELECT * FROM view_sign_ins").fetchall())
        rows += str(raw.execute("SELECT * FROM view_codes").fetchall())
    assert code.group(2) not in rows and cookie not in rows


def test_a_used_link_cannot_sign_in_a_second_time(hub: FixtureHub) -> None:
    done = hub.clients[FIRST].run("view", "--no-open")
    address, _ = _sign_in(hub, done.out)
    link = LINK.search(done.out)
    assert link is not None
    status, _, reply = _post(
        hub, address, "/view/sign-in", {"code": link.group(2)}, None
    )
    assert status == 403
    assert reply["code"] == "sign_in_refused"


def test_port_exits_1_and_sign_out_all_ends_the_sign_in(hub: FixtureHub) -> None:
    alpha = hub.clients[FIRST]
    refused = alpha.run("view", "--port", "9000", "--no-open")
    assert refused.code == EXIT_REJECTED
    address, cookie = _sign_in(hub, alpha.run("view", "--no-open").out)

    ended = alpha.run("view", "--sign-out-all")

    assert ended.code == EXIT_OK, ended.err
    assert ended.out.strip() == "1"
    status, _, reply = _post(
        hub, address, "/view/call/list", {"document": MACHINES}, cookie
    )
    assert status == 401
    assert reply["code"] == "signed_out"


def test_the_browser_is_opened_with_the_link_unless_no_open(
    hub: FixtureHub, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[FIRST].home))
    opened: list[str] = []

    for words in (["view"], ["view", "--no-open"]):
        arguments = build_parser().parse_args(words)
        assert run_view(build_parser(), arguments, opened.append) == EXIT_OK

    printed = LINK.findall(capsys.readouterr().out)
    assert len(printed) == 2
    assert opened == [f"https://{printed[0][0]}/view/#code={printed[0][1]}"]


def test_a_hub_config_without_the_sign_in_key_is_exit_3_naming_it_and_no_link(
    hub: FixtureHub,
) -> None:
    config = hub.home / "config.yaml"
    kept = [
        line
        for line in config.read_text().splitlines()
        if not line.startswith("view_sign_in_hours")
    ]
    config.write_text("\n".join(kept) + "\n")

    done = hub.clients[FIRST].run("view", "--no-open")

    assert done.code == EXIT_ERROR
    assert "view_sign_in_hours" in done.err
    assert "#code=" not in done.out
