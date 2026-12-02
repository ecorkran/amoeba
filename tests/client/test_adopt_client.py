"""``client.adopt.upload`` against an in-process hub (slice 264, D2)."""

from __future__ import annotations

import http.client
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from hub.call_support import ALPHA_TOKEN
from hub.in_process_hub import InProcessHub
from hub.upload_support import LoseFirstReply, laptop_copy, sha256_of, zero_counts

from amoeba.client.adopt import after_failed_send, require_loaded, upload
from amoeba.client.client_file import ClientFile
from amoeba.client.errors import HubRefusedError, HubUnreachableError
from amoeba.hub.adoption_load import LoadHooks
from amoeba.hub.upload import UploadHooks
from amoeba.store.adoption import record_counts
from amoeba.wire.protocol import ADOPT_COUNTS_KEY, ADOPT_OUTCOME_KEY, RefusalCode
from amoeba.wire.times import DoorTimes, UploadTimes

#: A retry window long enough for a second attempt, short enough for a test.
RETRYING = DoorTimes(retry_seconds=10.0, retry_pause_seconds=0.05)
#: No retry: the first attempt's failure is the answer.
ONE_ATTEMPT = DoorTimes(retry_seconds=0.0)
#: Bigger than the socket buffers on both ends, so a send blocks until it is read.
LARGE_BYTES = 8 * 1024 * 1024
SLOW_CHUNK_SECONDS = 0.05


def _client(hub: InProcessHub) -> ClientFile:
    return ClientFile(address=hub.address, machine="alpha", token=ALPHA_TOKEN)


def _copy(tmp_path: Path) -> tuple[Path, str, dict[str, int]]:
    body, counts = laptop_copy(tmp_path)
    path = tmp_path / "copy-to-send.sqlite3"
    path.write_bytes(body)
    return path, sha256_of(body), counts


def _large_file(tmp_path: Path) -> tuple[Path, str]:
    body = bytes(LARGE_BYTES)
    path = tmp_path / "large-copy"
    path.write_bytes(body)
    return path, sha256_of(body)


def _hub_counts(hub: InProcessHub) -> dict[str, int]:
    with hub.rig.open_store() as store, store.read() as transaction:
        return record_counts(transaction)


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


def test_a_good_upload_returns_loaded_with_the_counts(
    hub: InProcessHub, tmp_path: Path
) -> None:
    path, sha256, counts = _copy(tmp_path)

    result = upload(
        _client(hub), hub.cert_path, path, sha256, counts, RETRYING, UploadTimes()
    )

    assert result[ADOPT_OUTCOME_KEY] == "loaded"
    assert result[ADOPT_COUNTS_KEY] == counts
    assert _hub_counts(hub) == counts


def test_a_reply_lost_once_is_retried_and_the_load_ran_once(tmp_path: Path) -> None:
    drop = LoseFirstReply()
    path, sha256, counts = _copy(tmp_path)
    with InProcessHub(
        tmp_path / "hub", seeded=False, load_hooks=LoadHooks(before_reply=drop)
    ) as hub:
        result = upload(
            _client(hub), hub.cert_path, path, sha256, counts, RETRYING, UploadTimes()
        )

        assert result[ADOPT_COUNTS_KEY] == counts
        assert _hub_counts(hub) == counts
    # The second attempt was answered from the `adoption` row, not loaded again.
    assert drop.calls == 1


def test_a_hub_that_reads_slowly_ends_the_attempt_and_the_error_names_size_and_time(
    tmp_path: Path,
) -> None:
    path, sha256 = _large_file(tmp_path)
    slow = UploadHooks(after_chunk=lambda: time.sleep(SLOW_CHUNK_SECONDS))
    times = UploadTimes(upload_seconds=0.5)
    with InProcessHub(tmp_path / "hub", seeded=False, upload_hooks=slow) as hub:
        started = time.monotonic()
        with pytest.raises(HubUnreachableError) as unreachable:
            upload(
                _client(hub),
                hub.cert_path,
                path,
                sha256,
                zero_counts(),
                ONE_ATTEMPT,
                times,
            )
        took = time.monotonic() - started

    text = str(unreachable.value)
    assert f"{LARGE_BYTES} bytes" in text
    assert "0.5 s" in text
    assert "--set-aside-local" in text
    # The client ended it by the clock, not by waiting out the whole body.
    assert took < 5.0


def test_a_refusal_raises_with_its_code(hub: InProcessHub, tmp_path: Path) -> None:
    path, _sha256, counts = _copy(tmp_path)

    with pytest.raises(HubRefusedError) as refused:
        upload(
            _client(hub),
            hub.cert_path,
            path,
            "f" * 64,  # not the file's SHA-256
            counts,
            RETRYING,
            UploadTimes(),
        )

    assert refused.value.code is RefusalCode.COPY_DAMAGED
    assert _hub_counts(hub) == zero_counts()


def test_a_bad_token_with_a_large_file_is_a_refusal_not_an_unreachable_hub(
    hub: InProcessHub, tmp_path: Path
) -> None:
    path, sha256 = _large_file(tmp_path)
    stranger = ClientFile(address=hub.address, machine="alpha", token="not-a-token")

    with pytest.raises(HubRefusedError) as refused:
        upload(
            stranger,
            hub.cert_path,
            path,
            sha256,
            zero_counts(),
            ONE_ATTEMPT,
            UploadTimes(),
        )

    assert refused.value.code is RefusalCode.BAD_TOKEN


def test_a_failed_send_on_a_connection_with_no_socket_is_no_reply_not_a_crash() -> None:
    """After a reset the connection may have no socket: an unanswered attempt."""
    connection = http.client.HTTPSConnection("127.0.0.1", 1)
    assert connection.sock is None

    assert after_failed_send(connection, ONE_ATTEMPT) == (None, None)


@pytest.mark.parametrize("result", [{}, {ADOPT_OUTCOME_KEY: "ready"}])
def test_a_reply_that_does_not_say_loaded_stops_adopt_before_the_mark(
    result: dict[str, object],
) -> None:
    with pytest.raises(HubRefusedError) as refused:
        require_loaded(result)

    assert refused.value.code is RefusalCode.HUB_FAULT


class _BareStop:
    """The reply to a stopped upload: a 408 with an empty body and no headers."""

    status = 408

    def read(self) -> bytes:
        return b""

    def getheader(self, name: str) -> str | None:
        return None


def test_a_stopped_upload_found_after_a_failed_send_is_no_reply(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The hub's bare 408 is not the door's envelope: read as no reply, retried."""
    connection = http.client.HTTPSConnection("127.0.0.1", 1)
    monkeypatch.setattr(connection, "getresponse", _BareStop)

    assert after_failed_send(connection, ONE_ATTEMPT) == (None, None)
