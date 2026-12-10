"""``amoeba hub init``: write the hub directory (slice 265, D1), CLI-only.

It works on ``~/amoeba-hub`` and on neither of this machine's Amoeba homes, so it
runs on any machine: joined, not joined, or with no store.
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any, Final

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.help_format import add_command
from amoeba.cli.init_command import PLACEHOLDER_MODELS_NOTE
from amoeba.config.home import hub_directory
from amoeba.hub.init import HubInitPlan, plan_hub_init, write_hub_init
from amoeba.hub.init_files import COMPOSE_NAME
from amoeba.program_version import program_version

#: The container compose makes from ``hub.compose.yaml`` (project ``amoeba``).
HUB_CONTAINER: Final = "amoeba-hub-1"
INIT: Final = "init"
ADDRESS_FLAG: Final = "--address"
BACKUP_DIR_FLAG: Final = "--backup-dir"


def register_hub_init(actions: Any) -> None:
    init = add_command(
        actions, INIT, "write the hub directory: its configs and the two Docker files"
    )
    init.add_argument(
        ADDRESS_FLAG,
        metavar="HOST:PORT",
        help="where other machines reach this hub (needed the first time)",
    )
    init.add_argument(
        BACKUP_DIR_FLAG,
        dest="backup_dir",
        metavar="DIR",
        help="where backups go, on another disk (needed the first time)",
    )


def _report(plan: HubInitPlan) -> str:
    origin = (
        f"read from {COMPOSE_NAME}"
        if plan.backups_from_compose
        else f"from {BACKUP_DIR_FLAG}"
    )
    lines = [f"hub directory: {plan.hub_dir}"]
    lines += [f"  {planned.name}: {planned.outcome}" for planned in plan.files]
    lines.append(f"backups: {plan.backups_dir} ({origin})")
    if plan.starter_written:
        lines.append(
            f"{PLACEHOLDER_MODELS_NOTE}; `amoeba adopt` on a laptop replaces this "
            "config with that machine's"
        )
    lines += [
        f"next, in {plan.hub_dir}: docker compose up -d --build",
        f"then, for each machine: docker exec {HUB_CONTAINER} "
        "amoeba hub invite <machine>",
    ]
    return "\n".join(lines) + "\n"


def run_hub_init(arguments: argparse.Namespace) -> int:
    """Plan, write and report.

    Raises:
        HubInitRejection: The run was refused; nothing was written.
        ConfigError: A path cannot be written.
    """
    plan = plan_hub_init(
        hub_directory(),
        arguments.address,
        arguments.backup_dir,
        os.getuid(),
        os.getgid(),
        program_version(),
    )
    write_hub_init(plan)
    sys.stdout.write(_report(plan))
    return EXIT_OK
