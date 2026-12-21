"""The page's reads under load and failure on the in-process hub (slice 380, 7.10):
the lock, the limiter, the config, a restart and an adoption."""

from __future__ import annotations

import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest
from store.seed_all import seed_every_table
from store_open import open_local_store

from amoeba.config.user_config import ConfigError, UserConfig
from amoeba.hub.adoption_load import LoadHooks
from amoeba.hub.calls import CALL_ORDER
from amoeba.hub.view_routes import PAGE_READ_THREADS
from amoeba.store.adoption import record_counts
from amoeba.store.relocate import backup_store
from amoeba.wire.protocol import RefusalCode
from hub.call_support import ALPHA_TOKEN
from hub.in_process_hub import InProcessHub
from hub.upload_support import upload_whole
from hub.view_http import Answer, ViewClient
from hub.view_support import make_code, make_sign_in

MACHINES = {"subject": "machines"}
SESSIONS = {"subject": "sessions"}
#: A read must answer inside this while the door's locks are held (Technical
#: Requirements).
ANSWER_SECONDS = 1.0
WAIT_SECONDS = 10.0
BUSY_WAIT_SECONDS = 0.5


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path) as running:
        yield running


def test_reads_answer_while_the_call_order_and_the_write_lock_are_held(
    hub: InProcessHub,
) -> None:
    browser = ViewClient(hub)
    cookie = make_sign_in(hub.rig)
    with (
        closing(
            sqlite3.connect(hub.rig.layout.store_path, isolation_level=None)
        ) as raw,
        CALL_ORDER,
    ):
        raw.execute("BEGIN IMMEDIATE")
        try:
            for subject in (MACHINES, SESSIONS):
                started = time.monotonic()
                answer = browser.read("list", subject, cookie)
                assert answer.status == 200
                assert time.monotonic() - started < ANSWER_SECONDS
        finally:
            raw.execute("ROLLBACK")


def test_a_config_that_breaks_after_the_sign_in_is_hub_error_until_fixed(
    hub: InProcessHub,
) -> None:
    browser = ViewClient(hub)
    cookie = make_sign_in(hub.rig)
    working = hub.rig.config

    def broken() -> UserConfig:
        raise ConfigError("config.yaml: view_sign_in_hours: not a number")

    hub.rig.config = broken
    refused = browser.read("list", MACHINES, cookie).refusal()
    hub.rig.config = working
    answer = browser.read("list", MACHINES, cookie)

    assert refused.code is RefusalCode.HUB_ERROR
    assert "view_sign_in_hours" in refused.message
    assert answer.status == 200


def test_a_sign_in_works_after_the_hub_stops_and_starts_again(
    hub: InProcessHub,
) -> None:
    code = make_code(hub.rig)
    hub.stop()
    hub.start()
    browser = ViewClient(hub)
    cookie = browser.cookie_of(browser.sign_in(code))
    assert browser.read("list", MACHINES, cookie).status == 200


def test_a_fifth_read_while_four_are_held_is_hub_error_after_the_wait(
    tmp_path: Path,
) -> None:
    entered = threading.Semaphore(0)
    release = threading.Event()

    def gate() -> None:
        entered.release()
        assert release.wait(WAIT_SECONDS), "the test never released the reads"

    with InProcessHub(tmp_path, read_wait_seconds=BUSY_WAIT_SECONDS) as hub:
        browser = ViewClient(hub)
        cookie = make_sign_in(hub.rig)
        hub.read_gate = gate
        answers: list[Answer] = []
        held = [
            threading.Thread(
                target=lambda: answers.append(browser.read("list", MACHINES, cookie))
            )
            for _ in range(PAGE_READ_THREADS)
        ]
        for thread in held:
            thread.start()
        for _ in held:
            assert entered.acquire(timeout=WAIT_SECONDS)

        started = time.monotonic()
        fifth = browser.read("list", MACHINES, cookie)
        waited = time.monotonic() - started
        release.set()
        for thread in held:
            thread.join(WAIT_SECONDS)

        refusal = fifth.refusal()
        assert refusal.code is RefusalCode.HUB_ERROR
        assert "busy" in refusal.message
        assert BUSY_WAIT_SECONDS * 0.8 <= waited < BUSY_WAIT_SECONDS + 3
        assert fifth.header("Amoeba-Hub-Time") is not None
        assert [answer.status for answer in answers] == [200] * PAGE_READ_THREADS
        # The held reads gave their places back: a read now answers.
        assert browser.read("list", MACHINES, cookie).status == 200


def test_a_read_during_an_adoption_load_answers_and_one_after_it_does(
    tmp_path: Path,
) -> None:
    laptop = tmp_path / "laptop" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.read() as transaction:
            counts = record_counts(transaction)
    copy = tmp_path / "laptop" / "copy.sqlite3"
    backup_store(laptop, copy)
    with closing(sqlite3.connect(copy, isolation_level=None)) as raw:
        raw.execute("DELETE FROM adoption")
    body = copy.read_bytes()
    held, release = threading.Event(), threading.Event()

    def hold_the_load() -> None:
        held.set()
        assert release.wait(WAIT_SECONDS), "the test never released the load"

    with InProcessHub(
        tmp_path / "hub",
        seeded=False,
        load_hooks=LoadHooks(after_loading_mark=hold_the_load),
    ) as hub:
        browser = ViewClient(hub)
        cookie = make_sign_in(hub.rig)
        loading = threading.Thread(
            target=lambda: upload_whole(
                hub.address, hub.cert_path, body, ALPHA_TOKEN, counts
            )
        )
        loading.start()
        assert held.wait(WAIT_SECONDS)

        during = browser.read("list", MACHINES, cookie)
        release.set()
        loading.join(WAIT_SECONDS)

        assert during.status == 200 or (during.refusal().code is RefusalCode.HUB_ERROR)
        # The load emptied the old sign-in; a new code signs in and reads.
        assert browser.read("list", MACHINES, cookie).refusal().code is (
            RefusalCode.SIGNED_OUT
        )
        fresh = browser.cookie_of(browser.sign_in(make_code(hub.rig)))
        assert browser.read("list", MACHINES, fresh).status == 200
