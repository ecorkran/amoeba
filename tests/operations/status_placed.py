"""``status`` and ``list_view`` as the placement calls them: the client part first
(for ``status`` the same gather: the directory's ``cf get`` and the machine's runs),
then the operation on the gathered ``here`` and ``runs`` (slice 261, D5, D11; 269,
D7). Tests import these in place of the operations, keeping the shape
``directory=...``.

``list_view`` gathers only ``here``, and only for the default view; it prunes nothing
(the after-step does).
"""

from __future__ import annotations

from pathlib import Path

from prune_support import open_runs_of

from amoeba.config.user_config import UserConfig
from amoeba.operations import list_view as list_view_module
from amoeba.operations import status as status_module
from amoeba.operations.deps import Deps
from amoeba.operations.here import gather_caller
from amoeba.operations.list_view import ListOutcome, needs_here
from amoeba.operations.run_gather import gather_machine_runs
from amoeba.operations.status_models import StatusResult
from amoeba.store.store import Store
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring_gather import pruned_status


def status(
    store: Store,
    config: UserConfig,
    document: object,
    *,
    directory: Path,
    deps: Deps,
) -> StatusResult:
    gathered = gather_machine_runs(
        directory, deps, lambda: open_runs_of(store, deps.clock())
    )
    result = status_module.status(
        store,
        config,
        document,
        here=gathered.here,
        runs=gathered.runs,
        clock=deps.clock,
        door_version=DOOR_VERSION,
    )
    return pruned_status(result, deps, gathered.open_runs)


def list_view(
    store: Store,
    config: UserConfig,
    document: object,
    *,
    directory: Path,
    deps: Deps,
) -> ListOutcome:
    here = gather_caller(directory, deps.cf_run) if needs_here(document) else None
    return list_view_module.list_view(
        store,
        config,
        document,
        here=here,
        clock=deps.clock,
        door_version=DOOR_VERSION,
    )
