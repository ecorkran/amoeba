"""The adoption upload route, ``POST /adopt/store`` (slice 264, D2, D3).

The one call whose body is not JSON. The route checks the headers and the token before
it reads any of the body, takes the one "upload in progress" flag (waiting for an
upload that is in progress, so a retry is not refused by its own first attempt),
answers a repeat from the header's SHA-256, and otherwise receives the body in chunks.
Each chunk's write and hash, and the whole load, run in worker threads through
``anyio.to_thread.run_sync``; the event loop never touches a file or a store.
Receiving the body never holds ``calls._CALL_ORDER`` or a store lock. Every reply is
the call door's envelope and every refusal is one hub log line (260 D16), except the
reply to a stopped upload, which is a bare 408 the client reads as no reply.
"""

from __future__ import annotations

import hashlib
import logging
import os
import threading
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import BinaryIO, Final, Protocol

import anyio
import anyio.to_thread
from starlette.requests import ClientDisconnect, Request
from starlette.responses import Response

from amoeba.hub.adoption import AdoptionPaths, delete_upload
from amoeba.hub.adoption_load import LoadHooks, load, repeated_answer
from amoeba.hub.app import peer_of, response_of
from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.calls import BAD_TOKEN_MESSAGE
from amoeba.hub.upload_headers import Declared, HeaderRefusal, declare
from amoeba.operations.errors import CallRefused
from amoeba.store.machines import machine_for_token, machine_name
from amoeba.store.store import Store
from amoeba.wire.atomic_file import PRIVATE_FILE_MODE
from amoeba.wire.protocol import (
    DONE_STATUS,
    RefusalCode,
    done_reply,
)
from amoeba.wire.times import DOOR_VERSION, UploadTimes

logger = logging.getLogger(__name__)

#: What a stopped upload answers: not the door's envelope, so the client reads it as
#: no reply (260 D6) and retries; the connection is closed behind it.
_STOPPED_STATUS: Final = 408


@dataclass(frozen=True)
class UploadHooks:
    """A seam for tests; production passes none (D8)."""

    #: Called in the worker thread after each chunk is written: a test sleeps here to
    #: make the hub read slowly.
    after_chunk: Callable[[], None] | None = None


class _Hasher(Protocol):
    def update(self, data: bytes, /) -> None: ...


class _Stopped(Exception):  # noqa: N818 - the body stopped; not an error to refuse
    """The body did not arrive: the connection closed short or went idle."""


class UploadHandler:
    """The route's handler; holds the "upload in progress" flag (one in-process
    lock, because one process serves the hub)."""

    def __init__(  # noqa: PLR0913 - the handler's collaborators
        self,
        paths: AdoptionPaths,
        open_store: Callable[[], Store],
        clock: Callable[[], datetime],
        times: UploadTimes = UploadTimes(),  # noqa: B008  frozen, no state to share
        load_hooks: LoadHooks = LoadHooks(),  # noqa: B008
        upload_hooks: UploadHooks = UploadHooks(),  # noqa: B008
        door_version: int = DOOR_VERSION,
    ) -> None:
        self._paths = paths
        self._open_store = open_store
        self._clock = clock
        self._times = times
        self._load_hooks = load_hooks
        self._upload_hooks = upload_hooks
        self._door_version = door_version
        self._flag = threading.Lock()

    async def __call__(self, request: Request) -> Response:
        refuser = Refuser(self._clock, peer_of(request))
        try:
            return await self._serve(request, refuser)
        except Exception as error:  # noqa: BLE001 - the hub's boundary for a request
            return self._reply(refuser.for_exception(error, None))

    def _reply(self, reply: CallReply) -> Response:
        return response_of(reply, self._door_version)

    def _refuse(
        self,
        refuser: Refuser,
        code: RefusalCode,
        message: str,
        machine: str | None = None,
    ) -> Response:
        return self._reply(refuser.refuse(code, message, machine))

    async def _serve(self, request: Request, refuser: Refuser) -> Response:
        declared = declare(request)
        if isinstance(declared, HeaderRefusal):
            return self._refuse(refuser, declared.code, declared.message)
        machine = await anyio.to_thread.run_sync(self._machine, declared.token_hash)
        if machine is None:
            return self._refuse(refuser, RefusalCode.BAD_TOKEN, BAD_TOKEN_MESSAGE)
        if declared.length > self._times.max_bytes:
            return self._refuse(
                refuser,
                RefusalCode.MALFORMED_CALL,
                f"an upload of {declared.length} bytes is more than the hub takes, "
                f"{self._times.max_bytes} bytes",
                machine,
            )
        taken = False
        try:
            # Shielded, so a cancel cannot drop the result of a thread that took the
            # flag: whatever took it is released in the `finally`.
            with anyio.CancelScope(shield=True):
                taken = await anyio.to_thread.run_sync(self._take_flag)
            if not taken:
                return self._refuse(
                    refuser,
                    RefusalCode.HUB_ERROR,
                    "an adoption is loading, and it was still loading after "
                    f"{self._times.upload_seconds} seconds; run `amoeba adopt` again",
                    machine,
                )
            return await self._with_flag(request, declared, refuser, machine)
        finally:
            if taken:
                await self._clean_up_and_release()

    async def _clean_up_and_release(self) -> None:
        """Delete the upload, and release the flag even when the delete raises."""
        try:
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(delete_upload, self._paths.upload_path)
        finally:
            self._flag.release()

    def _machine(self, token_hash: str) -> str | None:
        """The name of the machine holding the token, by a plain read."""
        with self._open_store() as store, store.read() as transaction:
            known = machine_for_token(transaction, token_hash)
            return (
                None if known is None else machine_name(transaction, known.machine_id)
            )

    def _take_flag(self) -> bool:
        return self._flag.acquire(timeout=self._times.upload_seconds)

    def _answer_repeat(self, sha256: str) -> dict[str, object] | None:
        with self._open_store() as store:
            return repeated_answer(store, sha256)

    async def _with_flag(
        self, request: Request, declared: Declared, refuser: Refuser, machine: str
    ) -> Response:
        repeated = await anyio.to_thread.run_sync(self._answer_repeat, declared.sha256)
        if repeated is not None:
            return self._reply(CallReply(DONE_STATUS, done_reply(repeated)))
        try:
            digest = await self._receive(request, declared.length)
        except _Stopped as stopped:
            logger.warning(
                "adoption upload from %s (%s) stopped: %s",
                refuser.peer,
                machine,
                stopped,
            )
            return self._stopped()
        except OSError as error:
            return self._refuse(
                refuser,
                RefusalCode.HUB_ERROR,
                f"the hub cannot write {self._paths.upload_path}: {error}",
                machine,
            )
        if digest != declared.sha256:
            return self._refuse(
                refuser,
                RefusalCode.COPY_DAMAGED,
                f"the copy that arrived has SHA-256 {digest}, and the laptop sent "
                f"{declared.sha256}; run `amoeba adopt` again",
                machine,
            )
        return await self._load(declared, refuser, machine)

    def _stopped(self) -> Response:
        return Response(
            b"",
            status_code=_STOPPED_STATUS,
            headers={"Connection": "close"},
        )

    async def _load(
        self, declared: Declared, refuser: Refuser, machine: str
    ) -> Response:
        try:
            result = await anyio.to_thread.run_sync(
                load,
                self._paths,
                self._open_store,
                self._clock,
                machine,
                declared.sha256,
                declared.counts,
                self._load_hooks,
            )
        except CallRefused as refusal:
            return self._refuse(
                refuser, RefusalCode(refusal.code), refusal.message, machine
            )
        except Exception as error:  # noqa: BLE001 - the hub's boundary for a request
            return self._reply(refuser.for_exception(error, machine))
        return self._reply(CallReply(DONE_STATUS, done_reply(result)))

    def _create(self) -> BinaryIO:
        """The upload file, new and private; left-overs are deleted first."""
        delete_upload(self._paths.upload_path)
        descriptor = os.open(
            self._paths.upload_path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            PRIVATE_FILE_MODE,
        )
        return os.fdopen(descriptor, "wb")

    def _write(self, handle: BinaryIO, hasher: _Hasher, chunk: bytes) -> None:
        handle.write(chunk)
        hasher.update(chunk)
        if self._upload_hooks.after_chunk is not None:
            self._upload_hooks.after_chunk()

    async def _receive(self, request: Request, length: int) -> str:
        """Write the body to the upload file, and return its SHA-256.

        Raises:
            _Stopped: The stream ended before ``length`` bytes, the client went
                away, or no bytes arrived for ``idle_seconds``.
            OSError: The file could not be made or written.
        """
        handle = await anyio.to_thread.run_sync(self._create)
        hasher = hashlib.sha256()
        try:
            await self._copy_body(request, length, handle, hasher)
        finally:
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(handle.close)
        return hasher.hexdigest()

    async def _copy_body(
        self,
        request: Request,
        length: int,
        handle: BinaryIO,
        hasher: _Hasher,
    ) -> None:
        stream = request.stream().__aiter__()
        received = 0
        # The whole body has `upload_seconds`, as the laptop's attempt has (D2).
        with anyio.move_on_after(self._times.upload_seconds) as total:
            while received < length:
                chunk = await self._next_chunk(stream, received, length)
                await anyio.to_thread.run_sync(self._write, handle, hasher, chunk)
                received += len(chunk)
        if total.cancelled_caught:
            raise _Stopped(
                f"the body was not complete after {self._times.upload_seconds} "
                f"seconds: {received} of {length} bytes"
            )

    async def _next_chunk(
        self, stream: AsyncIterator[bytes], received: int, length: int
    ) -> bytes:
        try:
            with anyio.fail_after(self._times.idle_seconds):
                return await anext(stream)
        except TimeoutError as error:
            raise _Stopped(
                f"no body bytes for {self._times.idle_seconds} seconds"
            ) from error
        except StopAsyncIteration as error:
            raise _Stopped(
                f"the body ended after {received} of {length} bytes"
            ) from error
        except ClientDisconnect as error:
            raise _Stopped(
                f"the client closed the connection after {received} of {length} bytes"
            ) from error
