"""The page's sign-in exchange, at handler level (slice 380, D2, D3)."""

from __future__ import annotations

import logging
import threading
import time
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.config.user_config import ConfigError, UserConfig
from amoeba.hub.call_refusals import CallReply
from amoeba.hub.calls import CALL_ORDER
from amoeba.hub.store_open import open_hub_store
from amoeba.hub.view_sign_in import HEADER_SET_COOKIE, cookie_header, cookie_value
from amoeba.store.errors import LocalStoreClosedError
from amoeba.store.machines import hash_token
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import CODE_LIFETIME
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from hub.call_support import NOW, HubRig, build_rig, result_of
from hub.view_support import (
    COOKIE_NAME,
    HOST,
    SCHEME,
    make_code,
    own_headers,
    post_of,
    sign_in,
    table_text,
)

HOURS = 72


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path / "hub")


def _refusal(reply: CallReply) -> RefusedReply:
    parsed = result_of(reply)
    assert isinstance(parsed, RefusedReply), parsed
    return parsed


def test_a_good_code_signs_in_with_the_cookie_of_d3_and_holds_no_secret(
    rig: HubRig, caplog: pytest.LogCaptureFixture
) -> None:
    code = make_code(rig)
    caplog.set_level(logging.DEBUG)

    reply = sign_in(rig, post_of({"code": code}))

    done = result_of(reply)
    assert isinstance(done, DoneReply)
    assert done.result == {}
    cookie = reply.headers[HEADER_SET_COOKIE]
    name_and_value, *attributes = cookie.split("; ")
    name, _, value = name_and_value.partition("=")
    assert name == COOKIE_NAME == "amoeba_view_8443"
    assert attributes == [
        "HttpOnly",
        "SameSite=Strict",
        "Path=/view",
        f"Max-Age={HOURS * 3600}",
        "Secure",
    ]
    assert rig.rows("SELECT COUNT(*) FROM view_codes") == [(0,)]
    assert rig.rows("SELECT sign_in_hash FROM view_sign_ins") == [(hash_token(value),)]
    for secret in (code, value):
        assert secret not in table_text(rig, "view_codes")
        assert secret not in table_text(rig, "view_sign_ins")
        assert secret not in caplog.text


def test_the_cookie_is_not_secure_on_plain_http_and_names_the_default_port() -> None:
    cookie = cookie_header("v", 2, "127.0.0.1", "http")

    assert cookie.split("; ") == [
        "amoeba_view_80=v",
        "HttpOnly",
        "SameSite=Strict",
        "Path=/view",
        "Max-Age=7200",
    ]


def test_the_cookie_is_read_by_its_name_among_others() -> None:
    headers = {"Host": HOST, "Cookie": f"a=1; {COOKIE_NAME}=abc; amoeba_view_1=zzz"}

    assert cookie_value(headers, SCHEME) == "abc"
    assert cookie_value({"Host": HOST, "Cookie": "a=1"}, SCHEME) is None
    assert cookie_value({"Host": HOST}, SCHEME) is None


def test_the_same_code_posted_at_once_from_two_threads_wins_once(rig: HubRig) -> None:
    code = make_code(rig)
    barrier = threading.Barrier(2)
    outcomes: list[object] = []

    def post() -> None:
        barrier.wait()
        outcomes.append(result_of(sign_in(rig, post_of({"code": code}))))

    threads = [threading.Thread(target=post) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)

    kinds = sorted(type(outcome).__name__ for outcome in outcomes)
    assert kinds == ["DoneReply", "RefusedReply"]
    refused = next(o for o in outcomes if isinstance(o, RefusedReply))
    assert refused.code is RefusalCode.SIGN_IN_REFUSED
    assert rig.rows("SELECT COUNT(*) FROM view_sign_ins") == [(1,)]


def test_a_used_an_expired_and_a_wrong_code_are_all_sign_in_refused(
    rig: HubRig,
) -> None:
    used = make_code(rig)
    assert isinstance(result_of(sign_in(rig, post_of({"code": used}))), DoneReply)
    expired = make_code(rig, now=NOW - CODE_LIFETIME - timedelta(seconds=1))

    refusals = [
        _refusal(sign_in(rig, post_of({"code": code}))).message
        for code in (used, expired, "not-a-code")
    ]

    assert len(set(refusals)) == 1
    for code in (used, expired):
        assert code not in refusals[0]


def test_a_wrong_code_while_call_order_is_held_is_refused_within_a_second(
    rig: HubRig,
) -> None:
    started = time.monotonic()
    with CALL_ORDER:
        reply = sign_in(rig, post_of({"code": "no-such-code"}))

    assert _refusal(reply).code is RefusalCode.SIGN_IN_REFUSED
    assert time.monotonic() - started < 1.0


def test_a_config_that_breaks_before_the_sign_in_is_a_hub_error_and_spends_nothing(
    rig: HubRig,
) -> None:
    code = make_code(rig)
    working = rig.config

    def broken() -> UserConfig:
        raise ConfigError("config.yaml: view_sign_in_hours: not a number")

    rig.config = broken
    refused = _refusal(sign_in(rig, post_of({"code": code})))
    rig.config = working
    done = sign_in(rig, post_of({"code": code}))

    assert refused.code is RefusalCode.HUB_ERROR
    assert "view_sign_in_hours" in refused.message
    assert isinstance(result_of(done), DoneReply)


@pytest.mark.parametrize(
    "headers",
    [
        {"Host": HOST},
        {"Host": HOST, "Origin": "https://evil.example"},
        {"Host": HOST, "Origin": "http://hub.example:8443"},
        {"Origin": "https://hub.example:8443"},
    ],
)
def test_a_missing_or_foreign_origin_is_wrong_origin_before_the_body_is_read(
    rig: HubRig, headers: dict[str, str]
) -> None:
    code = make_code(rig)

    # The body is not even JSON: the origin is judged first.
    reply = sign_in(rig, post_of(None, headers, raw=b"{not json"))
    again = sign_in(rig, post_of({"code": code}, headers))

    assert _refusal(reply).code is RefusalCode.WRONG_ORIGIN
    assert _refusal(again).code is RefusalCode.WRONG_ORIGIN
    assert rig.rows("SELECT COUNT(*) FROM view_codes") == [(1,)]


@pytest.mark.parametrize("raw", [b"{not json", b"[]", b'{"code": 1}', b'{"x": "y"}'])
def test_a_body_that_is_not_a_code_is_malformed_call(rig: HubRig, raw: bytes) -> None:
    reply = sign_in(rig, post_of(None, own_headers(), raw=raw))

    assert _refusal(reply).code is RefusalCode.MALFORMED_CALL


def test_a_write_opener_that_raises_is_hub_error_and_the_code_still_works(
    rig: HubRig,
) -> None:
    code = make_code(rig)

    def closed() -> Store:
        raise LocalStoreClosedError("this machine joined a hub since the page loaded")

    refused = _refusal(sign_in(rig, post_of({"code": code}), open_write_store=closed))
    done = sign_in(
        rig,
        post_of({"code": code}),
        open_write_store=lambda: open_hub_store(rig.layout),
    )

    assert refused.code is RefusalCode.HUB_ERROR
    assert "this machine joined a hub" in refused.message
    assert isinstance(result_of(done), DoneReply)
