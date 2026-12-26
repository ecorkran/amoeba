"""The store: open (creating and migrating), then short transactions (slice 222, D2).

Writers are short-lived processes and rely on SQLite's busy timeout. There is no
lock file or pid file; a missing store is created. The one exception to writing is
``Store.open_for_reading``: a connection whose statements cannot write, which never
creates, migrates or switches the journal mode (slice 380, D4).
"""

from __future__ import annotations

import logging
import sqlite3
import time
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from pathlib import Path
from types import TracebackType
from typing import Final, Self

from amoeba.store import sql, sql_machines, sql_scope
from amoeba.store.callers import ActingMachine, ActingOwner
from amoeba.store.errors import (
    LocalStoreClosedError,
    NoActingMachineError,
    StoreError,
    StorePermissionError,
    StoreSchemaError,
    store_error_for,
)
from amoeba.store.migrations import (
    EXPECTED_SCHEMA_VERSION,
    migrate,
    read_schema_version,
)
from amoeba.store.vocabulary import ClosedMarkReason

logger = logging.getLogger(__name__)

#: How long a connection waits on another writer's lock before ``StoreBusyError``.
BUSY_TIMEOUT_SECONDS: Final = 5.0
#: The pause between tries of the WAL switch of a new store.
WAL_RETRY_SECONDS: Final = 0.01


def _enable_wal(connection: sqlite3.Connection, timeout_seconds: float) -> None:
    """Switch the file to WAL, retrying while another connection is mid-switch.

    On a new file this fails at once with SQLITE_BUSY, the busy handler not being
    consulted, when a second connection is switching or migrating it; two sessions
    starting together on a first run hit it. After ``timeout_seconds`` the error is
    raised as it was, and the caller reports ``StoreBusyError``.
    """
    deadline = time.monotonic() + timeout_seconds
    while True:
        try:
            connection.execute(sql.PRAGMA_JOURNAL_MODE_WAL)
        except sqlite3.OperationalError as error:
            if error.sqlite_errorcode != sqlite3.SQLITE_BUSY:
                raise
            if time.monotonic() >= deadline:
                raise
            time.sleep(WAL_RETRY_SECONDS)
        else:
            return


class Transaction:
    """One open transaction; store functions take it and run statements through it."""

    def __init__(
        self,
        connection: sqlite3.Connection,
        *,
        path: Path,
        busy_timeout_seconds: float,
        caller: ActingMachine | ActingOwner | None = None,
    ) -> None:
        self._connection = connection
        self._path = path
        self._busy_timeout_seconds = busy_timeout_seconds
        self._caller = caller

    @property
    def caller(self) -> ActingMachine | ActingOwner | None:
        """Who is calling: a machine, the owner with no machine, or no one set.
        It never raises, so a read can branch on it (380 D5)."""
        return self._caller

    def acting(self, table: str) -> ActingMachine:
        """The store's acting machine, for an insert into ``table``.

        Raises:
            NoActingMachineError: No acting machine is set, or the caller is the
                owner with no machine; there is no default.
        """
        if isinstance(self._caller, ActingOwner):
            raise NoActingMachineError(
                f"the store at {self._path} is used as the owner, who has no "
                f"machine, so the insert into {table} cannot say whose it is"
            )
        if self._caller is None:
            raise NoActingMachineError(
                f"the store at {self._path} has no acting machine set, so the "
                f"insert into {table} cannot say whose it is"
            )
        return self._caller

    def owner_for(self, table: str) -> int:
        """The owner of an insert into ``table`` that needs no machine (383 D5).

        Raises:
            NoActingMachineError: No caller is set; there is no default.
        """
        if self._caller is None:
            raise NoActingMachineError(
                f"the store at {self._path} has no acting machine or owner set, so "
                f"the insert into {table} cannot say whose it is"
            )
        return self._caller.owner_id

    def execute(
        self, statement: str, parameters: Sequence[object] = ()
    ) -> sqlite3.Cursor:
        """Run one statement; a sqlite3 failure becomes its typed ``StoreError``."""
        try:
            return self._connection.execute(statement, tuple(parameters))
        except sqlite3.Error as error:
            logger.exception("store statement failed")
            raise store_error_for(
                error,
                path=self._path,
                busy_timeout_seconds=self._busy_timeout_seconds,
            ) from error


class Store:
    """An open store. Build with :meth:`open`."""

    def __init__(
        self,
        connection: sqlite3.Connection,
        *,
        path: Path,
        busy_timeout_seconds: float,
    ) -> None:
        self._connection = connection
        self.path = path
        self._busy_timeout_seconds = busy_timeout_seconds
        self._caller: ActingMachine | ActingOwner | None = None
        self._in_call_scope = False

    def act_as(self, machine: ActingMachine) -> None:
        """Make ``machine`` the owner and machine of every record this store inserts."""
        self._caller = machine

    def act_as_owner(self, owner_id: int) -> None:
        """Make the owner, with no machine, the caller (380 D5): for reads, and for
        the page's writes, whose inserts need only an owner (383 D5)."""
        self._caller = ActingOwner(owner_id=owner_id)

    @classmethod
    def open(
        cls, path: Path, *, busy_timeout_seconds: float = BUSY_TIMEOUT_SECONDS
    ) -> Self:
        """Create the parent directory and store if missing, and migrate.

        Raises:
            StorePermissionError: The directory or file cannot be created or used.
            StoreCorruptError: The file is not a SQLite database.
            StoreBusyError: Another writer held the lock past the timeout.
            StoreSchemaError: The store is stamped newer than this code.
        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            logger.exception("cannot create store directory %s", path.parent)
            raise StorePermissionError(
                f"cannot create store directory {path.parent}: {error}"
            ) from error
        try:
            connection = sqlite3.connect(
                path, timeout=busy_timeout_seconds, isolation_level=None
            )
        except sqlite3.Error as error:
            logger.exception("cannot open store at %s", path)
            raise store_error_for(
                error, path=path, busy_timeout_seconds=busy_timeout_seconds
            ) from error
        try:
            _enable_wal(connection, busy_timeout_seconds)
            connection.execute(sql.PRAGMA_FOREIGN_KEYS_ON)
            migrate(connection)
        except StoreError:
            logger.exception("cannot open store at %s", path)
            connection.close()
            raise
        except sqlite3.Error as error:
            logger.exception("cannot open store at %s", path)
            connection.close()
            raise store_error_for(
                error, path=path, busy_timeout_seconds=busy_timeout_seconds
            ) from error
        return cls(connection, path=path, busy_timeout_seconds=busy_timeout_seconds)

    @classmethod
    def open_for_reading(
        cls, path: Path, *, busy_timeout_seconds: float = BUSY_TIMEOUT_SECONDS
    ) -> Self:
        """Open an existing store on a connection whose statements cannot write.

        ``mode=rw`` with ``query_only`` and not ``mode=ro``: a ``mode=ro`` reader that
        closes last leaves the write-ahead log beside the store, and ``query_only``
        folds it in (380 D4). Never creates, migrates or sets the journal mode.

        Raises:
            StorePermissionError: There is no file at ``path``, or it cannot be used.
            StoreCorruptError: The file is not a SQLite database.
            StoreBusyError: Another writer held the lock past the timeout.
            StoreSchemaError: The store's schema is not the one this code expects.
        """
        uri = f"{path.absolute().as_uri()}{sql.READING_URI_QUERY}"
        try:
            connection = sqlite3.connect(
                uri, uri=True, timeout=busy_timeout_seconds, isolation_level=None
            )
        except sqlite3.Error as error:
            logger.exception("cannot open store at %s for reading", path)
            raise store_error_for(
                error, path=path, busy_timeout_seconds=busy_timeout_seconds
            ) from error
        try:
            connection.execute(sql.PRAGMA_QUERY_ONLY_ON)
            connection.execute(sql.PRAGMA_FOREIGN_KEYS_ON)
            version = read_schema_version(connection)
            if version != EXPECTED_SCHEMA_VERSION:
                raise StoreSchemaError(
                    f"the store at {path} is at schema {version} and this amoeba "
                    f"reads {EXPECTED_SCHEMA_VERSION}, so it cannot be read here"
                )
        except StoreError:
            logger.exception("cannot read the store at %s", path)
            connection.close()
            raise
        except sqlite3.Error as error:
            logger.exception("cannot read the store at %s", path)
            connection.close()
            raise store_error_for(
                error, path=path, busy_timeout_seconds=busy_timeout_seconds
            ) from error
        return cls(connection, path=path, busy_timeout_seconds=busy_timeout_seconds)

    @contextmanager
    def write(self) -> Generator[Transaction, None, None]:
        """A write transaction holding the lock from its start; commits on exit,
        rolls back if the block raises. Inside :meth:`call_scope` it is a savepoint.

        Raises:
            LocalStoreClosedError: The store was set aside for a hub (D4).
        """
        if self._in_call_scope:
            with self._savepoint() as transaction:
                yield transaction
            return
        with self._transaction(sql.BEGIN_IMMEDIATE, check_closed=True) as transaction:
            yield transaction

    @contextmanager
    def read(self) -> Generator[Transaction, None, None]:
        """A read transaction: one consistent view; commits on exit. Inside
        :meth:`call_scope` it is a savepoint."""
        if self._in_call_scope:
            with self._savepoint() as transaction:
                yield transaction
            return
        with self._transaction(sql.BEGIN_DEFERRED, check_closed=False) as transaction:
            yield transaction

    @contextmanager
    def call_scope(self) -> Generator[Transaction, None, None]:
        """One write transaction for a whole hub call (D8).

        Commits on a normal exit and rolls back on an exception. Inside it,
        ``write()`` and ``read()`` are savepoints: released on a normal exit, rolled
        back to on an exception (which propagates), so an operation that raises
        inside its own block undoes only itself.

        Raises:
            RuntimeError: Already inside a call scope (a programming error).
            LocalStoreClosedError: The store was set aside for a hub (D4).
        """
        if self._in_call_scope:
            raise RuntimeError("call_scope cannot be entered inside a call scope")
        with self._transaction(sql.BEGIN_IMMEDIATE, check_closed=True) as transaction:
            self._in_call_scope = True
            try:
                yield transaction
            finally:
                self._in_call_scope = False

    def _new_transaction(self) -> Transaction:
        return Transaction(
            self._connection,
            path=self.path,
            busy_timeout_seconds=self._busy_timeout_seconds,
            caller=self._caller,
        )

    @contextmanager
    def _savepoint(self) -> Generator[Transaction, None, None]:
        transaction = self._new_transaction()
        transaction.execute(sql_scope.SAVEPOINT)
        completed = False
        try:
            yield transaction
            completed = True
        finally:
            if not completed:
                # Undo only this block's statements, keep the enclosing scope open;
                # the failure propagates.
                self._connection.execute(sql_scope.ROLLBACK_TO_SAVEPOINT)
                self._connection.execute(sql_scope.RELEASE_SAVEPOINT)
        transaction.execute(sql_scope.RELEASE_SAVEPOINT)

    @contextmanager
    def _transaction(
        self, begin: str, *, check_closed: bool
    ) -> Generator[Transaction, None, None]:
        transaction = self._new_transaction()
        transaction.execute(begin)
        committed = False
        try:
            if check_closed:
                self._refuse_if_closed(transaction)
            yield transaction
            transaction.execute(sql.COMMIT)
            committed = True
        finally:
            # Roll back on any failure; the failure propagates.
            if not committed and self._connection.in_transaction:
                self._connection.execute(sql.ROLLBACK)

    def _refuse_if_closed(self, transaction: Transaction) -> None:
        """Raise when the store holds the closed mark (D4); the caller rolls back."""
        mark = transaction.execute(sql_machines.SELECT_CLOSED_MARK_REASON).fetchone()
        if mark is None:
            return
        # Migration 015 sets the reason of an older mark, so a null is damage.
        if mark[1] is None:
            raise StoreError(
                f"the closed mark in the store at {self.path} has no reason; "
                "migration 015 sets one, so the store is damaged"
            )
        reason = ClosedMarkReason(mark[1])
        if reason is ClosedMarkReason.LOADING:
            raise LocalStoreClosedError(
                f"an adoption is loading into the store at {self.path}, so it takes "
                "no writes for a moment. Run the command again"
            )
        raise LocalStoreClosedError(
            f"the local store at {self.path} was handed over to the hub at "
            f"{mark[0]}, so it takes no more writes. Run `amoeba leave` to put "
            "this machine back on this store, or run `amoeba join <address> "
            "--id <machine> --set-aside-local` to finish joining that hub"
        )

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
