"""Shared support for the ``scripts/update_live.py`` tests: the script, loaded once as
``update_live``, a home to update and the fakes of its steps."""

from __future__ import annotations

import importlib.util
import json
import os
import stat
import sys
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from store.seed import insert_member, insert_program
from store_open import open_local_store
from user_configs import example_config_text

from amoeba.client.hub_version import HubVersionOutcome, NotJoined
from amoeba.config.home import config_path, state_layout, store_path
from amoeba.operations.names import OperationName
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.state_move import open_state_store
from amoeba.operations.status import StatusResult
from amoeba.operations.status_machine_models import MachineEntry
from amoeba.operations.status_machines import store_calling_runs
from amoeba.operations.status_models import StatusOutcome
from amoeba.store.machines import list_machines
from amoeba.store.store import Store

SCRIPT = Path(__file__).parents[1] / "scripts" / "update_live.py"
NOW = datetime(2026, 11, 15, 12, 0, tzinfo=UTC)
VERSION = "0.2.8"
PREVIOUS = "0.2.7"
ALL_TOOLS = {name.value for name in OperationName}


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("update_live", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["update_live"] = module
    spec.loader.exec_module(module)
    return module


update_live = _load()


def seed_member(store: Store, project_id: str) -> None:
    with store.write() as transaction:
        insert_program(
            transaction,
            program_id=f"p-{project_id}",
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )
        insert_member(
            transaction,
            project_id=project_id,
            program_id=f"p-{project_id}",
            rules_paths=("CLAUDE.md",),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
        )


@pytest.fixture
def live(amoeba_home: Path) -> Path:
    """A home with a migrated store holding two members and the example config."""
    store = open_local_store(store_path())
    seed_member(store, "one")
    seed_member(store, "two")
    store.close()
    config_path().write_text(example_config_text(), encoding="utf-8")
    return amoeba_home


def status_document(*names: str) -> dict[str, Any]:
    """A status result as ``amoeba status -j`` prints it, listing ``names``."""
    machines = tuple(
        MachineEntry(
            name=name,
            last_called_at=None,
            client_version=None,
            door_version=None,
            behind=None,
        )
        for name in names
    )
    result = StatusResult(outcome=StatusOutcome.LISTED, machines=machines)
    return result.model_dump(mode="json")


def fake_status() -> dict[str, Any]:
    """What ``amoeba status -j`` leaves: this machine's runs report stored, and a
    document whose ``machines`` lists the machines the store holds."""
    with closing(open_state_store(state_layout())) as store:
        store_calling_runs(store, RunsDocument(), NOW)
        with store.read() as transaction:
            rows = list_machines(transaction)
    return status_document(*(row.name for row in rows))


def join_as(machine: str) -> None:
    """Leave the client file `amoeba join` saves, naming this machine ``machine``."""
    client_file = update_live.config_path().with_name(update_live.CLIENT_FILE_NAME)
    client_file.write_text(
        f"address: hub.example:8443\nmachine: {machine}\ntoken: t\n", encoding="utf-8"
    )


class FakeSteps:
    """The steps ``update`` and ``restore`` call, over fakes.

    ``cf_ids`` is what ``cf list projects`` lists with a path. With ``naming`` the
    migration is ``amoeba list`` as it really runs: ``open_state_store`` under a ``cf``
    stub on ``PATH`` that lists ``stub_projects``, so it names the members and gives
    each listed member with a path its checkout."""

    def __init__(
        self,
        tools: set[str] = ALL_TOOLS,
        *,
        naming: bool = False,
        cf_ids: set[str] | None = None,
    ) -> None:
        self.installed: list[str] = []
        self.migrations = 0
        self.tools = tools
        self.naming = naming
        self.cf_ids: set[str] = set() if cf_ids is None else cf_ids
        self.stub_projects: list[dict[str, str]] = []
        self.bin_dir: Path | None = None
        self.patch: pytest.MonkeyPatch | None = None
        self.hub: HubVersionOutcome = NotJoined()

    def steps(self) -> object:
        return update_live.Steps(
            install=self.installed.append,
            migrate=self._migrate,
            cf_projects=lambda: self.cf_ids,
            list_tools=lambda: self.tools,
            status=fake_status,
            hub_version=lambda: self.hub,
        )

    def _migrate(self) -> None:
        """What `amoeba list` does: the local opener, which migrates the store and
        makes the machine `local`; with ``naming``, under the ``cf`` stub."""
        self.migrations += 1
        if self.naming:
            assert self.bin_dir is not None and self.patch is not None
            write_cf_projects(self.bin_dir, self.stub_projects)
            self.patch.setenv("PATH", f"{self.bin_dir}{os.pathsep}{os.environ['PATH']}")
        open_state_store(state_layout()).close()


def write_cf_projects(bin_dir: Path, projects: list[dict[str, str]]) -> None:
    """A ``cf`` that answers ``list projects --json`` with ``projects`` and fails any
    other command."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    document = json.dumps(projects)
    script = bin_dir / "cf"
    script.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "list" ] && [ "$2" = "projects" ]; then\n'
        f"  cat <<'EOF'\n{document}\nEOF\n"
        "  exit 0\nfi\n"
        "echo 'stub cf: unexpected command' >&2\nexit 1\n",
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
