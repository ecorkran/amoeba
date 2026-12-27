"""One page read, at handler level (slice 380, D3, D4, D5, D6)."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.config.user_config import ConfigError, UserConfig
from amoeba.hub.call_refusals import CallReply
from amoeba.hub.store_open import open_hub_store_for_reading
from amoeba.hub.view_calls import PageEdges, handle_page_call
from amoeba.hub.view_sign_in import ViewPost
from amoeba.store.errors import StoreError
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import sign_out_all
from amoeba.wire.protocol import (
    HEADER_HUB_TIME,
    DoneReply,
    RefusalCode,
    RefusedReply,
)
from amoeba.wire.times import DOOR_VERSION
from hub.call_support import ALPHA_TOKEN, NOW, HubRig, build_rig, result_of
from hub.view_support import (
    COOKIE_NAME,
    PEER,
    SCHEME,
    make_sign_in,
    own_headers,
)

MACHINES = {"document": {"subject": "machines"}}


class Opener:
    """Opens the rig's store for reading, counting opens and closes."""

    def __init__(self, rig: HubRig, failure: Exception | None = None) -> None:
        self.rig = rig
        self.failure = failure
        self.opened = 0

    def __call__(self) -> Store:
        self.opened += 1
        if self.failure is not None:
            raise self.failure
        return open_hub_store_for_reading(self.rig.layout)


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path / "hub")


@pytest.fixture
def closes(monkeypatch: pytest.MonkeyPatch) -> list[Store]:
    """The stores closed so far."""
    closed: list[Store] = []
    real = Store.close

    def spy(store: Store) -> None:
        closed.append(store)
        real(store)

    monkeypatch.setattr(Store, "close", spy)
    return closed


def _post(document: object, cookie: str | None, **headers: str) -> ViewPost:
    sent = own_headers(**headers)
    if cookie is not None:
        sent["Cookie"] = f"{COOKIE_NAME}={cookie}"
    return ViewPost(headers=sent, body=json.dumps(document).encode(), peer=PEER)


def _no_write() -> Store:
    raise AssertionError("a read opened the store for writing")


def _call(
    rig: HubRig,
    name: str,
    post: ViewPost,
    opener: Opener | None = None,
    load_config: object = None,
) -> CallReply:
    edges = PageEdges(
        scheme=SCHEME,
        open_read_store=opener or Opener(rig),
        open_write_store=_no_write,
        clock=rig.clock,
        load_config=load_config or (lambda: rig.config()),  # type: ignore[arg-type]
        door_version=DOOR_VERSION,
    )
    return handle_page_call(name, post, edges)


def _refused(reply: CallReply) -> RefusedReply:
    parsed = result_of(reply)
    assert isinstance(parsed, RefusedReply), parsed
    return parsed


def test_a_foreign_origin_and_a_name_outside_page_calls_never_open_the_store(
    rig: HubRig,
) -> None:
    cookie = make_sign_in(rig)
    opener = Opener(rig)

    foreign = _call(rig, "list", _post(MACHINES, cookie, Origin="https://evil"), opener)
    dependencies = _call(
        rig, "list", _post({"document": {"subject": "dependencies"}}, cookie), opener
    )
    step = _call(rig, "view_code", _post({"document": {}}, cookie), opener)
    plain = _call(rig, "status", _post({"document": {}}, cookie), opener)
    extra = [
        _call(rig, "list", _post({"document": document}, cookie), opener)
        for document in (
            {"subject": "machines", "all": True},
            {"subject": "standing", "all": True},
            {"subject": "members", "program": "demo"},
            {"subject": "rules", "program": "demo"},
            {"all": True},
        )
    ]
    unhashable = [
        _call(rig, "list", _post({"document": {"subject": subject}}, cookie), opener)
        for subject in (["machines"], {"machines": 1}, 7, None)
    ]

    assert _refused(foreign).code is RefusalCode.WRONG_ORIGIN
    refused = (dependencies, step, plain, *extra, *unhashable)
    assert {_refused(reply).code for reply in refused} == {RefusalCode.NOT_SERVED}
    more = _call(rig, "needs_you", _post({"document": {"all": True}}, cookie), opener)
    assert _refused(more).code is RefusalCode.NOT_SERVED
    assert opener.opened == 0


def test_no_unknown_expired_or_ended_cookie_is_signed_out(rig: HubRig) -> None:
    expired = make_sign_in(rig, now=NOW - timedelta(hours=2), hours=1)
    ended = make_sign_in(rig)
    with rig.open_store() as store, store.write() as transaction:
        sign_out_all(transaction, NOW)
    live = make_sign_in(rig)

    cases = [None, "not-a-sign-in", expired, ended]
    codes = [
        _refused(_call(rig, "list", _post(MACHINES, cookie))).code for cookie in cases
    ]

    assert codes == [RefusalCode.SIGNED_OUT] * 4
    assert isinstance(result_of(_call(rig, "list", _post(MACHINES, live))), DoneReply)


def test_a_machine_token_without_the_cookie_is_signed_out(rig: HubRig) -> None:
    post = _post(MACHINES, None, Authorization=f"Bearer {ALPHA_TOKEN}")

    assert _refused(_call(rig, "list", post)).code is RefusalCode.SIGNED_OUT


def test_a_good_cookie_runs_list_machines_with_no_calling_row(rig: HubRig) -> None:
    cookie = make_sign_in(rig)

    done = result_of(_call(rig, "list", _post(MACHINES, cookie)))

    assert isinstance(done, DoneReply)
    machines = done.result["machines"]
    assert isinstance(machines, list)
    assert sorted(row["name"] for row in machines) == ["alpha", "beta"]  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]
    assert not any(row["calling"] for row in machines)  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]


def test_the_session_alias_and_sessions_are_read_too(rig: HubRig) -> None:
    cookie = make_sign_in(rig)

    for subject in ("sessions", "session", "machine"):
        reply = _call(rig, "list", _post({"document": {"subject": subject}}, cookie))
        assert isinstance(result_of(reply), DoneReply), subject


@pytest.mark.parametrize(
    "document",
    [
        {"subject": "programs", "all": True},
        {"subject": "members"},
        {"subject": "standing"},
        {"subject": "machines"},
        {"subject": "rules"},
    ],
)
def test_each_read_of_what_amoeba_knows_runs_on_the_connection_that_cannot_write(
    rig: HubRig, document: dict[str, object]
) -> None:
    cookie = make_sign_in(rig)
    opener = Opener(rig)

    done = result_of(_call(rig, "list", _post({"document": document}, cookie), opener))

    # ``_no_write`` fails a call that asks for the other connection.
    assert isinstance(done, DoneReply), done
    assert isinstance(done.result[str(document["subject"])], list)
    assert opener.opened == 1


def test_a_store_error_a_config_error_and_a_fault_are_told_apart(rig: HubRig) -> None:
    cookie = make_sign_in(rig)

    store_error = _refused(
        _call(
            rig,
            "list",
            _post(MACHINES, cookie),
            Opener(rig, StoreError("the store is gone")),
        )
    )

    def broken() -> UserConfig:
        raise ConfigError("config.yaml: session_stale_seconds: not a number")

    config_error = _refused(
        _call(rig, "list", _post(MACHINES, cookie), load_config=broken)
    )
    fault = _refused(
        _call(rig, "list", _post(MACHINES, cookie), Opener(rig, RuntimeError("boom")))
    )

    assert store_error.code is RefusalCode.HUB_ERROR
    assert "the store is gone" in store_error.message
    assert config_error.code is RefusalCode.HUB_ERROR
    assert "session_stale_seconds" in config_error.message
    assert fault.code is RefusalCode.HUB_FAULT
    assert "boom" not in fault.message


def test_the_connection_is_closed_after_a_done_a_refused_and_a_failed_read(
    rig: HubRig, closes: list[Store]
) -> None:
    cookie = make_sign_in(rig)
    closes.clear()

    def broken() -> UserConfig:
        raise ConfigError("config.yaml: session_stale_seconds: not a number")

    _call(rig, "list", _post(MACHINES, cookie))
    after_done = len(closes)
    _call(rig, "list", _post(MACHINES, None))
    after_refused = len(closes)
    _call(rig, "list", _post(MACHINES, cookie), load_config=broken)

    assert (after_done, after_refused, len(closes)) == (1, 2, 3)


@pytest.mark.parametrize("cookie", ["live", None])
def test_every_reply_carries_the_hubs_time(rig: HubRig, cookie: str | None) -> None:
    value = make_sign_in(rig) if cookie else None

    for post in (
        _post(MACHINES, value),
        _post(MACHINES, value, Origin="https://evil"),
        _post({"document": {"subject": "dependencies"}}, value),
    ):
        reply = _call(rig, "list", post)
        assert reply.headers[HEADER_HUB_TIME] == "2026-11-21T12:00:00+00:00"


def test_a_signed_in_read_writes_nothing(rig: HubRig) -> None:
    cookie = make_sign_in(rig)
    before = rig.rows("SELECT * FROM view_sign_ins")

    _call(rig, "list", _post(MACHINES, cookie))

    assert rig.rows("SELECT * FROM view_sign_ins") == before
    assert rig.rows("SELECT COUNT(*) FROM call_results") == [(0,)]
