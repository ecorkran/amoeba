"""A raw sender for the adoption upload route (slice 264, D2, D8).

The real client (``client/adopt.py``) always sends a whole, well-formed upload. The
route tests need what it never sends: a header left out or wrong, a body cut partway,
a stall, a length that is not the body's. This sender speaks the route's wire over
the pinned TLS context (``client.trust.pinned_context``) with ``http.client`` and
sends each piece when the test says so.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import sqlite3
import time
from collections.abc import Mapping
from contextlib import closing
from pathlib import Path

from store.seed_all import seed_every_table
from store_open import open_local_store

from amoeba.client.trust import pinned_context
from amoeba.store.adoption import RECORD_TABLES, record_counts
from amoeba.store.relocate import backup_store
from amoeba.wire.address import split_address
from amoeba.wire.protocol import (
    ADOPT_UPLOAD_PATH,
    HEADER_AUTHORIZATION,
    HEADER_ROW_COUNTS,
    HEADER_STORE_SHA256,
    DoneReply,
    RefusedReply,
    parse_reply,
)

CONTENT_LENGTH = "Content-Length"
CONNECT_SECONDS = 5.0
#: How long a test waits for the hub's reply before failing.
REPLY_SECONDS = 30.0


class LostReply(BaseException):  # noqa: N818 - a test's own stop, not an error
    """Raised from ``LoadHooks.before_reply``. The route turns an ``Exception`` into a
    ``hub_fault`` reply, so a ``BaseException`` is what gets out of it: uvicorn answers
    a plain 500, which the client reads as no reply (260 D6): a lost reply."""


class LoseFirstReply:
    """A ``before_reply`` hook that loses the first reply and none after it."""

    def __init__(self) -> None:
        self.calls = 0

    def __call__(self) -> None:
        self.calls += 1
        if self.calls == 1:
            raise LostReply


def laptop_copy(directory: Path) -> tuple[bytes, dict[str, int]]:
    """The bytes of a seeded laptop store as a client would upload them, and its record
    counts. The laptop store is made under ``directory``."""
    laptop = directory / "laptop" / "amoeba.sqlite3"
    with open_local_store(laptop) as store:
        seed_every_table(store)
        with store.read() as transaction:
            counts = record_counts(transaction)
    copy = directory / "laptop" / "copy.sqlite3"
    backup_store(laptop, copy)
    # A laptop store has no `adoption` row; the seed wrote one for the other tests.
    with closing(sqlite3.connect(copy, isolation_level=None)) as raw:
        raw.execute("DELETE FROM adoption")
    return copy.read_bytes(), counts


def sha256_of(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def zero_counts() -> dict[str, int]:
    """A counts header value with every record table at zero."""
    return dict.fromkeys(RECORD_TABLES, 0)


def upload_headers(
    body: bytes,
    token: str,
    counts: Mapping[str, int],
    *,
    sha256: str | None = None,
    length: int | None = None,
) -> dict[str, str]:
    """The headers of a good upload of ``body``. ``sha256`` and ``length`` stand in
    for the body's own, to send a wrong one; a test deletes a key to leave it out."""
    return {
        CONTENT_LENGTH: str(len(body) if length is None else length),
        HEADER_AUTHORIZATION: f"Bearer {token}",
        HEADER_STORE_SHA256: sha256_of(body) if sha256 is None else sha256,
        HEADER_ROW_COUNTS: json.dumps(dict(counts)),
    }


class RawUpload:
    """One connection to the route; the test drives it a step at a time."""

    def __init__(self, address: str, cert_path: Path, headers: Mapping[str, str]):
        host, port = split_address(address)
        self._connection = http.client.HTTPSConnection(
            host, port, context=pinned_context(cert_path), timeout=REPLY_SECONDS
        )
        self._headers = dict(headers)

    def open(self) -> RawUpload:
        """Connect and send the request line and the headers, and no body."""
        self._connection.connect()
        self._connection.putrequest(
            "POST", ADOPT_UPLOAD_PATH, skip_accept_encoding=True
        )
        for name, value in self._headers.items():
            self._connection.putheader(name, value)
        self._connection.endheaders()
        return self

    def send(self, data: bytes) -> None:
        """Send body bytes as they are, with no framing."""
        self._connection.send(data)

    def send_chunks(self, body: bytes, chunk_bytes: int, pause_seconds: float) -> None:
        """Send ``body`` in pieces, pausing after each: a trickling upload."""
        for start in range(0, len(body), chunk_bytes):
            self.send(body[start : start + chunk_bytes])
            time.sleep(pause_seconds)

    def stall(self, seconds: float) -> None:
        """Send nothing for ``seconds``: a body that stops arriving."""
        time.sleep(seconds)

    def reply(self) -> DoneReply | RefusedReply:
        """The hub's reply in the call door's envelope. Raises ``http.client``'s
        errors, or ``OSError``, when the hub closed the connection with no reply."""
        response = self._connection.getresponse()
        parsed = parse_reply(response.read())
        assert parsed is not None, "the route's reply is not the call door's envelope"
        return parsed

    def reply_or_none(self) -> DoneReply | RefusedReply | None:
        """The hub's reply, or ``None`` when what came back is not the call door's
        envelope: a stopped upload, which the client reads as no reply (260 D6)."""
        response = self._connection.getresponse()
        return parse_reply(response.read())

    def close(self) -> None:
        """Close the connection, whatever has been sent."""
        self._connection.close()

    def __enter__(self) -> RawUpload:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


def upload_whole(
    address: str, cert_path: Path, body: bytes, token: str, counts: Mapping[str, int]
) -> DoneReply | RefusedReply:
    """A good upload: headers, the whole body, and the reply."""
    with RawUpload(address, cert_path, upload_headers(body, token, counts)) as sender:
        sender.open()
        sender.send(body)
        return sender.reply()
