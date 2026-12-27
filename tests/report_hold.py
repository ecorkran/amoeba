"""Keep a test's machines from having their own report due (slice 383, D6).

A machine that never reported has a report due at its first call, so every rig that
counts claimed work or starts, or asserts the work flag, holds it off first. A claim in
the far future is never an interval old, whatever clock the test uses and however far it
moves it. It holds no claim id, so a report a command already started is superseded and
closes nothing the test seeds. A test of the report itself lets it be due again, and
``store_whole_report`` stores both parts it is due for: the runs and the rules (385 D3).
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.operations.rules_document import RulesDocument
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.status_machines import store_calling_runs
from amoeba.store.machine_rules import put_machine_rules
from amoeba.store.store import Store

_HOLD_OFF: Final = (
    "UPDATE machines SET report_claim_id = NULL, rules_claim_id = NULL, "
    "report_claimed_at = '9999-01-01T00:00:00+00:00'"
)
_LET_BE_DUE: Final = (
    "UPDATE machines SET report_claim_id = NULL, rules_claim_id = NULL, "
    "report_claimed_at = NULL"
)


def hold_off_reports(store: Store) -> None:
    """No machine now in ``store`` has a report due."""
    with store.write() as transaction:
        transaction.execute(_HOLD_OFF)


def let_reports_be_due(store: Store) -> None:
    """Undo ``hold_off_reports``: a machine that never reported has one due."""
    with store.write() as transaction:
        transaction.execute(_LET_BE_DUE)


def hold_off_reports_in(path: Path) -> None:
    """``hold_off_reports`` on a store file another process may be serving."""
    _update(path, _HOLD_OFF)


def let_reports_be_due_in(path: Path) -> None:
    """``let_reports_be_due`` on a store file another process may be serving."""
    _update(path, _LET_BE_DUE)


def store_whole_report(store: Store, now: datetime) -> None:
    """The acting machine's runs and rules, both empty and both stored at ``now``."""
    assert store_calling_runs(store, RunsDocument(), now) is None
    store_rules(store, now)


def store_rules(store: Store, now: datetime) -> None:
    """The acting machine's rules alone, empty and stored at ``now``."""
    store_rules_text(store, RulesDocument().model_dump_json(), now)


def store_rules_text(store: Store, document: str, now: datetime) -> None:
    """``document`` as the acting machine's rules report, stored at ``now``."""
    with store.write() as transaction:
        put_machine_rules(transaction, document, now)


def _update(path: Path, statement: str) -> None:
    connection = sqlite3.connect(path, timeout=10)
    try:
        with connection:
            connection.execute(statement)
    finally:
        connection.close()
