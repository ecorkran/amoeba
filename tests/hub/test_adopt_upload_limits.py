"""The adoption upload's hub-side limits and its flag (slice 264, D2)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pytest

from amoeba.hub import upload as upload_module
from amoeba.hub.adoption_load import LoadHooks
from amoeba.store.adoption import non_empty, record_counts
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from amoeba.wire.times import UploadTimes
from hub.call_support import ALPHA_TOKEN
from hub.in_process_hub import InProcessHub
from hub.upload_support import RawUpload, laptop_copy, upload_headers, upload_whole


def _hub_counts(hub: InProcessHub) -> dict[str, int]:
    with hub.rig.open_store() as store, store.read() as transaction:
        return record_counts(transaction)


def _upload_files(hub: InProcessHub) -> list[Path]:
    return sorted(hub.rig.layout.state_home.glob("adoption-upload*"))


def test_a_declared_length_over_the_hubs_maximum_is_refused_before_the_body(
    tmp_path: Path,
) -> None:
    body, counts = laptop_copy(tmp_path)
    limit = len(body) - 1
    with InProcessHub(
        tmp_path / "hub", seeded=False, upload_times=UploadTimes(max_bytes=limit)
    ) as hub:
        with RawUpload(
            hub.address, hub.cert_path, upload_headers(body, ALPHA_TOKEN, counts)
        ) as sender:
            sender.open()
            reply = sender.reply()

        assert isinstance(reply, RefusedReply), reply
        assert reply.code is RefusalCode.MALFORMED_CALL
        assert f"{len(body)} bytes" in reply.message
        assert f"{limit} bytes" in reply.message
        assert _upload_files(hub) == []


def test_a_body_that_trickles_past_the_total_time_is_stopped_and_deleted(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    body, counts = laptop_copy(tmp_path)
    caplog.set_level(logging.WARNING)
    # Bytes keep arriving inside the idle time, so only the total time can stop it.
    times = UploadTimes(upload_seconds=0.6, idle_seconds=30.0)
    with InProcessHub(tmp_path / "hub", seeded=False, upload_times=times) as hub:
        with RawUpload(
            hub.address, hub.cert_path, upload_headers(body, ALPHA_TOKEN, counts)
        ) as sender:
            sender.open()
            try:
                for _ in range(10):
                    sender.send(body[:512])
                    sender.stall(0.2)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the hub closed the connection: that is the stop being tested

        assert _upload_files(hub) == []
        assert non_empty(_hub_counts(hub)) == {}
        assert any(
            "was not complete after" in record.getMessage() for record in caplog.records
        )


def test_the_flag_is_released_when_deleting_the_upload_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    body, counts = laptop_copy(tmp_path)
    real_delete = upload_module.delete_upload
    calls: list[Path] = []

    def _fails_the_clean_up_once(path: Path) -> None:
        calls.append(path)
        # Each upload deletes left-overs when it creates its file (call 1), then
        # again when it ends (call 2): the second call is the clean-up.
        if len(calls) == 2:
            raise PermissionError("the state disk refused the unlink")
        real_delete(path)

    monkeypatch.setattr(upload_module, "delete_upload", _fails_the_clean_up_once)
    # A short wait for the flag: a leaked flag would fail the second upload with it.
    times = UploadTimes(upload_seconds=2.0)
    with InProcessHub(tmp_path / "hub", seeded=False, upload_times=times) as hub:
        headers: dict[str, str] = upload_headers(body, ALPHA_TOKEN, counts)
        first = _send_whole(hub, body, headers)
        monkeypatch.setattr(upload_module, "delete_upload", real_delete)
        for leftover in _upload_files(hub):
            leftover.unlink()
        again = _send_whole(hub, body, headers)

        assert isinstance(first, (DoneReply, RefusedReply))
        # Not "still loading": the second upload took the flag the first released
        # (it is answered as a repeat of the copy the first loaded).
        assert isinstance(again, DoneReply), again


def _send_whole(hub: InProcessHub, body: bytes, headers: dict[str, Any]) -> object:
    with RawUpload(hub.address, hub.cert_path, headers) as sender:
        sender.open()
        sender.send(body)
        return sender.reply_or_none()


def test_a_fault_in_the_load_is_hub_fault_with_a_traceback_in_the_hub_log(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    def _break() -> None:
        raise RuntimeError("the load broke")

    body, counts = laptop_copy(tmp_path)
    with InProcessHub(
        tmp_path / "hub",
        seeded=False,
        load_hooks=LoadHooks(before_copy=_break),
    ) as hub:
        with caplog.at_level(logging.ERROR):
            reply = upload_whole(hub.address, hub.cert_path, body, ALPHA_TOKEN, counts)

        assert isinstance(reply, RefusedReply), reply
        assert reply.code is RefusalCode.HUB_FAULT
        raised = [
            record.exc_info[1]
            for record in caplog.records
            if record.exc_info is not None and record.exc_info[1] is not None
        ]
        assert any("the load broke" in str(error) for error in raised)
        assert non_empty(_hub_counts(hub)) == {}
