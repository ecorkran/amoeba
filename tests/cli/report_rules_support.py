"""A machine whose ``amoeba report-machine`` a test runs in its own process, joined to
a hub or with none (slice 385, D3)."""

from __future__ import annotations

import os
from collections.abc import Callable, Generator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from hub_clients import BIN_DIRECTORY, install_client_tools
from hub_fixture import SECOND, FixtureHub, safe_path, two_machine_hub
from store.seed import insert_checkout, insert_member, insert_program
from user_configs import example_config_text

from amoeba.cli.main import main
from amoeba.config.home import layout_under
from amoeba.hub.store_open import open_hub_store_for_reading
from amoeba.operations.local_store import (
    open_state_store,
    open_state_store_for_reading,
)
from amoeba.operations.rules_document import RulesDocument, parse_stored_rules
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.store.machine_rules import all_machine_rules
from amoeba.store.machine_runs import all_machine_runs
from amoeba.store.programs import get_program
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store

ALONE: Final = "alone"
JOINED: Final = "joined"
CLAIM: Final = "claim-of-the-test"
PROGRAM: Final = "demo"
#: The name of a machine with no hub.
LOCAL_MACHINE: Final = "local"


@dataclass
class ReportingMachine:
    """The machine, its home, and the store its reports go to."""

    home: Path
    name: str
    hub: FixtureHub | None
    seed: Callable[[Callable[[Store], None]], None]
    reading: Callable[[], AbstractContextManager[Store]]

    def report(self) -> int:
        """``amoeba report-machine`` in this process; its exit code."""
        return main([REPORT_MACHINE_COMMAND, CLAIM])

    def claim(self, *, runs: bool = True) -> datetime:
        """This machine holds ``CLAIM``, given now; without ``runs`` the runs were
        stored since, as ``status`` does. When it was given."""
        at = datetime.now(UTC)

        def hold(store: Store) -> None:
            with store.write() as transaction:
                transaction.execute(
                    "UPDATE machines SET report_claim_id = ?, rules_claim_id = ?, "
                    "report_claimed_at = ? WHERE name = ?",
                    (CLAIM if runs else None, CLAIM, encode_timestamp(at), self.name),
                )

        self.seed(hold)
        return at

    def checkout(self, repo: Path, *entries: str) -> None:
        """``repo`` is this machine's checkout of a member whose rules are
        ``entries``."""

        def register(store: Store) -> None:
            now = datetime.now(UTC)
            with store.write() as transaction:
                if get_program(transaction, PROGRAM) is None:
                    insert_program(
                        transaction,
                        program_id=PROGRAM,
                        concept_member=None,
                        concept_path=None,
                        registered_at=now,
                        updated_at=now,
                    )
                member_id = f"member-{repo.name}"
                insert_member(
                    transaction,
                    project_id=member_id,
                    program_id=PROGRAM,
                    rules_paths=entries,
                    authorize_allow=(),
                    authorize_deny=(),
                    registered_at=now,
                    updated_at=now,
                )
                insert_checkout(
                    transaction,
                    member_id=member_id,
                    cf_project_id=f"cf-{repo.name}",
                    path=str(repo),
                    now=now,
                )

        self.seed(register)

    def rules(self) -> RulesDocument | None:
        """The rules this machine last reported, or ``None``."""
        with self.reading() as store, store.read() as transaction:
            stored = [
                r for r in all_machine_rules(transaction) if r.machine == self.name
            ]
        if not stored:
            return None
        document = parse_stored_rules(stored[0].document)
        assert isinstance(document, RulesDocument), document
        return document

    def listed(self) -> list[list[str]]:
        """The paths of the files in each reported checkout."""
        document = self.rules()
        assert document is not None, "no rules were stored"
        return [[file.path for file in c.files] for c in document.checkouts]

    def has_runs(self) -> bool:
        with self.reading() as store, store.read() as transaction:
            return self.name in [r.machine for r in all_machine_runs(transaction)]


@contextmanager
def reporting_machine(
    way: str, root: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[ReportingMachine]:
    """A machine that reports ``way``, whose environment this process has."""
    if way == ALONE:
        home = root / "alone-home"
        home.mkdir()
        install_client_tools(home)
        (home / "config.yaml").write_text(example_config_text(), encoding="utf-8")
        layout = layout_under(home, home, None)

        def seed(seeder: Callable[[Store], None]) -> None:
            with open_state_store(layout) as store:
                seeder(store)

        path = os.pathsep.join([str(home / BIN_DIRECTORY), safe_path()])
        _enter(monkeypatch, {"AMOEBA_HOME": str(home), "PATH": path, "HOME": str(home)})
        yield ReportingMachine(
            home,
            LOCAL_MACHINE,
            None,
            seed,
            lambda: open_state_store_for_reading(layout),
        )
        return
    with two_machine_hub(root) as hub:
        beta = hub.clients[SECOND]

        def seed_hub(seeder: Callable[[Store], None]) -> None:
            hub.stop()
            hub.seed(seeder, SECOND)
            hub.start()

        _enter(monkeypatch, hub.env_for(beta.home))
        yield ReportingMachine(
            beta.home,
            SECOND,
            hub,
            seed_hub,
            lambda: open_hub_store_for_reading(hub.layout),
        )


def _enter(monkeypatch: pytest.MonkeyPatch, environment: dict[str, str]) -> None:
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
