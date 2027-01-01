"""The load: the hub's store replaced whole by the laptop's copy (slice 264, D3).

``load`` runs steps 2 to 7 on an upload that has been received and whose SHA-256 the
route has checked. The hub's store is replaced in one SQLite backup call, after the
upload has been prepared on its own file, so a damaged copy never touches the hub's
store. Between the read of step 3 and the copy of step 6 the hub's store holds the
``loading`` closed mark, so no write can be lost to the copy.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime

from amoeba.hub.adoption import AdoptionPaths, not_empty_message
from amoeba.operations.errors import CallRefused
from amoeba.store import sql, sql_machines
from amoeba.store.adoption import (
    DELETE_COPY_RUNTIME,
    INSERT_ADOPTION,
    INSERT_HUB_MACHINE,
    RENAME_CASE_MACHINE,
    RENAME_LOCAL_MACHINE,
    RENAME_MANDATE_MACHINE,
    RENAME_MESSAGE_MACHINE,
    RENAME_SAID_MACHINE,
    HubMachine,
    non_empty,
    read_adoption,
    read_hub_machines,
    record_counts,
)
from amoeba.store.errors import StoreError
from amoeba.store.machines import LOCAL_MACHINE_NAME, write_closed_mark
from amoeba.store.relocate import open_read_only
from amoeba.store.row_values import encode_timestamp
from amoeba.store.set_aside import clear_loading_mark
from amoeba.store.store import BUSY_TIMEOUT_SECONDS, Store, Transaction
from amoeba.store.user_message_ends import close_undelivered
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.protocol import (
    ADOPT_COUNTS_KEY,
    ADOPT_OUTCOME_KEY,
    ADOPT_OUTCOME_LOADED,
    RefusalCode,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LoadHooks:
    """Seams for tests; production passes none (D8)."""

    #: Called once the `loading` mark is committed, before the upload is prepared.
    after_loading_mark: Callable[[], None] | None = None
    #: Called once the prepared upload has passed its count check, before the copy.
    before_copy: Callable[[], None] | None = None
    #: Called once the copy has landed, before the reply: a test loses the reply here.
    before_reply: Callable[[], None] | None = None


def _loaded(counts: dict[str, int]) -> dict[str, object]:
    return {ADOPT_OUTCOME_KEY: ADOPT_OUTCOME_LOADED, ADOPT_COUNTS_KEY: counts}


def repeated_answer(store: Store, sha256: str) -> dict[str, object] | None:
    """Step 2: the answer for a copy the hub already loaded, or ``None``."""
    with store.read() as transaction:
        adoption = read_adoption(transaction)
    if adoption is not None and adoption.loaded_sha256 == sha256:
        return _loaded(adoption.counts)
    return None


def _begin_loading(
    store: Store, paths: AdoptionPaths, clock: Callable[[], datetime], machine: str
) -> tuple[HubMachine, list[HubMachine]]:
    """Step 3: refuse a hub with records, read its machines, set the `loading` mark.

    Returns the calling machine's row and every machine of the hub.
    """
    with store.write() as transaction:
        held = non_empty(record_counts(transaction))
        if held:
            raise CallRefused(RefusalCode.HUB_NOT_EMPTY, not_empty_message(held))
        machines = read_hub_machines(transaction)
        # Before the mark: a machine removed during the upload must not leave a
        # `loading` mark that nothing clears until a restart.
        calling = _calling(machines, machine)
        write_closed_mark(
            transaction, str(paths.store_path), clock(), ClosedMarkReason.LOADING
        )
    return calling, machines


def _calling(machines: list[HubMachine], name: str) -> HubMachine:
    for row in machines:
        if row.name == name:
            return row
    raise CallRefused(
        RefusalCode.HUB_ERROR,
        f"the hub holds no machine named {name}, so its copy cannot be loaded",
    )


def _prepare(
    upload: Transaction,
    calling: HubMachine,
    machines: list[HubMachine],
    *,
    sha256: str,
    now: datetime,
    counts: dict[str, int],
) -> None:
    """Step 4, in the caller's transaction on the upload file."""
    owners = upload.execute(sql_machines.SELECT_OWNER_IDS).fetchall()
    if len(owners) != 1:
        raise CallRefused(
            RefusalCode.COPY_DAMAGED,
            f"the copy holds {len(owners)} owners and must hold exactly one",
        )
    for statement in DELETE_COPY_RUNTIME:
        upload.execute(statement)
    # The laptop's sessions are not carried, so none of them will read a message.
    close_undelivered(upload, now)
    renamed = upload.execute(
        RENAME_LOCAL_MACHINE,
        (calling.name, *calling.values, LOCAL_MACHINE_NAME),
    )
    if renamed.rowcount != 1:
        raise CallRefused(
            RefusalCode.COPY_DAMAGED,
            f"the copy holds no machine named {LOCAL_MACHINE_NAME}",
        )
    # These hold the machine's name, so the rename reaches them too.
    for rename in (
        RENAME_SAID_MACHINE,
        RENAME_MESSAGE_MACHINE,
        RENAME_CASE_MACHINE,
        RENAME_MANDATE_MACHINE,
    ):
        upload.execute(rename, (calling.name, LOCAL_MACHINE_NAME))
    for other in machines:
        if other.name != calling.name:
            upload.execute(
                INSERT_HUB_MACHINE, (other.name, int(owners[0][0]), *other.values)
            )
    upload.execute(INSERT_ADOPTION, (sha256, encode_timestamp(now), json.dumps(counts)))


def _differences(held: dict[str, int], given: dict[str, int]) -> str:
    return ", ".join(
        f"{name}: the copy holds {held[name]}, the header says {given.get(name)}"
        for name in held
        if held[name] != given.get(name)
    )


def _prepare_upload(
    paths: AdoptionPaths,
    calling: HubMachine,
    machines: list[HubMachine],
    *,
    sha256: str,
    now: datetime,
    counts: dict[str, int],
) -> None:
    """Steps 4 and 5 on the upload file; a copy that is not a store, or whose counts
    differ from the header's, is ``copy_damaged`` and the hub's store is untouched."""
    try:
        with closing(sqlite3.connect(paths.upload_path, isolation_level=None)) as raw:
            upload = Transaction(
                raw, path=paths.upload_path, busy_timeout_seconds=BUSY_TIMEOUT_SECONDS
            )
            upload.execute(sql.BEGIN_IMMEDIATE)
            _prepare(
                upload,
                calling,
                machines,
                sha256=sha256,
                now=now,
                counts=counts,
            )
            held = record_counts(upload)
            upload.execute(sql.COMMIT)
    except StoreError as error:
        logger.exception("cannot prepare the upload at %s", paths.upload_path)
        raise CallRefused(
            RefusalCode.COPY_DAMAGED, f"the copy cannot be prepared: {error}"
        ) from error
    if held != counts:
        raise CallRefused(
            RefusalCode.COPY_DAMAGED,
            f"the copy's record counts differ from the header's: "
            f"{_differences(held, counts)}",
        )


def _copy_into_hub(paths: AdoptionPaths) -> None:
    """Step 6: the upload becomes the hub's store in one backup call. The store is
    opened ``mode=rw``, so it is never created (260 D12)."""
    try:
        with (
            closing(open_read_only(paths.upload_path)) as source,
            closing(
                sqlite3.connect(
                    f"{paths.store_path.absolute().as_uri()}?mode=rw",
                    uri=True,
                    timeout=BUSY_TIMEOUT_SECONDS,
                )
            ) as target,
        ):
            source.backup(target)
    except sqlite3.Error as error:
        logger.exception("cannot copy the upload into %s", paths.store_path)
        raise CallRefused(
            RefusalCode.HUB_ERROR,
            f"the hub cannot write its store at {paths.store_path}: {error}",
        ) from error


def load(
    paths: AdoptionPaths,
    open_store: Callable[[], Store],
    clock: Callable[[], datetime],
    machine: str,
    sha256: str,
    counts: dict[str, int],
    hooks: LoadHooks = LoadHooks(),  # noqa: B008  frozen, no state to share
) -> dict[str, object]:
    """Steps 2 to 7 of the load for the upload at ``paths.upload_path``.

    Raises:
        CallRefused: ``hub_not_empty``, ``copy_damaged``, or ``hub_error``.
        LocalStoreClosedError: Another load holds the `loading` mark.
    """
    with open_store() as store:
        repeated = repeated_answer(store, sha256)
        if repeated is not None:
            return repeated
        calling, machines = _begin_loading(store, paths, clock, machine)
    copied = False
    try:
        if hooks.after_loading_mark is not None:
            hooks.after_loading_mark()
        _prepare_upload(
            paths,
            calling,
            machines,
            sha256=sha256,
            now=clock(),
            counts=counts,
        )
        if hooks.before_copy is not None:
            hooks.before_copy()
        _copy_into_hub(paths)
        copied = True
        if hooks.before_reply is not None:
            hooks.before_reply()
        return _loaded(counts)
    finally:
        # The copy carries no mark, so a landed copy has already ended the loading
        # mark. Any earlier stop leaves it, and it is cleared on a plain connection,
        # because a store write is refused by the mark it clears.
        if not copied:
            clear_loading_mark(paths.store_path)
