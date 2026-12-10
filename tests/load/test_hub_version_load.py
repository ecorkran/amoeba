"""Many version asks at once against a hub that never answers (slice 265, D4, D8)."""

from __future__ import annotations

import socket
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.client.hub_version import HubVersionFailed, hub_version
from amoeba.hub.certificate import make_certificate
from amoeba.wire.times import DoorTimes

CALLS = 32
LOOPBACK = "127.0.0.1"
SHORT = DoorTimes(connect_seconds=0.5, read_seconds=0.5, retry_seconds=0.0)
#: Room for thread start-up and TLS set-up on a busy CI machine.
MARGIN_SECONDS = 2.0
ACCEPT_POLL_SECONDS = 0.05


@pytest.fixture
def silent_address() -> Iterator[str]:
    """A listener that accepts every connection and never sends a byte."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind((LOOPBACK, 0))
    listener.listen(CALLS)
    listener.settimeout(ACCEPT_POLL_SECONDS)
    accepted: list[socket.socket] = []
    stop = threading.Event()

    def accept() -> None:
        while not stop.is_set():
            try:
                connection, _peer = listener.accept()
            except TimeoutError:
                continue
            accepted.append(connection)

    thread = threading.Thread(target=accept, daemon=True)
    thread.start()
    try:
        yield f"{LOOPBACK}:{listener.getsockname()[1]}"
    finally:
        stop.set()
        thread.join(5)
        for connection in accepted:
            connection.close()
        listener.close()


def test_each_ask_returns_inside_its_connect_and_read_time(
    silent_address: str, tmp_path: Path
) -> None:
    client_path = tmp_path / "client.yaml"
    cert_path = tmp_path / "pinned.pem"
    make_certificate(cert_path, tmp_path / "key.pem")
    write_client_file(
        client_path,
        ClientFile(address=silent_address, machine="alpha", token="token"),
    )

    def timed(_number: int) -> tuple[object, float]:
        started = time.monotonic()
        outcome = hub_version(client_path, cert_path, SHORT)
        return outcome, time.monotonic() - started

    with ThreadPoolExecutor(max_workers=CALLS) as pool:
        results = list(pool.map(timed, range(CALLS)))

    bound = SHORT.connect_seconds + SHORT.read_seconds + MARGIN_SECONDS
    for outcome, seconds in results:
        assert isinstance(outcome, HubVersionFailed)
        assert seconds < bound
