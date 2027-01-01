"""The browser door's routes on the in-process hub (slice 380, 7.9)."""

from __future__ import annotations

import logging
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from typing import Any, cast

import pytest
from operations.session_page_rig import ONE, report, say, tick
from store.seed_all import seed_every_table
from store_open import open_local_store

from amoeba.hub.view_page import (
    CONTENT_SECURITY_POLICY,
    INDEX_NAME,
    NOT_BUILT_MESSAGE,
)
from amoeba.operations.list_view import ListSubject
from amoeba.operations.names import OperationName
from amoeba.operations.page_calls import (
    CANCEL_MESSAGE,
    GIVE_MANDATE,
    PAGE_CALLS,
    WRITE_TO_SESSION,
)
from amoeba.store.adoption import record_counts
from amoeba.store.machines import hash_token
from amoeba.store.relocate import backup_store
from amoeba.store.view_sign_ins import insert_sign_in, new_secret, sign_out_all
from amoeba.wire.protocol import (
    ADOPT_UPLOAD_PATH,
    CALL_PATH_PREFIX,
    HEADER_AUTHORIZATION,
    HEADER_HUB_TIME,
    JOIN_PATH,
    MAX_CALL_BYTES,
    SERVED_OPERATIONS,
    STEP_CALLS,
    VIEW_ASSETS_PATH_PREFIX,
    VIEW_PATH,
    DoneReply,
    RefusalCode,
)
from hub.call_support import ALPHA_TOKEN, NOW, result_of
from hub.in_process_hub import InProcessHub
from hub.upload_support import upload_whole
from hub.view_http import ViewClient
from hub.view_support import make_code, make_sign_in, table_text

MACHINES = {"subject": "machines"}
SESSIONS = {"subject": "sessions"}
#: Subjects of ``list`` the page may read, with their aliases.
PAGE_SUBJECTS = {
    *("machines", "machine", "sessions", "session", "programs", "program"),
    *("members", "member", "standing", "rules", "rule"),
    *("mandates", "mandate"),
}


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path) as running:
        yield running


@pytest.fixture
def browser(hub: InProcessHub) -> ViewClient:
    return ViewClient(hub)


def test_a_sign_in_then_both_reads(
    hub: InProcessHub, browser: ViewClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    code = make_code(hub.rig)
    answer = browser.sign_in(code)
    assert answer.status == 200
    assert answer.done().result == {}
    cookie = browser.cookie_of(answer)
    attributes = (answer.header("Set-Cookie") or "").split("; ")
    assert {"HttpOnly", "SameSite=Strict", "Path=/view", "Secure"} <= set(attributes)
    assert answer.header("Cache-Control") == "no-store"

    for subject in (MACHINES, SESSIONS):
        read = browser.read("list", subject, cookie)
        assert read.status == 200
        assert read.done().result
        assert read.header(HEADER_HUB_TIME) is not None
        assert read.header("Cache-Control") == "no-store"

    secrets = (code, cookie)
    rows = table_text(hub.rig, "view_codes") + table_text(hub.rig, "view_sign_ins")
    assert not any(secret in rows for secret in secrets)
    assert not any(secret in caplog.text for secret in secrets)


@pytest.mark.parametrize("origin", [None, "https://elsewhere.example"])
def test_a_missing_or_foreign_origin_is_refused_before_the_cookie(
    hub: InProcessHub, browser: ViewClient, origin: str | None
) -> None:
    cookie = make_sign_in(hub.rig)
    headers = {} if origin is None else {"Origin": origin}
    headers["Cookie"] = f"{browser.cookie_name}={cookie}"
    answer = browser.read("list", MACHINES, cookie, headers)
    assert answer.status == 403
    assert answer.refusal().code is RefusalCode.WRONG_ORIGIN
    # A refused origin is no sign-in: the same cookie reads with its own origin.
    assert browser.read("list", MACHINES, cookie).status == 200


@pytest.mark.parametrize("path", ["/view/sign-in", "/view/call/list"])
def test_a_missing_or_oversized_length_is_malformed_before_the_body(
    browser: ViewClient, path: str
) -> None:
    missing = browser.send("POST", path, browser.own())
    assert missing.refusal().code is RefusalCode.MALFORMED_CALL
    over = browser.send("POST", path, browser.own(), length=str(MAX_CALL_BYTES + 1))
    assert over.refusal().code is RefusalCode.MALFORMED_CALL
    assert over.header("Cache-Control") == "no-store"


#: Operations a page may run, beside ``list`` of those subjects (382 D2, 383 D4,
#: 384 D4 and D7).
PAGE_NAMES = {
    OperationName.SESSION,
    OperationName.NEEDS_YOU,
    OperationName.ANSWER,
    OperationName.DISMISS,
    OperationName.CARRY_STOP,
    OperationName.ACTIVITY,
    OperationName.MARK_READ,
}


def test_the_walk_below_leaves_out_only_the_pages_own_calls() -> None:
    assert set(PAGE_CALLS) == {
        OperationName.LIST,
        *PAGE_NAMES,
        WRITE_TO_SESSION,
        CANCEL_MESSAGE,
        GIVE_MANDATE,
    }


@pytest.mark.parametrize("name", [WRITE_TO_SESSION, CANCEL_MESSAGE, GIVE_MANDATE])
def test_the_calls_only_the_page_has_are_reached_with_a_sign_in_and_not_without(
    hub: InProcessHub, browser: ViewClient, name: str
) -> None:
    cookie = make_sign_in(hub.rig)
    foreign = {**browser.own(cookie), "Origin": "https://elsewhere.example"}

    reached = browser.read(name, {}, cookie).done().result
    signed_out = browser.read(name, {}, None).refusal()
    elsewhere = browser.read(name, {}, cookie, foreign).refusal()

    assert (reached["outcome"], reached["rejection"]) == ("rejected", "malformed")
    assert signed_out.code is RefusalCode.SIGNED_OUT
    assert elsewhere.code is RefusalCode.WRONG_ORIGIN


def _unreachable_documents() -> list[tuple[str, object]]:
    names = {*SERVED_OPERATIONS, *STEP_CALLS, "hello", "adopt_begin"}
    names -= PAGE_NAMES
    calls: list[tuple[str, object]] = [(name, {}) for name in sorted(names)]
    others = [s.value for s in ListSubject if s.value not in PAGE_SUBJECTS]
    return calls + [("list", {"subject": subject}) for subject in others]


@pytest.mark.parametrize(("name", "document"), _unreachable_documents())
def test_a_page_reaches_nothing_but_its_own_calls(
    hub: InProcessHub, browser: ViewClient, name: str, document: object
) -> None:
    cookie = make_sign_in(hub.rig)
    answer = browser.read(name, document, cookie)
    assert answer.refusal().code is RefusalCode.NOT_SERVED, (name, document)


def test_a_page_reads_a_session_and_writes_nothing(
    hub: InProcessHub, browser: ViewClient
) -> None:
    now = hub.rig.clock()
    with hub.rig.open_store() as store:
        machine = hub.rig.machine(ALPHA_TOKEN)
        assert machine is not None
        store.act_as(machine)
        tick(store, ONE, now=now)
        report(store, "A line", conversation="talk", now=now)
        say(store, "talk", "expired", expires_in_days=0, now=now)
        say(store, "talk", "kept", now=now)
    said = "SELECT text FROM said_records ORDER BY id"
    cookie = make_sign_in(hub.rig)

    page = browser.read("session", {"session": ONE}, cookie).done().result

    assert page["outcome"] == "shown"
    assert [word["text"] for word in cast("list[Any]", page["words"])] == ["kept"]
    # A machine's own call would delete the expired word; the page's leaves it.
    assert hub.rig.rows(said) == [("expired",), ("kept",)]
    door = result_of(hub.rig.call("session", {"session": ONE}))
    assert isinstance(door, DoneReply)
    # ``work`` is what the machine's own door adds to every reply (262).
    assert door.result == {**page, "work": False}


@pytest.mark.parametrize("document", [{}, {"session": "short"}, [], None])
def test_a_pages_malformed_session_is_rejected_by_the_operation(
    hub: InProcessHub, browser: ViewClient, document: object
) -> None:
    answer = browser.read("session", document, make_sign_in(hub.rig))
    result = answer.done().result
    assert (result["outcome"], result["rejection"]) == ("rejected", "malformed")


def test_the_cookie_opens_no_other_door(hub: InProcessHub, browser: ViewClient) -> None:
    cookie = make_sign_in(hub.rig)
    cookie_header = {"Cookie": f"{browser.cookie_name}={cookie}"}
    for path in (f"{CALL_PATH_PREFIX}list", ADOPT_UPLOAD_PATH):
        answer = browser.send("POST", path, cookie_header, b"{}")
        assert answer.status in {400, 401, 403}, (path, answer)
        assert answer.refusal().code is not RefusalCode.SIGNED_OUT
    # /join takes no credential, so the cookie is ignored there, as any other header.
    join = browser.send("POST", JOIN_PATH, cookie_header, b"{}")
    assert join.refusal().code is RefusalCode.DOOR_VERSION


def test_a_machine_token_is_not_a_sign_in(
    hub: InProcessHub, browser: ViewClient
) -> None:
    make_sign_in(hub.rig)
    headers = browser.own(**{HEADER_AUTHORIZATION: f"Bearer {ALPHA_TOKEN}"})
    answer = browser.read("list", MACHINES, None, headers)
    assert answer.status == 401
    assert answer.refusal().code is RefusalCode.SIGNED_OUT


def test_an_ended_sign_in_is_signed_out_even_if_not_swept(
    hub: InProcessHub, browser: ViewClient
) -> None:
    cookie = make_sign_in(hub.rig, hours=1)
    assert browser.read("list", MACHINES, cookie).status == 200
    hub.rig.advance(hours=2)
    answer = browser.read("list", MACHINES, cookie)
    assert answer.refusal().code is RefusalCode.SIGNED_OUT
    assert hub.rig.rows("SELECT count(*) FROM view_sign_ins") == [(1,)]


def test_view_sign_out_all_ends_the_next_read(
    hub: InProcessHub, browser: ViewClient
) -> None:
    cookie = make_sign_in(hub.rig)
    assert browser.read("list", MACHINES, cookie).status == 200
    with hub.rig.open_store() as store:
        owner = hub.rig.machine(ALPHA_TOKEN)
        assert owner is not None
        store.act_as(owner)
        with store.write() as transaction:
            sign_out_all(transaction, hub.rig.clock())
    answer = browser.read("list", MACHINES, cookie)
    assert answer.refusal().code is RefusalCode.SIGNED_OUT


def test_the_page_directory_serves_its_files_and_nothing_outside(
    tmp_path: Path,
) -> None:
    page = tmp_path / "page"
    (page / "assets").mkdir(parents=True)
    (page / INDEX_NAME).write_text("<html>stand-in</html>")
    (page / "assets" / "app.js").write_text("console.log(1)")
    (page / "secret.txt").write_text("not for the page")
    with InProcessHub(tmp_path / "hub", page_directory=page) as hub:
        browser = ViewClient(hub)
        index = browser.send("GET", VIEW_PATH)
        assert index.status == 200
        assert index.body == b"<html>stand-in</html>"
        assert index.header("Cache-Control") == "no-cache"
        assert index.header("X-Content-Type-Options") == "nosniff"
        assert index.header("Referrer-Policy") == "no-referrer"
        assert index.header("Content-Security-Policy") == CONTENT_SECURITY_POLICY
        asset = browser.send("GET", f"{VIEW_ASSETS_PATH_PREFIX}app.js")
        assert asset.status == 200
        assert asset.body == b"console.log(1)"
        assert asset.header("X-Content-Type-Options") == "nosniff"
        for outside in ("../secret.txt", "..%2fsecret.txt", "missing.js"):
            denied = browser.send("GET", f"{VIEW_ASSETS_PATH_PREFIX}{outside}")
            assert denied.status == 404, outside
            assert b"not for the page" not in denied.body


def test_with_no_built_page_the_index_is_503_naming_the_command(
    tmp_path: Path,
) -> None:
    with InProcessHub(tmp_path / "hub", page_directory=tmp_path / "none") as hub:
        answer = ViewClient(hub).send("GET", VIEW_PATH)
        assert answer.status == 503
        assert NOT_BUILT_MESSAGE.encode() in answer.body
        assert b"pnpm --dir page install && pnpm --dir page build" in answer.body


def test_a_laptops_sign_in_is_gone_once_the_laptop_is_adopted(tmp_path: Path) -> None:
    laptop = tmp_path / "laptop" / "amoeba.sqlite3"
    cookie = new_secret()
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.write() as transaction:
            owner = transaction.acting("view").owner_id
            insert_sign_in(transaction, hash_token(cookie), owner, NOW, 72)
        with store.read() as transaction:
            counts = record_counts(transaction)
    copy = tmp_path / "laptop" / "copy.sqlite3"
    backup_store(laptop, copy)
    with closing(sqlite3.connect(copy, isolation_level=None)) as raw:
        raw.execute("DELETE FROM adoption")
    with InProcessHub(tmp_path / "hub", seeded=False) as hub:
        done = upload_whole(
            hub.address, hub.cert_path, copy.read_bytes(), ALPHA_TOKEN, counts
        )
        assert isinstance(done, DoneReply), done
        answer = ViewClient(hub).read("list", MACHINES, cookie)
        assert answer.refusal().code is RefusalCode.SIGNED_OUT
        assert hub.rig.rows("SELECT count(*) FROM view_sign_ins") == [(0,)]
