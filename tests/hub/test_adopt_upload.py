"""The upload route: its checks before the body, the body, and the load (slice 264, D2).

Every test runs the real hub app over real TLS (``InProcessHub``) and sends with the
raw sender, which can make the mistakes the real client never makes.
"""

from __future__ import annotations

import errno
import json
import logging
import os
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from amoeba.hub.adoption_load import LoadHooks
from amoeba.hub.upload import UploadHooks
from amoeba.store.adoption import RECORD_TABLES, non_empty, record_counts
from amoeba.wire.protocol import (
    ADOPT_COUNTS_KEY,
    ADOPT_OUTCOME_KEY,
    ADOPT_OUTCOME_LOADED,
    HEADER_AUTHORIZATION,
    HEADER_ROW_COUNTS,
    HEADER_STORE_SHA256,
    DoneReply,
    RefusalCode,
    RefusedReply,
)
from amoeba.wire.times import UploadTimes
from hub.call_support import ALPHA_TOKEN
from hub.in_process_hub import InProcessHub
from hub.upload_support import (
    CONTENT_LENGTH,
    RawUpload,
    laptop_copy,
    upload_headers,
    upload_whole,
    zero_counts,
)

WAIT_SECONDS = 20.0


@pytest.fixture
def copy(tmp_path: Path) -> tuple[bytes, dict[str, int]]:
    return laptop_copy(tmp_path)


def _wait_until(condition: Callable[[], bool], what: str) -> None:
    deadline = time.monotonic() + WAIT_SECONDS
    while not condition():
        assert time.monotonic() < deadline, f"timed out waiting for {what}"
        time.sleep(0.01)


def _hub_counts(hub: InProcessHub) -> dict[str, int]:
    with hub.rig.open_store() as store, store.read() as transaction:
        return record_counts(transaction)


def _upload_files(hub: InProcessHub) -> list[Path]:
    return sorted(hub.rig.layout.state_home.glob("adoption-upload*"))


def _refusal_lines(caplog: pytest.LogCaptureFixture, code: RefusalCode) -> list[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if f"code={code.value} " in record.getMessage()
    ]


def _refused(reply: object, code: RefusalCode) -> str:
    assert isinstance(reply, RefusedReply), reply
    assert reply.code is code, reply
    return reply.message


def _headers_only(
    hub: InProcessHub, headers: dict[str, str]
) -> DoneReply | RefusedReply:
    """Send the request line and headers and nothing else; read the answer."""
    with RawUpload(hub.address, hub.cert_path, headers) as sender:
        sender.open()
        return sender.reply()


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


# --- before the body (3.6) ------------------------------------------------------


@pytest.mark.parametrize(
    "missing", [CONTENT_LENGTH, HEADER_STORE_SHA256, HEADER_ROW_COUNTS]
)
def test_a_missing_header_is_malformed_call_before_any_body_is_read(
    hub: InProcessHub,
    copy: tuple[bytes, dict[str, int]],
    missing: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    body, counts = copy
    headers = upload_headers(body, ALPHA_TOKEN, counts)
    del headers[missing]
    caplog.set_level(logging.WARNING)

    reply = _headers_only(hub, headers)

    _refused(reply, RefusalCode.MALFORMED_CALL)
    assert len(_refusal_lines(caplog, RefusalCode.MALFORMED_CALL)) == 1
    assert _upload_files(hub) == []


@pytest.mark.parametrize(
    "counts",
    [
        {**zero_counts(), "surprise": 0},
        {name: 0 for name in RECORD_TABLES[1:]},
        {**zero_counts(), "programs": -1},
        {**zero_counts(), "programs": "1"},
        {**zero_counts(), "programs": True},
    ],
)
def test_a_counts_header_that_is_not_one_count_per_record_table_is_malformed(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]], counts: dict[str, object]
) -> None:
    body, _ = copy
    headers = upload_headers(body, ALPHA_TOKEN, {})
    headers[HEADER_ROW_COUNTS] = json.dumps(counts)

    _refused(_headers_only(hub, headers), RefusalCode.MALFORMED_CALL)


def test_a_counts_header_that_is_not_json_is_malformed(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    headers = upload_headers(body, ALPHA_TOKEN, counts)
    headers[HEADER_ROW_COUNTS] = "{not json"

    _refused(_headers_only(hub, headers), RefusalCode.MALFORMED_CALL)


def test_a_sha256_that_is_not_hex_digits_is_malformed(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    headers = upload_headers(body, ALPHA_TOKEN, counts, sha256="not-a-digest")

    _refused(_headers_only(hub, headers), RefusalCode.MALFORMED_CALL)


@pytest.mark.parametrize("token", ["wrong-token", ""])
def test_a_bad_token_is_refused_before_the_body_is_read(
    hub: InProcessHub,
    copy: tuple[bytes, dict[str, int]],
    token: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    body, counts = copy
    headers = upload_headers(body, token, counts)
    caplog.set_level(logging.WARNING)

    reply = _headers_only(hub, headers)

    _refused(reply, RefusalCode.BAD_TOKEN)
    assert len(_refusal_lines(caplog, RefusalCode.BAD_TOKEN)) == 1
    assert _upload_files(hub) == []


def test_no_token_at_all_is_bad_token(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    headers = upload_headers(body, ALPHA_TOKEN, counts)
    del headers[HEADER_AUTHORIZATION]

    _refused(_headers_only(hub, headers), RefusalCode.BAD_TOKEN)


class _Held:
    """A load held at ``after_loading_mark`` until the test lets it go."""

    def __init__(self) -> None:
        self.held = threading.Event()
        self.release = threading.Event()
        self.runs = 0

    def hook(self) -> None:
        self.runs += 1
        self.held.set()
        assert self.release.wait(WAIT_SECONDS), "the test never released the load"


def _in_thread(
    results: list[DoneReply | RefusedReply],
    hub: InProcessHub,
    body: bytes,
    counts: dict[str, int],
) -> threading.Thread:
    def _send() -> None:
        results.append(
            upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)
        )

    thread = threading.Thread(target=_send)
    thread.start()
    return thread


def test_a_second_upload_of_the_same_file_waits_and_then_answers_loaded(
    tmp_path: Path, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    held = _Held()
    first: list[DoneReply | RefusedReply] = []
    second: list[DoneReply | RefusedReply] = []
    with InProcessHub(
        tmp_path / "hub",
        seeded=False,
        load_hooks=LoadHooks(after_loading_mark=held.hook),
    ) as hub:
        one = _in_thread(first, hub, body, counts)
        assert held.held.wait(WAIT_SECONDS)
        two = _in_thread(second, hub, body, counts)
        time.sleep(0.3)
        assert second == [], "the second upload must wait for the first"
        held.release.set()
        one.join(WAIT_SECONDS)
        two.join(WAIT_SECONDS)

        assert first == second
        assert isinstance(first[0], DoneReply)
        assert first[0].result == {
            ADOPT_OUTCOME_KEY: ADOPT_OUTCOME_LOADED,
            ADOPT_COUNTS_KEY: counts,
        }
        assert held.runs == 1
        assert _hub_counts(hub) == counts


def test_a_second_upload_still_waiting_when_the_wait_runs_out_is_hub_error(
    tmp_path: Path, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    held = _Held()
    first: list[DoneReply | RefusedReply] = []
    with InProcessHub(
        tmp_path / "hub",
        seeded=False,
        load_hooks=LoadHooks(after_loading_mark=held.hook),
        upload_times=UploadTimes(upload_seconds=0.5),
    ) as hub:
        one = _in_thread(first, hub, body, counts)
        assert held.held.wait(WAIT_SECONDS)

        reply = upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)

        assert "adoption is loading" in _refused(reply, RefusalCode.HUB_ERROR)
        held.release.set()
        one.join(WAIT_SECONDS)
        assert isinstance(first[0], DoneReply)


# --- the body and the load (3.8) -----------------------------------------------


def test_a_good_upload_loads_and_the_hub_holds_the_copys_counts(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy

    reply = upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)

    assert isinstance(reply, DoneReply), reply
    assert reply.result[ADOPT_COUNTS_KEY] == counts
    assert _hub_counts(hub) == counts
    assert _upload_files(hub) == []


def test_the_same_upload_again_is_answered_from_the_header_without_a_body(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)

    again = _headers_only(hub, upload_headers(body, ALPHA_TOKEN, counts))

    assert isinstance(again, DoneReply), again
    assert again.result[ADOPT_COUNTS_KEY] == counts


def test_a_body_cut_partway_leaves_no_file_and_the_store_as_it_was(
    tmp_path: Path,
    copy: tuple[bytes, dict[str, int]],
    caplog: pytest.LogCaptureFixture,
) -> None:
    body, counts = copy
    caplog.set_level(logging.WARNING)
    # A TLS socket closed with no close-notify may not be seen until the idle time
    # runs out (the backstop of D2), so the test shortens it.
    with InProcessHub(
        tmp_path / "hub", seeded=False, upload_times=UploadTimes(idle_seconds=1.0)
    ) as hub:
        with RawUpload(
            hub.address, hub.cert_path, upload_headers(body, ALPHA_TOKEN, counts)
        ) as sender:
            sender.open()
            sender.send(body[: len(body) // 2])
        # The connection is closed before the rest arrived.

        _wait_until(
            lambda: any("stopped" in record.getMessage() for record in caplog.records),
            "the hub to notice the cut",
        )
        _wait_until(lambda: _upload_files(hub) == [], "the partial file to go")
        assert non_empty(_hub_counts(hub)) == {}
        assert len([r for r in caplog.records if "stopped" in r.getMessage()]) == 1


def test_a_stall_past_the_idle_time_stops_the_upload_and_deletes_the_file(
    tmp_path: Path,
    copy: tuple[bytes, dict[str, int]],
    caplog: pytest.LogCaptureFixture,
) -> None:
    body, counts = copy
    caplog.set_level(logging.WARNING)
    with InProcessHub(
        tmp_path / "hub", seeded=False, upload_times=UploadTimes(idle_seconds=0.3)
    ) as hub:
        with RawUpload(
            hub.address, hub.cert_path, upload_headers(body, ALPHA_TOKEN, counts)
        ) as sender:
            sender.open()
            sender.send(body[: len(body) // 2])
            sender.stall(1.0)
            assert sender.reply_or_none() is None

        assert _upload_files(hub) == []
        assert non_empty(_hub_counts(hub)) == {}
        assert any("stopped" in record.getMessage() for record in caplog.records)


def test_a_full_disk_while_writing_is_hub_error_naming_the_path(
    tmp_path: Path, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy

    def _full() -> None:
        raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))

    with InProcessHub(
        tmp_path / "hub",
        seeded=False,
        upload_hooks=UploadHooks(after_chunk=_full),
    ) as hub:
        reply = upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)

        message = _refused(reply, RefusalCode.HUB_ERROR)
        assert os.strerror(errno.ENOSPC) in message
        assert str(hub.rig.layout.adoption_upload) in message
        assert _upload_files(hub) == []
        assert non_empty(_hub_counts(hub)) == {}


def test_a_wrong_sha256_is_copy_damaged_and_the_store_is_untouched(
    hub: InProcessHub, copy: tuple[bytes, dict[str, int]]
) -> None:
    body, counts = copy
    headers = upload_headers(body, ALPHA_TOKEN, counts, sha256="d" * 64)
    with RawUpload(hub.address, hub.cert_path, headers) as sender:
        sender.open()
        sender.send(body)
        reply = sender.reply()

    _refused(reply, RefusalCode.COPY_DAMAGED)
    assert _upload_files(hub) == []
    assert non_empty(_hub_counts(hub)) == {}
    assert hub.rig.rows("SELECT COUNT(*) FROM closed_mark") == [(0,)]
