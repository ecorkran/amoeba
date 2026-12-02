"""The client's store upload for ``amoeba adopt`` (slice 264, D2).

``upload`` sends the laptop's copy as the body of ``POST /adopt/store`` in chunks, with
the same token, door-version and client-version headers as a call. One attempt may take
``UploadTimes.upload_seconds`` from its first byte to the reply, so before each chunk
and before reading the reply the socket's wait is set to what is left; a store too slow
to send in that time ends the attempt. With no reply it tries again while
``DoorTimes.retry_seconds`` from the first attempt's start has not run out, as
``client.call.call`` does; the hub answers a repeat of a copy it already loaded from
the SHA-256 header (D3), so a lost reply is safe to retry. An attempt that itself ran
past the retry time is not followed by another: a long upload runs once, and its
failure names the size, the time allowed and the ways on.
"""

from __future__ import annotations

import http.client
import json
import ssl
import time
from collections.abc import Mapping
from pathlib import Path
from typing import BinaryIO, Final

from amoeba.client.call import (
    address_hint,
    certificate_error,
    client_version,
    result_of_reply,
)
from amoeba.client.client_file import ClientFile
from amoeba.client.errors import (
    HubRefusedError,
    HubUnreachableError,
    UploadSourceError,
)
from amoeba.client.trust import pinned_context
from amoeba.wire.address import split_address
from amoeba.wire.protocol import (
    ADOPT_OUTCOME_KEY,
    ADOPT_OUTCOME_LOADED,
    ADOPT_UPLOAD_PATH,
    HEADER_AUTHORIZATION,
    HEADER_CLIENT_VERSION,
    HEADER_DOOR_VERSION,
    HEADER_ROW_COUNTS,
    HEADER_STORE_SHA256,
    RefusalCode,
    Reply,
    parse_reply,
)
from amoeba.wire.times import DOOR_VERSION, DoorTimes, UploadTimes

OCTET_STREAM: Final = "application/octet-stream"
#: Where the ways on are named when the upload could not be finished in time.
WAYS_ON: Final = (
    "a faster connection to the hub, or "
    "`amoeba join <address> --id <machine> --set-aside-local`, "
    "which joins with the hub's records and keeps this store set aside"
)


def _headers(
    client_file: ClientFile, size: int, sha256: str, counts: Mapping[str, int]
) -> dict[str, str]:
    return {
        HEADER_AUTHORIZATION: f"Bearer {client_file.token}",
        HEADER_DOOR_VERSION: str(DOOR_VERSION),
        HEADER_CLIENT_VERSION: client_version(),
        "Content-Type": OCTET_STREAM,
        "Content-Length": str(size),
        HEADER_STORE_SHA256: sha256,
        HEADER_ROW_COUNTS: json.dumps(dict(counts)),
    }


def _read_chunk(handle: BinaryIO, size: int, path: Path) -> bytes:
    try:
        return handle.read(size)
    except OSError as error:
        raise UploadSourceError(f"cannot read the copy at {path}: {error}") from error


def _read_reply(
    connection: http.client.HTTPSConnection,
) -> tuple[Reply | None, str | None]:
    """The reply in the call door's envelope and its door-version header; ``None`` for
    a body that is not one (a stopped upload's 408, a page from something else)."""
    response = connection.getresponse()
    return parse_reply(response.read()), response.getheader(HEADER_DOOR_VERSION)


def after_failed_send(
    connection: http.client.HTTPSConnection, door_times: DoorTimes
) -> tuple[Reply | None, str | None]:
    """A send failed, so the hub may have refused before reading the body and closed
    the connection: read what it said before counting the attempt as unanswered."""
    if connection.sock is not None:
        connection.sock.settimeout(door_times.read_seconds)
    try:
        return _read_reply(connection)
    except (OSError, http.client.HTTPException):
        return None, None


def _send(  # noqa: PLR0913 - the connection, the copy and the times
    connection: http.client.HTTPSConnection,
    handle: BinaryIO,
    path: Path,
    times: UploadTimes,
    door_times: DoorTimes,
) -> tuple[bool, tuple[Reply | None, str | None]]:
    """Send the body. Returns whether it all went, and a reply found on the way when a
    send failed. The wait is set before each chunk to what is left of the time."""
    started = time.monotonic()
    while chunk := _read_chunk(handle, times.chunk_bytes, path):
        left = times.upload_seconds - (time.monotonic() - started)
        if left <= 0 or connection.sock is None:
            return False, (None, None)
        connection.sock.settimeout(left)
        try:
            connection.send(chunk)
        except TimeoutError:
            return False, (None, None)
        except OSError:
            return False, after_failed_send(connection, door_times)
    left = times.upload_seconds - (time.monotonic() - started)
    if left <= 0 or connection.sock is None:
        return False, (None, None)
    connection.sock.settimeout(left)
    return True, (None, None)


def _attempt(  # noqa: PLR0913 - one attempt's pieces
    address: str,
    context: ssl.SSLContext,
    headers: Mapping[str, str],
    handle: BinaryIO,
    path: Path,
    times: UploadTimes,
    door_times: DoorTimes,
) -> tuple[Reply | None, str | None]:
    """One attempt; the reply and its door-version header, or ``None`` for no reply.

    Raises:
        ssl.SSLCertVerificationError: The hub did not present the saved certificate.
        UploadSourceError: The copy cannot be read.
        OSError, http.client.HTTPException: No reply.
    """
    host, port = split_address(address)
    connection = http.client.HTTPSConnection(
        host, port, context=context, timeout=door_times.connect_seconds
    )
    try:
        connection.connect()
        connection.putrequest("POST", ADOPT_UPLOAD_PATH, skip_accept_encoding=True)
        for name, value in headers.items():
            connection.putheader(name, value)
        connection.endheaders()
        handle.seek(0)
        sent, found = _send(connection, handle, path, times, door_times)
        if not sent:
            return found
        return _read_reply(connection)
    finally:
        connection.close()


def require_loaded(result: dict[str, object]) -> dict[str, object]:
    """The result, once it says the hub loaded the copy: the laptop closes its store
    on this reply, so any other answer stops adopt before the mark."""
    outcome = result.get(ADOPT_OUTCOME_KEY)
    if outcome != ADOPT_OUTCOME_LOADED:
        raise HubRefusedError(
            f"the hub's reply to the upload did not say it loaded the copy: "
            f"{ADOPT_OUTCOME_KEY} is {outcome!r}",
            RefusalCode.HUB_FAULT,
        )
    return result


def _unreachable(
    client_file: ClientFile, size: int, times: UploadTimes, tried_seconds: float
) -> HubUnreachableError:
    return HubUnreachableError(
        f"no reply from the hub at {client_file.address} after {tried_seconds:.0f} s "
        f"to the upload of {size} bytes, for which {times.upload_seconds:g} s are "
        f"allowed. The ways on: {WAYS_ON}. {address_hint(client_file.address)}"
    )


def upload(  # noqa: PLR0913 - the file, the certificate, the copy, its proof and the times
    client_file: ClientFile,
    cert_path: Path,
    copy_path: Path,
    sha256: str,
    counts: Mapping[str, int],
    door_times: DoorTimes,
    upload_times: UploadTimes,
) -> dict[str, object]:
    """Send the copy and return the hub's result document (``loaded`` and the counts).

    Raises:
        HubCertificateError: The hub did not present the saved certificate; never
            retried.
        HubRefusedError: The hub refused (``copy_damaged``, ``bad_token``, ...), or
            speaks another door version.
        HubUnreachableError: No reply within the retry time, or the upload did not
            finish in ``upload_seconds``; names the size, the time and the ways on.
        UploadSourceError: The copy cannot be read.
    """
    context = pinned_context(cert_path)
    try:
        size = copy_path.stat().st_size
        handle = copy_path.open("rb")
    except OSError as error:
        raise UploadSourceError(
            f"cannot read the copy at {copy_path}: {error}"
        ) from error
    headers = _headers(client_file, size, sha256, counts)
    started = time.monotonic()
    with handle:
        while True:
            try:
                reply, version_header = _attempt(
                    client_file.address,
                    context,
                    headers,
                    handle,
                    copy_path,
                    upload_times,
                    door_times,
                )
            except ssl.SSLCertVerificationError as error:
                # An OSError subclass, so caught first: never "no reply", never retried.
                raise certificate_error(
                    client_file.address, client_file.machine
                ) from error
            except (OSError, http.client.HTTPException):
                reply, version_header = None, None
            if reply is not None:
                return require_loaded(
                    result_of_reply(
                        client_file.address, client_file.machine, reply, version_header
                    )
                )
            elapsed = time.monotonic() - started
            if elapsed + door_times.retry_pause_seconds >= door_times.retry_seconds:
                raise _unreachable(client_file, size, upload_times, elapsed)
            time.sleep(door_times.retry_pause_seconds)
