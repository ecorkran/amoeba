"""A laptop home that is not joined, for the adoption tests (slice 264, D8).

``make_laptop_home`` seeds the store at ``AMOEBA_HOME``'s store path with a row in every
record table (``store/seed_all.py``) and on top of it a second standing answer, a note,
and one member with no name, so the local opener calls ``cf`` to name it. It copies the
starter ``config.yaml`` into the config home, writes no client file, and puts a ``cf``
stub first on ``PATH`` that logs each call with whether the store's write lock was held
at that moment. The store's rows the laptop holds in `sessions`, `machine_runs`,
`machine_rules` and `call_results` are the ones the load must not carry to the hub.
"""

from __future__ import annotations

import os
import stat
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

import pytest
from store.seed_all import CONSUMER, NOW, seed_every_table
from store_open import open_local_store

from amoeba.config.home import StateLayout, config_path, state_layout
from amoeba.config.starter import starter_text
from amoeba.store.adoption import record_counts
from amoeba.store.notes import NewNote, insert_note
from amoeba.store.standing import give_standing
from amoeba.store.vocabulary import StandingReach

#: The id the stub lists, and the name it gives it: the unnamed member's name on open.
UNNAMED_MEMBER = CONSUMER
NAME_THE_STUB_GIVES = "consumer-named"
LOCK_HELD = "held"
LOCK_FREE = "free"
#: The laptop's records that its sessions, reports and kept results hang on.
RUNTIME_TABLES = ("sessions", "machine_runs", "machine_rules", "call_results")

_STUB = textwrap.dedent(
    """\
    #!{python}
    import json, sqlite3, sys
    from contextlib import closing

    STORE = {store!r}
    LOG = {log!r}
    LISTED = {listed!r}

    with closing(sqlite3.connect(STORE, timeout=0, isolation_level=None)) as probe:
        try:
            probe.execute("BEGIN IMMEDIATE")
            probe.execute("ROLLBACK")
            state = {free!r}
        except sqlite3.OperationalError:
            state = {held!r}
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(state + " " + " ".join(sys.argv[1:]) + "\\n")
    if sys.argv[1:3] == ["list", "projects"]:
        print(json.dumps(LISTED))
        sys.exit(0)
    sys.stderr.write("the cf stub answers only `list projects`\\n")
    sys.exit(2)
    """
)


@dataclass(frozen=True)
class LaptopHome:
    """The paths of a seeded laptop home, and what to ask of it."""

    layout: StateLayout
    config: Path
    cf_log: Path

    @property
    def store_path(self) -> Path:
        return self.layout.store_path

    def counts(self) -> dict[str, int]:
        """Each record table's row count, read through the local opener's store."""
        with open_local_store(self.store_path) as store, store.read() as transaction:
            return record_counts(transaction)

    def cf_calls(self) -> list[str]:
        """One line per stub call: ``held`` or ``free``, then its arguments."""
        if not self.cf_log.exists():
            return []
        return self.cf_log.read_text(encoding="utf-8").splitlines()

    def cf_calls_with_the_lock_held(self) -> list[str]:
        return [line for line in self.cf_calls() if line.startswith(f"{LOCK_HELD} ")]


def _write_stub(directory: Path, store: Path, log: Path) -> None:
    directory.mkdir(parents=True)
    script = directory / "cf"
    script.write_text(
        _STUB.format(
            python=sys.executable,
            store=str(store),
            log=str(log),
            listed=[{"id": UNNAMED_MEMBER, "name": NAME_THE_STUB_GIVES}],
            free=LOCK_FREE,
            held=LOCK_HELD,
        ),
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)


def _seed(store_path: Path) -> None:
    with open_local_store(store_path) as store:
        seed_every_table(store)
        with store.write() as transaction:
            give_standing(
                transaction, "Prefer small files.", StandingReach.ALL, None, None, NOW
            )
            insert_note(
                transaction,
                NewNote(
                    message_id="note-1",
                    from_member=CONSUMER,
                    to_member="provider",
                    to_program=None,
                    subject="A note",
                    body="For the laptop's records.",
                ),
                ["provider"],
                NOW,
            )
            # A laptop has no `adoption` row; the seed wrote one for the hub tests.
            transaction.execute("DELETE FROM adoption")
            transaction.execute(
                "UPDATE members SET name = NULL WHERE project_id = ?", (UNNAMED_MEMBER,)
            )


def make_laptop_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LaptopHome:
    """Seed the home ``AMOEBA_HOME`` names and put the ``cf`` stub first on ``PATH``."""
    layout = state_layout()
    layout.state_home.mkdir(parents=True, exist_ok=True)
    _seed(layout.store_path)
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(starter_text(), encoding="utf-8")
    stub_dir = tmp_path / "laptop-bin"
    log = tmp_path / "laptop-cf.log"
    _write_stub(stub_dir, layout.store_path, log)
    monkeypatch.setenv("PATH", f"{stub_dir}{os.pathsep}{os.environ['PATH']}")
    return LaptopHome(layout, config_path(), log)
